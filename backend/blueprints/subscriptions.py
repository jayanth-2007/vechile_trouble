from flask import Blueprint, request, jsonify
from database import get_db_connection
from utils.security import sanitize_input
from datetime import date, timedelta

subscriptions_bp = Blueprint("subscriptions", __name__)

@subscriptions_bp.route("/api/subscriptions/<email>", methods=["GET"])
def get_user_subscriptions(email):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT * FROM subscriptions 
            WHERE customer_email = %s AND status = 'active' AND ends_at >= CURDATE()
            ORDER BY id DESC
        """, (email,))
        subs = cursor.fetchall()
        
        # If no active subscriptions, return empty but success
        if not subs:
            return jsonify({
                "success": True, 
                "subscriptions": [],
                "benefits": {
                    "has_priority_booking": False,
                    "discount_percent": 0,
                    "free_inspections": False,
                    "free_fuel_delivery": False
                }
            })

        # Calculate user benefits
        has_priority = False
        discount = 0
        inspections = False
        free_fuel = False
        
        for sub in subs:
            name = sub["plan_name"].lower()
            if "gold" in name:
                has_priority = True
                discount = 20
                inspections = True
                free_fuel = True
            elif "premium" in name:
                has_priority = True
                discount = 10
                inspections = True
                free_fuel = True
            elif "basic" in name or "weekly" in name or "monthly" in name:
                inspections = True

        return jsonify({
            "success": True,
            "subscriptions": subs,
            "benefits": {
                "has_priority_booking": has_priority,
                "discount_percent": discount,
                "free_inspections": inspections,
                "free_fuel_delivery": free_fuel
            }
        })
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@subscriptions_bp.route("/api/subscriptions/purchase", methods=["POST"])
def purchase_subscription():
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "message": "No data provided"}), 400

    email = sanitize_input(data.get("customer_email"))
    plan_name = sanitize_input(data.get("plan_name")) # Basic, Premium, Gold
    billing_period = sanitize_input(data.get("billing_period")) # monthly, quarterly, yearly
    price = data.get("price")

    if not email or not plan_name or not billing_period or not price:
        return jsonify({"success": False, "message": "Missing subscription fields"}), 400

    starts_at = date.today()
    if plan_name.lower() == "gold" or billing_period == "yearly":
        ends_at = starts_at + timedelta(days=365)
        remaining_washes = 999
        billing_period = "yearly"
    elif plan_name.lower() == "premium" or billing_period == "monthly":
        ends_at = starts_at + timedelta(days=30)
        remaining_washes = 8
        billing_period = "monthly"
    else:
        ends_at = starts_at + timedelta(days=30)
        remaining_washes = 4
        billing_period = "monthly"

    amount = int(float(price) * 100)

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Get customer name from users table
        cursor.execute("SELECT name FROM users WHERE email = %s AND role = 'customer'", (email,))
        user_row = cursor.fetchone()
        user_name = user_row["name"] if user_row else "Subscription Customer"

        # Insert booking representing the subscription purchase
        cursor.execute("""
            INSERT INTO bookings
            (
                customer_email, customer_name, service_type, vehicle_type, location,
                latitude, longitude, status, payment_status, amount, is_subscription,
                subscription_type, subscription_start, subscription_end, remaining_washes
            )
            VALUES (%s, %s, 'car_wash', 'Car', 'Subscription Plan', 0.0, 0.0, 'pending', 'pending', %s, 1, %s, %s, %s, %s)
        """, (email, user_name, amount, plan_name.lower(), starts_at, ends_at, remaining_washes))
        
        booking_id = cursor.lastrowid
        conn.commit()

        return jsonify({
            "success": True,
            "message": "Subscription order created, payment required",
            "booking_id": booking_id,
            "payment_status": "pending",
            "amount": amount
        })
    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": str(e)}), 500
    finally:
        cursor.close()
        conn.close()
