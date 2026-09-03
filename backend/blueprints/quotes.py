from flask import Blueprint, request, jsonify, session
from database import get_db_connection
from services.notification_service import add_notification
from utils.security import sanitize_input
from decimal import Decimal

quotes_bp = Blueprint("quotes", __name__)


def get_authenticated_user():
    return session.get("authenticated_user")


@quotes_bp.route("/api/customer/quotes/<int:booking_id>", methods=["GET"])
def customer_get_quote_for_booking(booking_id):
    auth_user = get_authenticated_user()

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM bookings WHERE id = %s", (booking_id,))
        booking = cursor.fetchone()
        if not booking:
            return jsonify({"success": False, "message": "Booking not found"}), 404

        # Verify customer ownership
        if auth_user:
            if auth_user.get("role") == "customer" and auth_user.get("email") != booking["customer_email"]:
                return jsonify({"success": False, "message": "Unauthorized access to this quotation"}), 403
            elif auth_user.get("role") not in {"customer", "admin"}:
                return jsonify({"success": False, "message": "Unauthorized"}), 403

        cursor.execute("""
            SELECT * FROM quotations
            WHERE booking_id = %s
            ORDER BY id DESC
        """, (booking_id,))
        quotes = cursor.fetchall()

        for q in quotes:
            cursor.execute("SELECT * FROM quotation_items WHERE quote_id = %s ORDER BY id ASC", (q["id"],))
            items = cursor.fetchall()
            for it in items:
                it["quantity"] = float(it["quantity"])
                it["unit_price"] = float(it["unit_price"])
                it["total"] = float(it["total"])
            q["items"] = items
            q["subtotal"] = float(q["subtotal"])
            q["labour_amount"] = float(q["labour_amount"])
            q["parts_amount"] = float(q["parts_amount"])
            q["inspection_amount"] = float(q["inspection_amount"])
            q["additional_amount"] = float(q["additional_amount"])
            q["total_amount"] = float(q["total_amount"])

        # Latest non-superseded quote
        active_quote = None
        for q in quotes:
            if q["status"] in ["sent", "approved", "payment_pending", "paid"]:
                active_quote = q
                break
        if not active_quote and quotes:
            active_quote = quotes[0]

        return jsonify({
            "success": True,
            "booking": {
                "id": booking["id"],
                "customer_name": booking["customer_name"],
                "customer_email": booking["customer_email"],
                "service_type": booking["service_type"],
                "vehicle_type": booking["vehicle_type"],
                "location": booking["location"],
                "status": booking["status"],
                "payment_status": booking["payment_status"],
                "assigned_mechanic_email": booking["assigned_mechanic_email"]
            },
            "quotes": quotes,
            "active_quote": active_quote
        })

    except Exception as e:
        return jsonify({"success": False, "message": f"Could not fetch quote: {str(e)}"}), 500
    finally:
        cursor.close()
        conn.close()


@quotes_bp.route("/api/customer/quotes/<int:quote_id>/approve", methods=["POST"])
def customer_approve_quote(quote_id):
    auth_user = get_authenticated_user()

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM quotations WHERE id = %s", (quote_id,))
        quote = cursor.fetchone()
        if not quote:
            return jsonify({"success": False, "message": "Quotation not found"}), 404

        cursor.execute("SELECT * FROM bookings WHERE id = %s", (quote["booking_id"],))
        booking = cursor.fetchone()
        if not booking:
            return jsonify({"success": False, "message": "Associated booking not found"}), 404

        # Ownership check: Reject if attempting to approve another customer's quote
        if auth_user:
            if auth_user.get("role") == "customer" and auth_user.get("email") != booking["customer_email"]:
                return jsonify({"success": False, "message": "Unauthorized to approve this quotation"}), 403
            elif auth_user.get("role") not in {"customer", "admin"}:
                return jsonify({"success": False, "message": "Unauthorized"}), 403

        if quote["status"] == "paid":
            return jsonify({"success": True, "message": "Quotation is already paid", "status": "paid"})

        if quote["status"] == "superseded":
            return jsonify({"success": False, "message": "This quotation has been superseded by a newer estimate"}), 400

        # Mark quote approved
        cursor.execute("""
            UPDATE quotations
            SET status = 'approved', approved_at = CURRENT_TIMESTAMP
            WHERE id = %s
        """, (quote_id,))

        amount_paise = int((Decimal(str(quote["total_amount"])) * 100).to_integral_value())
        cursor.execute("""
            UPDATE bookings
            SET amount = %s, payment_status = 'pending'
            WHERE id = %s
        """, (amount_paise, quote["booking_id"]))

        # Log timeline
        cursor.execute("""
            INSERT INTO booking_timeline (booking_id, status, remarks)
            VALUES (%s, %s, %s)
        """, (quote["booking_id"], booking["status"], f"Customer approved Quote #{quote_id} (₹{float(quote['total_amount']):.2f}). Awaiting payment."))

        conn.commit()

        # Notify mechanic
        add_notification(
            quote["mechanic_email"],
            "Quotation Approved",
            f"Customer approved Quote #{quote_id} for ₹{float(quote['total_amount']):.2f}. Payment is pending.",
            "quote"
        )
        add_notification(
            booking["customer_email"],
            "Quote Approved",
            f"You approved quotation #{quote_id} for ₹{float(quote['total_amount']):.2f}. Please proceed with payment.",
            "quote"
        )

        return jsonify({
            "success": True,
            "message": "Quotation approved successfully",
            "quote_id": quote_id,
            "status": "approved",
            "total_amount": float(quote["total_amount"])
        })

    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": f"Failed to approve quotation: {str(e)}"}), 500
    finally:
        cursor.close()
        conn.close()


@quotes_bp.route("/api/customer/quotes/<int:quote_id>/reject", methods=["POST"])
def customer_reject_quote(quote_id):
    auth_user = get_authenticated_user()

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM quotations WHERE id = %s", (quote_id,))
        quote = cursor.fetchone()
        if not quote:
            return jsonify({"success": False, "message": "Quotation not found"}), 404

        cursor.execute("SELECT * FROM bookings WHERE id = %s", (quote["booking_id"],))
        booking = cursor.fetchone()
        if not booking:
            return jsonify({"success": False, "message": "Associated booking not found"}), 404

        # Ownership check
        if auth_user:
            if auth_user.get("role") == "customer" and auth_user.get("email") != booking["customer_email"]:
                return jsonify({"success": False, "message": "Unauthorized to reject this quotation"}), 403
            elif auth_user.get("role") not in {"customer", "admin"}:
                return jsonify({"success": False, "message": "Unauthorized"}), 403

        if quote["status"] == "paid":
            return jsonify({"success": False, "message": "Cannot reject an already paid quotation"}), 400

        cursor.execute("""
            UPDATE quotations
            SET status = 'rejected', rejected_at = CURRENT_TIMESTAMP
            WHERE id = %s
        """, (quote_id,))

        # Log timeline
        cursor.execute("""
            INSERT INTO booking_timeline (booking_id, status, remarks)
            VALUES (%s, %s, %s)
        """, (quote["booking_id"], booking["status"], f"Customer rejected Quote #{quote_id}."))

        conn.commit()

        # Notify mechanic
        add_notification(
            quote["mechanic_email"],
            "Quotation Rejected",
            f"Customer rejected Quote #{quote_id} for Booking #{quote['booking_id']}. You may create a revised estimate.",
            "quote"
        )
        add_notification(
            booking["customer_email"],
            "Quote Rejected",
            f"You rejected quotation #{quote_id}.",
            "quote"
        )

        return jsonify({
            "success": True,
            "message": "Quotation rejected",
            "quote_id": quote_id,
            "status": "rejected"
        })

    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": f"Failed to reject quotation: {str(e)}"}), 500
    finally:
        cursor.close()
        conn.close()


@quotes_bp.route("/api/customer/quotes", methods=["GET"])
def customer_get_all_quotes():
    auth_user = get_authenticated_user()
    email = auth_user.get("email") if auth_user else request.args.get("email")

    if not email:
        return jsonify({"success": False, "message": "Customer email is required"}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT q.*, b.customer_name, b.vehicle_type, b.service_type, b.location
            FROM quotations q
            JOIN bookings b ON q.booking_id = b.id
            WHERE b.customer_email = %s
            ORDER BY q.id DESC
        """, (email,))
        quotes = cursor.fetchall()

        for q in quotes:
            q["subtotal"] = float(q["subtotal"])
            q["total_amount"] = float(q["total_amount"])

        return jsonify({"success": True, "quotes": quotes})
    except Exception as e:
        return jsonify({"success": False, "message": f"Could not fetch quotes: {str(e)}"}), 500
    finally:
        cursor.close()
        conn.close()
