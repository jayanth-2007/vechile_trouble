from flask import Blueprint, request, jsonify
from database import get_db_connection
from utils.security import sanitize_input

notifications_bp = Blueprint("notifications", __name__)

@notifications_bp.route("/api/notifications/<email>", methods=["GET"])
def get_notifications(email):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT * FROM notifications 
            WHERE user_email = %s 
            ORDER BY id DESC LIMIT 50
        """, (email,))
        notifications = cursor.fetchall()
        return jsonify({"success": True, "notifications": notifications})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@notifications_bp.route("/api/notifications/read", methods=["POST"])
def mark_read():
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "message": "No data provided"}), 400

    notification_id = data.get("notification_id")
    user_email = sanitize_input(data.get("user_email"))

    if not notification_id and not user_email:
        return jsonify({"success": False, "message": "notification_id or user_email is required"}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        if notification_id:
            cursor.execute("UPDATE notifications SET read_status = 1 WHERE id = %s", (notification_id,))
        elif user_email:
            cursor.execute("UPDATE notifications SET read_status = 1 WHERE user_email = %s", (user_email,))
            
        conn.commit()
        return jsonify({"success": True, "message": "Notifications marked as read"})
    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": str(e)}), 500
    finally:
        cursor.close()
        conn.close()
