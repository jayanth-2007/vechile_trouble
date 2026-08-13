from flask import Blueprint, request, jsonify
from database import get_db_connection
from utils.security import sanitize_input

reviews_bp = Blueprint("reviews", __name__)

@reviews_bp.route("/api/reviews", methods=["POST"])
def submit_review():
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "message": "No data provided"}), 400

    booking_id = data.get("booking_id")
    customer_email = sanitize_input(data.get("customer_email"))
    rating = data.get("rating")
    comment = sanitize_input(data.get("comment", ""))
    image_path = sanitize_input(data.get("image_path", ""))

    if not booking_id or not customer_email or not rating:
        return jsonify({"success": False, "message": "Missing required review fields"}), 400

    try:
        rating = int(rating)
        if rating < 1 or rating > 5:
            return jsonify({"success": False, "message": "Rating must be between 1 and 5"}), 400
    except ValueError:
        return jsonify({"success": False, "message": "Rating must be a valid integer"}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Check if booking exists and get mechanic email
        cursor.execute("SELECT * FROM bookings WHERE id = %s", (booking_id,))
        booking = cursor.fetchone()
        if not booking:
            return jsonify({"success": False, "message": "Booking not found"}), 404

        mechanic_email = booking["assigned_mechanic_email"]

        # Insert review
        cursor.execute("""
            INSERT INTO reviews (booking_id, customer_email, mechanic_email, rating, comment, image_path, status)
            VALUES (%s, %s, %s, %s, %s, %s, 'approved')
        """, (booking_id, customer_email, mechanic_email, rating, comment, image_path))
        
        # If there's an assigned mechanic, update their rating in the mechanics table
        if mechanic_email:
            cursor.execute("""
                SELECT COUNT(*) as count, AVG(rating) as avg_rating 
                FROM reviews 
                WHERE mechanic_email = %s AND status = 'approved'
            """, (mechanic_email,))
            ratings_stats = cursor.fetchone()
            
            cnt = ratings_stats["count"]
            avg = float(ratings_stats["avg_rating"]) if ratings_stats["avg_rating"] is not None else 0.0
            
            cursor.execute("""
                UPDATE mechanics 
                SET ratings_count = %s, average_rating = %s 
                WHERE email = %s
            """, (cnt, avg, mechanic_email))

        conn.commit()
        return jsonify({"success": True, "message": "Review submitted and approved successfully"})
    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@reviews_bp.route("/api/reviews/<mechanic_email>", methods=["GET"])
def get_mechanic_reviews(mechanic_email):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT * FROM reviews 
            WHERE mechanic_email = %s AND status = 'approved' 
            ORDER BY id DESC
        """, (mechanic_email,))
        reviews = cursor.fetchall()
        return jsonify({"success": True, "reviews": reviews})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@reviews_bp.route("/api/admin/reviews", methods=["GET"])
def admin_get_reviews():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM reviews ORDER BY id DESC")
        reviews = cursor.fetchall()
        return jsonify({"success": True, "reviews": reviews})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@reviews_bp.route("/api/admin/reviews/<int:review_id>", methods=["PUT"])
def admin_moderate_review(review_id):
    data = request.get_json()
    status = sanitize_input(data.get("status")) # approved, flagged, pending
    
    if not status:
        return jsonify({"success": False, "message": "Status is required"}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("UPDATE reviews SET status = %s WHERE id = %s", (status, review_id))
        
        # If status was updated, recalculate mechanic rating as well
        cursor.execute("SELECT mechanic_email FROM reviews WHERE id = %s", (review_id,))
        rev = cursor.fetchone()
        
        if rev and rev["mechanic_email"]:
            mech_email = rev["mechanic_email"]
            cursor.execute("""
                SELECT COUNT(*) as count, AVG(rating) as avg_rating 
                FROM reviews 
                WHERE mechanic_email = %s AND status = 'approved'
            """, (mech_email,))
            ratings_stats = cursor.fetchone()
            
            cnt = ratings_stats["count"]
            avg = float(ratings_stats["avg_rating"]) if ratings_stats["avg_rating"] is not None else 0.0
            
            cursor.execute("""
                UPDATE mechanics 
                SET ratings_count = %s, average_rating = %s 
                WHERE email = %s
            """, (cnt, avg, mech_email))

        conn.commit()
        return jsonify({"success": True, "message": "Review moderated successfully"})
    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": str(e)}), 500
    finally:
        cursor.close()
        conn.close()
