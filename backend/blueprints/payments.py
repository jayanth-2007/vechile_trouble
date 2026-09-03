from flask import Blueprint, request, jsonify
from database import get_db_connection
from services.notification_service import add_notification
from decimal import Decimal
import razorpay
import os

payments_bp = Blueprint("payments", __name__)

RAZORPAY_KEY_ID = os.getenv("RAZORPAY_KEY_ID")
RAZORPAY_KEY_SECRET = os.getenv("RAZORPAY_KEY_SECRET")


def get_razorpay_client():
    if not RAZORPAY_KEY_ID or not RAZORPAY_KEY_SECRET:
        return None
    return razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))

@payments_bp.route("/api/payments/create-order", methods=["POST"])
def create_payment_order():
    data = request.get_json() or {}
    booking_id = data.get("booking_id")
    quote_id = data.get("quote_id")

    if not booking_id:
        return jsonify({"success": False, "message": "Booking ID is required"}), 400

    razorpay_client = get_razorpay_client()
    if not razorpay_client:
        return jsonify({"success": False, "message": "Payments are not configured"}), 503

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM bookings WHERE id = %s", (booking_id,))
        booking = cursor.fetchone()

        if not booking:
            return jsonify({"success": False, "message": "Booking not found"}), 404

        if booking["payment_status"] == "paid":
            return jsonify({"success": False, "message": "Booking already paid"}), 400

        matched_quote = None
        if quote_id:
            cursor.execute("SELECT * FROM quotations WHERE id = %s AND booking_id = %s", (quote_id, booking_id))
            matched_quote = cursor.fetchone()
            if not matched_quote:
                return jsonify({"success": False, "message": "Specified quotation not found for this booking"}), 404
        else:
            # Check for active quotation for this booking
            cursor.execute("""
                SELECT * FROM quotations
                WHERE booking_id = %s AND status IN ('approved', 'sent', 'payment_pending')
                ORDER BY id DESC LIMIT 1
            """, (booking_id,))
            matched_quote = cursor.fetchone()

        # Enforce quotation rule for repair/breakdown service
        if booking["service_type"] == "mechanic" and not matched_quote:
            return jsonify({
                "success": False,
                "message": "Quotation must be created by mechanic before payment order can be generated"
            }), 400

        # Calculate exact payment amount server-side
        if matched_quote:
            quote_total_dec = Decimal(str(matched_quote["total_amount"]))
            if quote_total_dec <= 0:
                return jsonify({"success": False, "message": "Quote amount is invalid"}), 400
            amount_paise = int((quote_total_dec * 100).to_integral_value())
            amount_rupees = float(quote_total_dec)
            quote_id = matched_quote["id"]

            # Update quote status to payment_pending
            cursor.execute("UPDATE quotations SET status = 'payment_pending' WHERE id = %s", (quote_id,))
        else:
            if not booking.get("amount") or booking["amount"] <= 0:
                return jsonify({"success": False, "message": "Payment not required or amount is zero"}), 400
            amount_paise = int(booking["amount"])
            amount_rupees = round(float(amount_paise) / 100.0, 2)
            quote_id = None

        order_data = {
            "amount": amount_paise,
            "currency": "INR",
            "receipt": f"vt_{booking_id}_{quote_id or 'std'}",
            "notes": {
                "booking_id": str(booking_id),
                "quote_id": str(quote_id or ""),
                "customer_email": booking["customer_email"]
            }
        }

        order = razorpay_client.order.create(data=order_data)

        # Log payment attempt with quote linkage
        cursor.execute("""
            INSERT INTO payments (booking_id, quote_id, customer_email, razorpay_order_id, amount, currency, status)
            VALUES (%s, %s, %s, %s, %s, 'INR', 'pending')
        """, (booking_id, quote_id, booking["customer_email"], order["id"], amount_rupees))
        conn.commit()

        return jsonify({
            "success": True,
            "order_id": order["id"],
            "amount": order["amount"],
            "currency": order["currency"],
            "key_id": RAZORPAY_KEY_ID,
            "quote_id": quote_id,
            "booking": booking
        })

    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": f"Order creation failed: {str(e)}"}), 500
    finally:
        cursor.close()
        conn.close()

@payments_bp.route("/api/payments/verify", methods=["POST"])
def verify_payment():
    data = request.get_json() or {}
    booking_id = data.get("booking_id")
    razorpay_order_id = data.get("razorpay_order_id")
    razorpay_payment_id = data.get("razorpay_payment_id")
    razorpay_signature = data.get("razorpay_signature")

    if not booking_id or not razorpay_order_id or not razorpay_payment_id or not razorpay_signature:
        return jsonify({"success": False, "message": "Missing payment signature details"}), 400

    razorpay_client = get_razorpay_client()
    if not razorpay_client:
        return jsonify({"success": False, "message": "Payments are not configured"}), 503

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Idempotency Check: Don't process or double-count already verified payment
        cursor.execute("""
            SELECT * FROM payments 
            WHERE razorpay_payment_id = %s AND status = 'paid'
        """, (razorpay_payment_id,))
        existing_paid = cursor.fetchone()
        if existing_paid:
            return jsonify({
                "success": True,
                "message": "Payment has already been verified and processed",
                "payment_id": existing_paid["id"],
                "already_verified": True
            })

        # Verify Signature with Razorpay Secret
        params_dict = {
            "razorpay_order_id": razorpay_order_id,
            "razorpay_payment_id": razorpay_payment_id,
            "razorpay_signature": razorpay_signature
        }

        try:
            razorpay_client.utility.verify_payment_signature(params_dict)
        except razorpay.errors.SignatureVerificationError:
            return jsonify({"success": False, "message": "Payment signature verification failed"}), 400

        # Retrieve booking
        cursor.execute("SELECT * FROM bookings WHERE id = %s", (booking_id,))
        booking = cursor.fetchone()
        if not booking:
            return jsonify({"success": False, "message": "Booking not found"}), 404

        # Locate payment record
        cursor.execute("""
            SELECT * FROM payments 
            WHERE booking_id = %s AND razorpay_order_id = %s
        """, (booking_id, razorpay_order_id))
        payment_record = cursor.fetchone()

        quote_id = payment_record.get("quote_id") if payment_record else None
        payment_amount = float(payment_record["amount"]) if payment_record else (float(booking["amount"])/100.0 if booking.get("amount") else 0.0)

        # Update Payments record
        if payment_record:
            cursor.execute("""
                UPDATE payments 
                SET razorpay_payment_id = %s, razorpay_signature = %s, status = 'paid', customer_email = %s 
                WHERE id = %s
            """, (razorpay_payment_id, razorpay_signature, booking["customer_email"], payment_record["id"]))
        else:
            cursor.execute("""
                INSERT INTO payments 
                (booking_id, quote_id, customer_email, razorpay_order_id, razorpay_payment_id, razorpay_signature, amount, currency, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s, 'INR', 'paid')
            """, (booking_id, quote_id, booking["customer_email"], razorpay_order_id, razorpay_payment_id, razorpay_signature, payment_amount))

        # Update Quote if applicable
        if quote_id:
            cursor.execute("""
                UPDATE quotations 
                SET status = 'paid', paid_at = CURRENT_TIMESTAMP 
                WHERE id = %s
            """, (quote_id,))
        else:
            # Also check if an active quotation exists for this booking
            cursor.execute("""
                UPDATE quotations
                SET status = 'paid', paid_at = CURRENT_TIMESTAMP
                WHERE booking_id = %s AND status IN ('payment_pending', 'approved', 'sent')
            """, (booking_id,))

        # Update Bookings table payment state and amount
        cursor.execute("""
            UPDATE bookings 
            SET payment_status = 'paid', amount = %s 
            WHERE id = %s
        """, (int(round(payment_amount * 100)), booking_id))

        final_status = booking["status"]

        # Check if this booking was a subscription plan
        if booking["is_subscription"] and booking["service_type"] == "car_wash":
            final_status = "completed"
            cursor.execute("UPDATE bookings SET status = 'completed', completed_at = CURRENT_TIMESTAMP WHERE id = %s", (booking_id,))
            
            cursor.execute("""
                UPDATE subscriptions 
                SET status = 'expired' 
                WHERE customer_email = %s AND status = 'active'
            """, (booking["customer_email"],))

            billing_period = "yearly" if booking["subscription_type"].lower() == "gold" else ("weekly" if booking["subscription_type"].lower() == "weekly" else "monthly")
            cursor.execute("""
                INSERT INTO subscriptions 
                (customer_email, plan_name, billing_period, price, status, starts_at, ends_at, remaining_washes)
                VALUES (%s, %s, %s, %s, 'active', %s, %s, %s)
            """, (
                booking["customer_email"],
                booking["subscription_type"].capitalize(),
                billing_period,
                payment_amount,
                booking["subscription_start"],
                booking["subscription_end"],
                booking["remaining_washes"]
            ))
            add_notification(
                booking["customer_email"], 
                "Subscription Activated", 
                f"Your Car Wash {booking['subscription_type'].capitalize()} Subscription has been activated!", 
                "subscription"
            )

        # Log Timeline
        timeline_remarks = f"Payment of ₹{payment_amount:.2f} verified successfully" + (f" for Quote #{quote_id}" if quote_id else "")
        cursor.execute("""
            INSERT INTO booking_timeline (booking_id, status, remarks)
            VALUES (%s, %s, %s)
        """, (booking_id, final_status, timeline_remarks))

        conn.commit()
        
        # Notify Customer
        add_notification(
            booking["customer_email"],
            "Payment Successful",
            f"Your payment of ₹{payment_amount:.2f} for booking #{booking_id} was verified successfully.",
            "payment"
        )

        # Notify Mechanic
        if booking.get("assigned_mechanic_email"):
            add_notification(
                booking["assigned_mechanic_email"],
                "Payment Received",
                f"Customer approved and paid ₹{payment_amount:.2f} for Job #{booking_id}. You may now proceed with the service.",
                "payment"
            )

        return jsonify({
            "success": True,
            "message": "Payment verified successfully",
            "booking_id": booking_id,
            "amount": payment_amount,
            "status": "paid"
        })

    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": f"Verification failed: {str(e)}"}), 400
    finally:
        cursor.close()
        conn.close()
