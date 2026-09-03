from flask import Blueprint, request, jsonify, session
from database import get_db_connection
from utils.security import hash_password, check_password, is_valid_email, sanitize_input

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/api/register", methods=["POST"])
def register():
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "message": "No data provided"}), 400

    name = sanitize_input(data.get("name"))
    email = sanitize_input(data.get("email"))
    password = data.get("password")

    if not name or not email or not password:
        return jsonify({"success": False, "message": "All fields are required"}), 400
    if not is_valid_email(email):
        return jsonify({"success": False, "message": "Please enter a valid email address"}), 400
    if len(password) < 8:
        return jsonify({"success": False, "message": "Password must be at least 8 characters"}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        existing_user = cursor.fetchone()

        if existing_user:
            return jsonify({"success": False, "message": "Email already registered"}), 400

        hashed_pwd = hash_password(password)
        query = """
            INSERT INTO users (name, email, password, role)
            VALUES (%s, %s, %s, %s)
        """
        # Public registration is customer-only. Intentionally ignore any role
        # submitted by a modified browser client.
        cursor.execute(query, (name, email, hashed_pwd, "customer"))
            
        conn.commit()
        return jsonify({"success": True, "message": "Customer account registered successfully", "role": "customer"})

    except Exception as e:
        return jsonify({"success": False, "message": f"Registration failed: {str(e)}"}), 500
    finally:
        cursor.close()
        conn.close()

@auth_bp.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "message": "No data provided"}), 400

    email = sanitize_input(data.get("email"))
    password = data.get("password")
    role = sanitize_input(data.get("role"))

    if not email or not password or not role:
        return jsonify({"success": False, "message": "All fields are required"}), 400
    if role not in {"customer", "mechanic", "admin"} or not is_valid_email(email):
        return jsonify({"success": False, "message": "Invalid login details"}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = "SELECT * FROM users WHERE email = %s AND role = %s"
        cursor.execute(query, (email, role))
        user = cursor.fetchone()

        if user and check_password(password, user["password"]):
            session["authenticated_user"] = {
                "id": user["id"],
                "email": user["email"],
                "role": user["role"]
            }
            return jsonify({
                "success": True,
                "message": f"{role.capitalize()} login successful",
                "user": {
                    "id": user["id"],
                    "name": user["name"],
                    "email": user["email"],
                    "role": user["role"]
                }
            })

        return jsonify({"success": False, "message": "Invalid email, password, or role"}), 401

    except Exception as e:
        return jsonify({"success": False, "message": f"Login failed: {str(e)}"}), 500
    finally:
        cursor.close()
        conn.close()

@auth_bp.route("/api/logout", methods=["POST"])
def logout():
    session.pop("authenticated_user", None)
    return jsonify({"success": True, "message": "Logged out successfully"})
