from flask import Blueprint, request, jsonify
from database import get_db_connection
from utils.security import sanitize_input

vehicles_bp = Blueprint("vehicles", __name__)

@vehicles_bp.route("/api/vehicles/<email>", methods=["GET"])
def get_vehicles(email):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM vehicles WHERE customer_email = %s ORDER BY id DESC", (email,))
        vehicles = cursor.fetchall()
        return jsonify({"success": True, "vehicles": vehicles})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@vehicles_bp.route("/api/vehicles", methods=["POST"])
def add_vehicle():
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "message": "No data provided"}), 400

    email = sanitize_input(data.get("customer_email"))
    make = sanitize_input(data.get("make"))
    model = sanitize_input(data.get("model"))
    year = data.get("year")
    license_plate = sanitize_input(data.get("license_plate"))
    vehicle_type = sanitize_input(data.get("type")) # Bike, Car, SUV

    if not email or not make or not model or not year or not license_plate or not vehicle_type:
        return jsonify({"success": False, "message": "Missing vehicle details"}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            INSERT INTO vehicles (customer_email, make, model, year, license_plate, type)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (email, make, model, int(year), license_plate, vehicle_type))
        conn.commit()
        return jsonify({"success": True, "message": "Vehicle profile added successfully"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@vehicles_bp.route("/api/vehicles/<int:vehicle_id>", methods=["DELETE"])
def delete_vehicle(vehicle_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("DELETE FROM vehicles WHERE id = %s", (vehicle_id,))
        conn.commit()
        return jsonify({"success": True, "message": "Vehicle profile removed successfully"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500
    finally:
        cursor.close()
        conn.close()
