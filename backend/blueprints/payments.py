from flask import Blueprint, request, jsonify
from database import get_db_connection
from services.notification_service import add_notification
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
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "message": "No data provided"}), 400
        
    booking_id = data.get("booking_id")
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

        if not booking.get("amount") or booking["amount"] <= 0:
            return jsonify({"success": False, "message": "Payment not required or amount is zero"}), 400

        order_data = {
            "amount": int(booking["amount"]),
            "currency": "INR",
            "receipt": f"booking_{booking_id}",
            "notes": {
                "booking_id": str(booking_id),
                "customer_email": booking["customer_email"]
            }
        }

        order = razorpay_client.order.create(data=order_data)
        
        # Log payment attempt
        cursor.execute("""
            INSERT INTO payments (booking_id, razorpay_order_id, amount, status)
            VALUES (%s, %s, %s, 'pending')
        """, (booking_id, order["id"], float(booking["amount"])/100.0))
        conn.commit()

        return jsonify({
            "success": True,
            "order_id": order["id"],
            "amount": order["amount"],
            "currency": order["currency"],
            "key_id": RAZORPAY_KEY_ID,
            "booking": booking
        })

    except Exception as e:
        return jsonify({"success": False, "message": f"Order creation failed: {str(e)}"}), 500
    finally:
        cursor.close()
        conn.close()

@payments_bp.route("/api/payments/verify", methods=["POST"])
def verify_payment():
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "message": "No data provided"}), 400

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
        # Verify Signature
        params_dict = {
            "razorpay_order_id": razorpay_order_id,
            "razorpay_payment_id": razorpay_payment_id,
            "razorpay_signature": razorpay_signature
        }
        
        try:
            razorpay_client.utility.verify_payment_signature(params_dict)
        except razorpay.errors.SignatureVerificationError:
            return jsonify({"success": False, "message": "Payment signature verification failed"}), 400
            
        # Update Bookings table
        cursor.execute(
            "UPDATE bookings SET payment_status = 'paid' WHERE id = %s",
            (booking_id,)
        )
        
        # Update/Insert Payments logs
        cursor.execute("""
            UPDATE payments 
            SET razorpay_payment_id = %s, razorpay_signature = %s, status = 'paid' 
            WHERE booking_id = %s AND razorpay_order_id = %s
        """, (razorpay_payment_id, razorpay_signature, booking_id, razorpay_order_id))

        # Check if this booking was a subscription plan
        cursor.execute("SELECT * FROM bookings WHERE id = %s", (booking_id,))
        booking = cursor.fetchone()
        
        if booking and booking["is_subscription"] and booking["service_type"] == "car_wash":
            # Add to subscriptions table
            cursor.execute("""
                INSERT INTO subscriptions 
                (customer_email, plan_name, billing_period, price, status, starts_at, ends_at, remaining_washes)
                VALUES (%s, %s, %s, %s, 'active', %s, %s, %s)
            """, (
                booking["customer_email"],
                booking["subscription_type"].capitalize(),
                "weekly" if booking["subscription_type"] == "weekly" else "monthly",
                float(booking["amount"])/100.0,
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
        cursor.execute("""
            INSERT INTO booking_timeline (booking_id, status, remarks)
            VALUES (%s, %s, 'Payment verified successfully')
        """, (booking_id, booking["status"] if booking else "pending"))

        conn.commit()
        
        if booking:
            add_notification(booking["customer_email"], "Payment Success", f"Payment verified for booking ID {booking_id}.", "payment")

        return jsonify({"success": True, "message": "Payment verified successfully"})

    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": f"Verification failed: {str(e)}"}), 400
    finally:
        cursor.close()
        conn.close()
