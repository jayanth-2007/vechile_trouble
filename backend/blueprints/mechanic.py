from flask import Blueprint, request, jsonify
from database import get_db_connection
from services.notification_service import add_notification
from blueprints.bookings import assign_nearest_mechanic
import datetime

mechanic_bp = Blueprint("mechanic", __name__)
VALID_JOB_STATUSES = {"pending", "accepted", "on_the_way", "arrived", "started", "completed", "cancelled"}

@mechanic_bp.route("/api/mechanic/bookings/<mechanic_email>", methods=["GET"])
def mechanic_get_bookings(mechanic_email):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = """
            SELECT * FROM bookings
            WHERE assigned_mechanic_email = %s
            ORDER BY id DESC
        """
        cursor.execute(query, (mechanic_email,))
        bookings = cursor.fetchall()
        return jsonify({"success": True, "bookings": bookings})
    except Exception as e:
        return jsonify({"success": False, "message": f"Could not fetch mechanic jobs: {str(e)}"}), 500
    finally:
        cursor.close()
        conn.close()

@mechanic_bp.route("/api/mechanic/bookings/<int:booking_id>", methods=["PUT"])
def mechanic_update_booking_status(booking_id):
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "message": "No data provided"}), 400

    status = data.get("status") # e.g. 'accepted', 'on_the_way', 'arrived', 'started', 'completed', 'cancelled'
    remarks = data.get("remarks", f"Status updated by Mechanic to {status}")

    if not status:
        return jsonify({"success": False, "message": "Status is required"}), 400
    if status not in VALID_JOB_STATUSES:
        return jsonify({"success": False, "message": "Unsupported job status"}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM bookings WHERE id = %s", (booking_id,))
        booking = cursor.fetchone()
        
        if not booking:
            return jsonify({"success": False, "message": "Booking not found"}), 404

        mech_email = booking["assigned_mechanic_email"]

        reassigned_mechanic = None

        # A rejected job returns to dispatch and retries the next nearby mechanic.
        if status == "pending":
            cursor.execute("""
                UPDATE bookings
                SET status = %s, assigned_mechanic_email = NULL
                WHERE id = %s
            """, (status, booking_id))
            if mech_email:
                cursor.execute("UPDATE mechanics SET status = 'available' WHERE email = %s", (mech_email,))
            if booking["latitude"] is not None and booking["longitude"] is not None:
                reassigned_mechanic = assign_nearest_mechanic(
                    cursor,
                    booking_id,
                    float(booking["latitude"]),
                    float(booking["longitude"]),
                    booking["service_type"],
                    {mech_email} if mech_email else set()
                )
        elif status == "completed":
            cursor.execute("""
                UPDATE bookings
                SET status = %s, completed_at = CURRENT_TIMESTAMP
                WHERE id = %s
            """, (status, booking_id))
        else:
            cursor.execute("""
                UPDATE bookings
                SET status = %s
                WHERE id = %s
            """, (status, booking_id))

        # Update mechanic state
        if status in ["pending", "completed", "cancelled"]:
            if mech_email:
                cursor.execute("UPDATE mechanics SET status = 'available' WHERE email = %s", (mech_email,))
        else:
            if mech_email:
                cursor.execute("UPDATE mechanics SET status = 'busy' WHERE email = %s", (mech_email,))

        final_status = "assigned" if reassigned_mechanic else status

        # Log timeline
        cursor.execute("""
            INSERT INTO booking_timeline (booking_id, status, remarks)
            VALUES (%s, %s, %s)
        """, (booking_id, final_status, remarks))

        conn.commit()

        if reassigned_mechanic:
            add_notification(reassigned_mechanic["email"], "New Service Request Assigned", f"You have been assigned to job ID {booking_id}.", "booking")
            add_notification(booking["customer_email"], "Mechanic Reassigned", f"{reassigned_mechanic['name']} has been assigned to your request.", "booking")

        # Notify Customer
        add_notification(
            booking["customer_email"], 
            "Booking Status Update", 
            f"Your service request (ID: {booking_id}) status is now: '{final_status.replace('_', ' ').capitalize()}'.", 
            "booking"
        )

        return jsonify({
            "success": True,
            "message": "Job status updated successfully",
            "status": final_status,
            "mechanic": reassigned_mechanic
        })

    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": f"Status update failed: {str(e)}"}), 500
    finally:
        cursor.close()
        conn.close()

@mechanic_bp.route("/api/mechanic/location", methods=["POST"])
def update_mechanic_location():
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "message": "No data provided"}), 400

    email = data.get("mechanic_email")
    booking_id = data.get("booking_id")
    lat = data.get("latitude")
    lng = data.get("longitude")

    if not email or not lat or not lng:
        return jsonify({"success": False, "message": "Missing email, lat, or lng details"}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Update mechanics main location
        cursor.execute("""
            UPDATE mechanics 
            SET latitude = %s, longitude = %s, last_seen = CURRENT_TIMESTAMP
            WHERE email = %s
        """, (lat, lng, email))

        # Log every update so dispatch can use a fresh latest location.
        cursor.execute("""
            INSERT INTO mechanic_locations (mechanic_email, booking_id, latitude, longitude)
            VALUES (%s, %s, %s, %s)
        """, (email, booking_id, lat, lng))

        conn.commit()
        return jsonify({"success": True, "message": "Location updated successfully"})
    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": f"Failed to update location: {str(e)}"}), 500
    finally:
        cursor.close()
        conn.close()

@mechanic_bp.route("/api/mechanic/stats/<email>", methods=["GET"])
def get_mechanic_stats(email):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Compute dynamic stats
        cursor.execute("""
            SELECT IFNULL(SUM(amount), 0) as earnings 
            FROM bookings 
            WHERE assigned_mechanic_email = %s AND status = 'completed' AND payment_status = 'paid'
        """, (email,))
        earnings = cursor.fetchone()["earnings"] / 100.0

        cursor.execute("""
            SELECT COUNT(*) as jobs 
            FROM bookings 
            WHERE assigned_mechanic_email = %s AND status = 'completed'
        """, (email,))
        completed_jobs = cursor.fetchone()["jobs"]

        # Fetch Average rating
        cursor.execute("SELECT ratings_count, average_rating FROM mechanics WHERE email = %s", (email,))
        rating_data = cursor.fetchone()
        
        avg_rating = float(rating_data["average_rating"]) if rating_data else 0.0
        ratings_count = rating_data["ratings_count"] if rating_data else 0

        # Fetch reviews
        cursor.execute("""
            SELECT * FROM reviews 
            WHERE mechanic_email = %s AND status = 'approved' 
            ORDER BY id DESC LIMIT 5
        """, (email,))
        reviews = cursor.fetchall()

        return jsonify({
            "success": True,
            "stats": {
                "earnings": earnings,
                "completed_jobs": completed_jobs,
                "average_rating": avg_rating,
                "ratings_count": ratings_count,
                "recent_reviews": reviews
            }
        })
    except Exception as e:
        return jsonify({"success": False, "message": f"Could not fetch stats: {str(e)}"}), 500
    finally:
        cursor.close()
        conn.close()
