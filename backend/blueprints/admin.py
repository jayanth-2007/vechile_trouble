from flask import Blueprint, request, jsonify, session, current_app
from database import get_db_connection
from utils.security import hash_password, is_valid_email, sanitize_input
from services.notification_service import add_notification
from datetime import datetime, date

admin_bp = Blueprint("admin", __name__)

@admin_bp.route("/api/admin/bookings", methods=["GET"])
def admin_get_all_bookings():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM bookings ORDER BY id DESC")
        bookings = cursor.fetchall()
        return jsonify({"success": True, "bookings": bookings})
    except Exception as e:
        return jsonify({"success": False, "message": f"Could not fetch bookings: {str(e)}"}), 500
    finally:
        cursor.close()
        conn.close()

@admin_bp.route("/api/admin/bookings/<int:booking_id>", methods=["PUT"])
def admin_update_booking(booking_id):
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "message": "No data provided"}), 400

    status = sanitize_input(data.get("status"))
    assigned_mechanic_email = sanitize_input(data.get("assigned_mechanic_email"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Get original booking status
        cursor.execute("SELECT * FROM bookings WHERE id = %s", (booking_id,))
        booking = cursor.fetchone()
        if not booking:
            return jsonify({"success": False, "message": "Booking not found"}), 404

        old_status = booking["status"]
        old_mech = booking["assigned_mechanic_email"]

        query = """
            UPDATE bookings
            SET status = %s, assigned_mechanic_email = %s
            WHERE id = %s
        """
        cursor.execute(query, (status, assigned_mechanic_email, booking_id))
        
        # Log Timeline
        if old_status != status:
            cursor.execute("""
                INSERT INTO booking_timeline (booking_id, status, remarks)
                VALUES (%s, %s, %s)
            """, (booking_id, status, f"Status updated by Admin from {old_status}"))

        # Update mechanic busy status
        if old_mech != assigned_mechanic_email:
            if old_mech:
                cursor.execute("UPDATE mechanics SET status = 'available' WHERE email = %s", (old_mech,))
            if assigned_mechanic_email:
                cursor.execute("UPDATE mechanics SET status = 'busy' WHERE email = %s", (assigned_mechanic_email,))
                add_notification(assigned_mechanic_email, "Job Reassigned", f"You have been assigned to Job ID {booking_id} by Admin.", "booking")
                
        # Free mechanic if status is completed or cancelled
        if status in ["completed", "cancelled"] and assigned_mechanic_email:
            cursor.execute("UPDATE mechanics SET status = 'available' WHERE email = %s", (assigned_mechanic_email,))

        conn.commit()
        
        # Notify Customer
        add_notification(
            booking["customer_email"], 
            "Booking Status Update", 
            f"Your booking status has been updated to '{status.replace('_', ' ').capitalize()}' by Admin.", 
            "booking"
        )

        return jsonify({"success": True, "message": "Booking updated successfully"})

    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": f"Update failed: {str(e)}"}), 500
    finally:
        cursor.close()
        conn.close()

@admin_bp.route("/api/admin/stats", methods=["GET"])
def admin_get_stats():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        today_str = date.today().strftime('%Y-%m-%d')
        
        # Payments is the verified revenue ledger. Its amount is already stored
        # in rupees, unlike bookings.amount which is stored in paise.
        cursor.execute("SELECT COALESCE(SUM(amount), 0) AS revenue FROM payments WHERE status = 'paid'")
        total_rev = float(cursor.fetchone()["revenue"] or 0)
        
        cursor.execute("SELECT COALESCE(SUM(amount), 0) AS revenue FROM payments WHERE status = 'paid' AND DATE(created_at) = %s", (today_str,))
        today_rev = float(cursor.fetchone()["revenue"] or 0)
        
        cursor.execute("SELECT COUNT(*) as count FROM bookings WHERE DATE(created_at) = %s", (today_str,))
        today_bookings = cursor.fetchone()["count"]
        
        cursor.execute("SELECT COUNT(*) as count FROM bookings WHERE status = 'completed'")
        completed_jobs = cursor.fetchone()["count"]
        
        cursor.execute("SELECT COUNT(*) as count FROM bookings WHERE status = 'pending'")
        pending_jobs = cursor.fetchone()["count"]
        
        cursor.execute("SELECT COUNT(*) as count FROM bookings WHERE status = 'cancelled'")
        cancelled_jobs = cursor.fetchone()["count"]
        
        cursor.execute("SELECT COUNT(*) as count FROM mechanics WHERE status != 'offline'")
        online_mechanics = cursor.fetchone()["count"]
        
        cursor.execute("SELECT COUNT(*) as count FROM users WHERE role = 'customer'")
        total_customers = cursor.fetchone()["count"]
        
        cursor.execute("SELECT COUNT(*) as count FROM subscriptions WHERE status = 'active'")
        active_subs = cursor.fetchone()["count"]

        # 2. Charts: Service distribution
        cursor.execute("SELECT service_type, COUNT(*) as count FROM bookings GROUP BY service_type")
        service_dist = cursor.fetchall()
        
        # 3. Monthly verified-payment revenue chart. Do not count booking
        # amounts here: one successful payment is represented by one paid row.
        cursor.execute("""
            SELECT DATE_FORMAT(created_at, '%b %Y') AS month, COALESCE(SUM(amount), 0) AS revenue
            FROM payments
            WHERE status = 'paid'
            GROUP BY MONTH(created_at), DATE_FORMAT(created_at, '%b %Y')
            ORDER BY MIN(created_at) ASC LIMIT 12
        """)
        monthly_rev = cursor.fetchall()
        for row in monthly_rev:
            row["revenue"] = float(row["revenue"] or 0)
        
        # 4. Weekly Revenue Chart
        cursor.execute("""
            SELECT DAYNAME(created_at) AS day, COALESCE(SUM(amount), 0) AS revenue
            FROM payments
            WHERE status = 'paid' AND created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
            GROUP BY DAYNAME(created_at)
        """)
        weekly_rev = cursor.fetchall()
        for row in weekly_rev:
            row["revenue"] = float(row["revenue"] or 0)

        # 5. Recent items
        cursor.execute("SELECT * FROM bookings ORDER BY id DESC LIMIT 5")
        recent_bookings = cursor.fetchall()
        
        cursor.execute("""
            SELECT p.id, p.booking_id, p.razorpay_order_id, p.razorpay_payment_id,
                   p.amount, p.status, p.created_at, b.customer_name
            FROM payments p 
            JOIN bookings b ON p.booking_id = b.id 
            WHERE p.status = 'paid'
            ORDER BY p.id DESC LIMIT 5
        """)
        recent_payments = cursor.fetchall()
        for payment in recent_payments:
            payment["amount"] = float(payment["amount"] or 0)
        
        cursor.execute("SELECT id, name, email, created_at FROM users WHERE role='customer' ORDER BY id DESC LIMIT 5")
        recent_customers = cursor.fetchall()

        cursor.execute("SELECT COUNT(*) AS count FROM payments WHERE status = 'paid'")
        successful_payments = cursor.fetchone()["count"]

        return jsonify({
            "success": True,
            "stats": {
                "total_income": total_rev,
                "total_revenue": total_rev,
                "today_income": today_rev,
                "today_revenue": today_rev,
                "today_bookings": today_bookings,
                "completed_jobs": completed_jobs,
                "pending_jobs": pending_jobs,
                "cancelled_jobs": cancelled_jobs,
                "successful_payments": successful_payments,
                "mechanics_online": online_mechanics,
                "customers_count": total_customers,
                "subscriptions_count": active_subs,
                "charts": {
                    "service_distribution": service_dist,
                    "monthly_revenue": monthly_rev,
                    "weekly_revenue": weekly_rev
                },
                "recent": {
                    "bookings": recent_bookings,
                    "payments": recent_payments,
                    "customers": recent_customers
                }
            }
        })
    except Exception as e:
        current_app.logger.exception("Admin income statistics query failed")
        return jsonify({"success": False, "message": f"Could not compute dashboard stats: {str(e)}"}), 500
    finally:
        cursor.close()
        conn.close()

@admin_bp.route("/api/admin/payments", methods=["GET"])
def admin_get_payments():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT p.*, b.customer_name, b.customer_email as booking_customer_email,
                   b.service_type, b.vehicle_type, q.status as quote_status,
                   q.total_amount as quote_total
            FROM payments p
            JOIN bookings b ON p.booking_id = b.id
            LEFT JOIN quotations q ON p.quote_id = q.id
            ORDER BY p.id DESC
        """)
        payments = cursor.fetchall()
        for p in payments:
            p["amount"] = float(p["amount"]) if p["amount"] is not None else 0.0
            if p.get("quote_total") is not None:
                p["quote_total"] = float(p["quote_total"])
        return jsonify({"success": True, "payments": payments})
    except Exception as e:
        return jsonify({"success": False, "message": f"Could not fetch payments: {str(e)}"}), 500
    finally:
        cursor.close()
        conn.close()

# Mechanics CRUD
@admin_bp.route("/api/admin/mechanics", methods=["GET"])
def admin_manage_mechanics():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM mechanics ORDER BY id DESC")
        mechanics = cursor.fetchall()
        return jsonify({"success": True, "mechanics": mechanics})
            
    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@admin_bp.route("/api/admin/mechanics", methods=["POST"])
def admin_create_mechanic():
    """Create mechanic accounts only from an authenticated administrator session."""
    authenticated_user = session.get("authenticated_user")
    if not authenticated_user or authenticated_user.get("role") != "admin":
        return jsonify({"success": False, "message": "Administrator login is required to create mechanics"}), 403

    data = request.get_json() or {}
    name = sanitize_input(data.get("name"))
    email = sanitize_input(data.get("email"))
    phone = sanitize_input(data.get("phone"))
    password = data.get("password")

    if not name or not email or not password or not phone:
        return jsonify({"success": False, "message": "Name, email, password, and phone are required"}), 400
    if not is_valid_email(email):
        return jsonify({"success": False, "message": "Please enter a valid email address"}), 400
    if not isinstance(password, str) or len(password) < 8:
        return jsonify({"success": False, "message": "Password must be at least 8 characters"}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
        if cursor.fetchone():
            return jsonify({"success": False, "message": "Email already registered"}), 409

        cursor.execute("""
            INSERT INTO users (name, email, password, role)
            VALUES (%s, %s, %s, 'mechanic')
        """, (name, email, hash_password(password)))
        cursor.execute("""
            INSERT INTO mechanics (name, email, phone, status, latitude, longitude)
            VALUES (%s, %s, %s, 'available', 17.385, 78.4867)
        """, (name, email, phone))
        conn.commit()
        return jsonify({"success": True, "message": "Mechanic account created successfully"}), 201
    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": f"Mechanic creation failed: {str(e)}"}), 500
    finally:
        cursor.close()
        conn.close()

@admin_bp.route("/api/admin/mechanics/<int:mechanic_id>", methods=["PUT", "DELETE"])
def admin_edit_mechanic(mechanic_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        if request.method == "PUT":
            data = request.get_json()
            name = sanitize_input(data.get("name"))
            phone = sanitize_input(data.get("phone"))
            status = sanitize_input(data.get("status"))
            
            cursor.execute("SELECT * FROM mechanics WHERE id = %s", (mechanic_id,))
            mech = cursor.fetchone()
            if not mech:
                return jsonify({"success": False, "message": "Mechanic not found"}), 404
                
            cursor.execute("""
                UPDATE mechanics 
                SET name = %s, phone = %s, status = %s 
                WHERE id = %s
            """, (name, phone, status, mechanic_id))
            
            # Sync user name
            cursor.execute("UPDATE users SET name = %s WHERE email = %s AND role = 'mechanic'", (name, mech["email"]))
            conn.commit()
            return jsonify({"success": True, "message": "Mechanic updated successfully"})
            
        elif request.method == "DELETE":
            cursor.execute("SELECT * FROM mechanics WHERE id = %s", (mechanic_id,))
            mech = cursor.fetchone()
            if not mech:
                return jsonify({"success": False, "message": "Mechanic not found"}), 404
                
            cursor.execute("DELETE FROM mechanics WHERE id = %s", (mechanic_id,))
            cursor.execute("DELETE FROM users WHERE email = %s AND role = 'mechanic'", (mech["email"],))
            conn.commit()
            return jsonify({"success": True, "message": "Mechanic deleted successfully"})
            
    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# Customers Management
@admin_bp.route("/api/admin/customers", methods=["GET"])
def admin_get_customers():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id, name, email, created_at FROM users WHERE role = 'customer' ORDER BY id DESC")
        customers = cursor.fetchall()
        return jsonify({"success": True, "customers": customers})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# Pricing / Packages Management
@admin_bp.route("/api/admin/packages", methods=["GET"])
def admin_get_packages():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM service_packages ORDER BY id ASC")
        packages = cursor.fetchall()
        return jsonify({"success": True, "packages": packages})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@admin_bp.route("/api/admin/packages/<int:package_id>", methods=["PUT"])
def admin_update_package(package_id):
    data = request.get_json()
    price = data.get("price")
    desc = data.get("description")
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            UPDATE service_packages 
            SET price = %s, description = %s 
            WHERE id = %s
        """, (price, desc, package_id))
        conn.commit()
        return jsonify({"success": True, "message": "Service pricing updated successfully"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@admin_bp.route("/api/admin/mechanics/status-update", methods=["PUT"])
def admin_mechanic_status_update():
    data = request.get_json()
    email = data.get("email")
    status = data.get("status")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE mechanics SET status = %s WHERE email = %s", (status, email))
        conn.commit()
        return jsonify({"success": True, "message": "Duty status updated successfully"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500
    finally:
        cursor.close()
        conn.close()
