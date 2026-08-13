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

    # Calculate dates
    starts_at = date.today()
    if billing_period == "monthly":
        ends_at = starts_at + timedelta(days=30)
        remaining_washes = 8 if plan_name.lower() == "premium" else 4
    elif billing_period == "quarterly":
        ends_at = starts_at + timedelta(days=90)
        remaining_washes = 24
    elif billing_period == "yearly":
        ends_at = starts_at + timedelta(days=365)
        remaining_washes = 999 # Unlimited / High number
    else:
        ends_at = starts_at + timedelta(days=30)
        remaining_washes = 4

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Mark other subscriptions as expired/inactive if purchasing a new one
        cursor.execute("""
            UPDATE subscriptions 
            SET status = 'expired' 
            WHERE customer_email = %s AND status = 'active'
        """, (email,))

        # Insert new active subscription
        cursor.execute("""
            INSERT INTO subscriptions 
            (customer_email, plan_name, billing_period, price, status, starts_at, ends_at, remaining_washes)
            VALUES (%s, %s, %s, %s, 'active', %s, %s, %s)
        """, (email, plan_name, billing_period, float(price), starts_at, ends_at, remaining_washes))
        
        conn.commit()
        return jsonify({"success": True, "message": f"{plan_name} plan subscribed successfully!"})
    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": str(e)}), 500
    finally:
        cursor.close()
        conn.close()
