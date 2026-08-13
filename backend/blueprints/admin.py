from flask import Blueprint, request, jsonify
from database import get_db_connection
from utils.security import hash_password, sanitize_input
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
        
        # 1. Stat cards counts
        cursor.execute("SELECT IFNULL(SUM(amount), 0) as rev FROM bookings WHERE payment_status = 'paid'")
        total_rev = cursor.fetchone()["rev"] / 100.0
        
        cursor.execute("SELECT IFNULL(SUM(amount), 0) as rev FROM bookings WHERE payment_status = 'paid' AND DATE(created_at) = %s", (today_str,))
        today_rev = cursor.fetchone()["rev"] / 100.0
        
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
        
        # 3. Monthly Revenue Chart
        cursor.execute("""
            SELECT DATE_FORMAT(created_at, '%b %Y') as month, SUM(amount)/100.0 as revenue 
            FROM bookings 
            WHERE payment_status = 'paid' 
            GROUP BY MONTH(created_at), DATE_FORMAT(created_at, '%b %Y')
            ORDER BY MIN(created_at) ASC LIMIT 12
        """)
        monthly_rev = cursor.fetchall()
        
        # 4. Weekly Revenue Chart
        cursor.execute("""
            SELECT DAYNAME(created_at) as day, SUM(amount)/100.0 as revenue 
            FROM bookings 
            WHERE payment_status = 'paid' AND created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
            GROUP BY DAYNAME(created_at)
        """)
        weekly_rev = cursor.fetchall()

        # 5. Recent items
        cursor.execute("SELECT * FROM bookings ORDER BY id DESC LIMIT 5")
        recent_bookings = cursor.fetchall()
        
        cursor.execute("""
            SELECT p.*, b.customer_name 
            FROM payments p 
            JOIN bookings b ON p.booking_id = b.id 
            ORDER BY p.id DESC LIMIT 5
        """)
        recent_payments = cursor.fetchall()
        
        cursor.execute("SELECT id, name, email, created_at FROM users WHERE role='customer' ORDER BY id DESC LIMIT 5")
        recent_customers = cursor.fetchall()

        return jsonify({
            "success": True,
            "stats": {
                "total_revenue": total_rev,
                "today_revenue": today_rev,
                "today_bookings": today_bookings,
                "completed_jobs": completed_jobs,
                "pending_jobs": pending_jobs,
                "cancelled_jobs": cancelled_jobs,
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
        return jsonify({"success": False, "message": f"Could not compute dashboard stats: {str(e)}"}), 500
    finally:
        cursor.close()
        conn.close()

# Mechanics CRUD
@admin_bp.route("/api/admin/mechanics", methods=["GET", "POST"])
def admin_manage_mechanics():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        if request.method == "GET":
            cursor.execute("SELECT * FROM mechanics ORDER BY id DESC")
            mechanics = cursor.fetchall()
            return jsonify({"success": True, "mechanics": mechanics})
            
        elif request.method == "POST":
            data = request.get_json()
            name = sanitize_input(data.get("name"))
            email = sanitize_input(data.get("email"))
            phone = sanitize_input(data.get("phone", "9876543210"))
            password = data.get("password", "1234")
            
            if not name or not email:
                return jsonify({"success": False, "message": "Name and email are required"}), 400
                
            # Create user login account
            hashed_pwd = hash_password(password)
            cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
            if cursor.fetchone():
                return jsonify({"success": False, "message": "Email already registered"}), 400
                
            cursor.execute("""
                INSERT INTO users (name, email, password, role)
                VALUES (%s, %s, %s, 'mechanic')
            """, (name, email, hashed_pwd))
            
            # Create mechanic entry
            cursor.execute("""
                INSERT INTO mechanics (name, email, phone, status, latitude, longitude)
                VALUES (%s, %s, %s, 'available', 17.385, 78.4867)
            """, (name, email, phone))
            
            conn.commit()
            return jsonify({"success": True, "message": "Mechanic added successfully"})
            
    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": str(e)}), 500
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
