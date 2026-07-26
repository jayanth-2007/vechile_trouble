from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector

import razorpay
from datetime import date, timedelta
from math import radians, sin, cos, sqrt, atan2

app = Flask(__name__)
CORS(app)

RAZORPAY_KEY_ID = "rzp_test_SZ1bHlDxNB40Sf"
RAZORPAY_KEY_SECRET = "IhGBR5uvJZtyZ3EFO7ami1F2"

razorpay_client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="0315",
    database="vehicle_trouble"
)

cursor = db.cursor(dictionary=True)
def calculate_distance(lat1, lon1, lat2, lon2):

    R = 6371

    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)

    a = (
        sin(dlat / 2) ** 2
        +
        cos(radians(lat1))
        *
        cos(radians(lat2))
        *
        sin(dlon / 2) ** 2
    )

    c = 2 * atan2(
        sqrt(a),
        sqrt(1 - a)
    )

    return R * c


def find_nearest_mechanic(customer_lat, customer_lng):

    cursor.execute("""
        SELECT *
        FROM mechanics
        WHERE status='available'
    """)

    mechanics = cursor.fetchall()

    if not mechanics:
        return None

    nearest = None
    nearest_distance = 999999

    for mechanic in mechanics:

        if (
            mechanic["latitude"] is None
            or
            mechanic["longitude"] is None
        ):
            continue

        distance = calculate_distance(
            customer_lat,
            customer_lng,
            mechanic["latitude"],
            mechanic["longitude"]
        )

        if distance < nearest_distance:

            nearest_distance = distance
            nearest = mechanic

    if nearest:
        return nearest["email"]

    return None
from math import radians, sin, cos, sqrt, atan2


def calculate_distance(
    lat1,
    lon1,
    lat2,
    lon2
):

    R = 6371

    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)

    a = (
        sin(dlat / 2) ** 2
        +
        cos(radians(lat1))
        *
        cos(radians(lat2))
        *
        sin(dlon / 2) ** 2
    )

    c = 2 * atan2(
        sqrt(a),
        sqrt(1 - a)
    )

    return R * c


def find_nearest_mechanic(
    customer_lat,
    customer_lng
):

    cursor.execute("""
        SELECT *
        FROM mechanics
        WHERE status='available'
    """)

    mechanics = cursor.fetchall()

    if not mechanics:
        return None

    nearest = None
    nearest_distance = 999999

    for mechanic in mechanics:

        if (
            mechanic["latitude"] is None
            or
            mechanic["longitude"] is None
        ):
            continue

        distance = calculate_distance(
            customer_lat,
            customer_lng,
            mechanic["latitude"],
            mechanic["longitude"]
        )

        if distance < nearest_distance:

            nearest_distance = distance
            nearest = mechanic

    if nearest:
        return nearest["email"]

    return None
@app.route("/")
def home():
    return "Vehicle Trouble backend is running"

@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json()

    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    role = data.get("role", "customer")

    try:
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        existing_user = cursor.fetchone()

        if existing_user:
            return jsonify({
                "success": False,
                "message": "Email already registered"
            })

        query = """
            INSERT INTO users (name, email, password, role)
            VALUES (%s, %s, %s, %s)
        """
        cursor.execute(query, (name, email, password, role))
        db.commit()

        return jsonify({
            "success": True,
            "message": "User registered successfully"
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Registration failed: {str(e)}"
        })

@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()

    email = data.get("email")
    password = data.get("password")
    role = data.get("role")

    try:
        query = "SELECT * FROM users WHERE email = %s AND password = %s AND role = %s"
        cursor.execute(query, (email, password, role))
        user = cursor.fetchone()

        if user:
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

        return jsonify({
            "success": False,
            "message": "Invalid email, password, or role"
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Login failed: {str(e)}"
        })

@app.route("/api/bookings", methods=["POST"])
def create_booking():
    data = request.get_json()

    customer_name = data.get("customer_name")
    customer_email = data.get("customer_email")
    service_type = data.get("service_type")
    vehicle_type = data.get("vehicle_type")
    location = data.get("location")
    latitude = data.get("latitude")
    longitude = data.get("longitude")
    issue_text = data.get("issue_text", "")

    fuel_type = data.get("fuel_type")
    litres = data.get("litres")

    if litres == "" or litres is None:
        litres = None
    subscription_type = data.get("subscription_type", "one_time")

    assigned_mechanic_email = None

    if (
        service_type == "mechanic"
        and latitude
        and longitude
    ):

        assigned_mechanic_email = find_nearest_mechanic(
            float(latitude),
            float(longitude)
        )

        if assigned_mechanic_email:
            status = "assigned"
        else:
            status = "pending"

    else:
        status = "pending"

    payment_status = "not_required"
    amount = None
    is_subscription = False
    remaining_washes = 0
    subscription_start = None
    subscription_end = None
    if service_type == "refuel":
        payment_status = "pending"
        litres = float(litres or 0)

        petrol_price = 105
        diesel_price = 95

        if litres <= 0:
            return jsonify({
                "success": False,
                "message": "Please enter valid litres"
            })

        if fuel_type == "petrol":
            amount = int(litres * petrol_price * 100)
        elif fuel_type == "diesel":
            amount = int(litres * diesel_price * 100)
        else:
            return jsonify({
                "success": False,
                "message": "Invalid fuel type"
            })

    elif service_type == "car_wash":
        payment_status = "pending"

        if subscription_type == "one_time":
            amount = 19900
        elif subscription_type == "weekly":
            amount = 69900
            is_subscription = True
            remaining_washes = 4
            subscription_start = date.today()
            subscription_end = date.today() + timedelta(days=7)
        elif subscription_type == "monthly":
            amount = 129900
            is_subscription = True
            remaining_washes = 8
            subscription_start = date.today()
            subscription_end = date.today() + timedelta(days=30)
        else:
            return jsonify({
                "success": False,
                "message": "Invalid subscription type"
            })

    try:
        query = """
            INSERT INTO bookings
            (
                customer_email,
                customer_name,
                service_type,
                vehicle_type,
                location,
                latitude,
                longitude,
                issue_text,
                status,
                payment_status,
                amount,
                assigned_mechanic_email,
                fuel_type,
                litres,
                subscription_type,
                subscription_start,
                subscription_end,
                remaining_washes,
                is_subscription
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        cursor.execute(query, (
            customer_email,
            customer_name,
            service_type,
            vehicle_type,
            location,
            latitude,
            longitude,
            issue_text,
            status,
            payment_status,
            amount,
            assigned_mechanic_email,
            fuel_type,
            litres,
            subscription_type,
            subscription_start,
            subscription_end,
            remaining_washes,
            is_subscription
        ))
        db.commit()
        booking_id = cursor.lastrowid

        if assigned_mechanic_email:

            cursor.execute("""
                UPDATE mechanics
                SET status='busy'
                WHERE email=%s
            """, (
                assigned_mechanic_email,
            ))

            db.commit()

        return jsonify({
            "success": True,
            "message": "Booking created successfully",
            "booking_id": booking_id,
            "assigned_mechanic": assigned_mechanic_email,
            "payment_status": payment_status,
            "amount": amount
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Booking failed: {str(e)}"
        })

@app.route("/api/bookings/<email>", methods=["GET"])
def get_bookings(email):
    try:
        query = "SELECT * FROM bookings WHERE customer_email = %s ORDER BY id DESC"
        cursor.execute(query, (email,))
        bookings = cursor.fetchall()

        return jsonify({
            "success": True,
            "bookings": bookings
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Could not fetch bookings: {str(e)}",
            "bookings": []
        })

@app.route("/api/payments/create-order", methods=["POST"])
def create_payment_order():
    data = request.get_json()
    booking_id = data.get("booking_id")

    try:
        cursor.execute("SELECT * FROM bookings WHERE id = %s", (booking_id,))
        booking = cursor.fetchone()

        if not booking:
            return jsonify({"success": False, "message": "Booking not found"}), 404

        if booking["service_type"] not in ["refuel", "car_wash"]:
            return jsonify({"success": False, "message": "Payment not required for this service"}), 400

        if not booking.get("amount"):
            return jsonify({"success": False, "message": "Booking amount missing"}), 400

        order_data = {
            "amount": int(booking["amount"]),
            "currency": "INR",
            "receipt": f"booking_{booking_id}",
            "notes": {
                "booking_id": str(booking_id),
                "customer_email": booking["customer_email"]
            }
        }

        order = razorpay_client.order.create(data=order_data)

        return jsonify({
            "success": True,
            "order_id": order["id"],
            "amount": order["amount"],
            "currency": order["currency"],
            "key_id": RAZORPAY_KEY_ID,
            "booking": booking
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500

@app.route("/api/payments/verify", methods=["POST"])
def verify_payment():
    data = request.get_json()

    booking_id = data.get("booking_id")
    razorpay_order_id = data.get("razorpay_order_id")
    razorpay_payment_id = data.get("razorpay_payment_id")
    razorpay_signature = data.get("razorpay_signature")

    try:
        params_dict = {
            "razorpay_order_id": razorpay_order_id,
            "razorpay_payment_id": razorpay_payment_id,
            "razorpay_signature": razorpay_signature
        }

        razorpay_client.utility.verify_payment_signature(params_dict)

        cursor.execute(
            "UPDATE bookings SET payment_status = 'paid' WHERE id = %s",
            (booking_id,)
        )
        db.commit()

        return jsonify({
            "success": True,
            "message": "Payment verified successfully"
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Signature verification failed: {str(e)}"
        }), 400

@app.route("/api/admin/bookings", methods=["GET"])
def admin_get_all_bookings():
    try:
        cursor.execute("SELECT * FROM bookings ORDER BY id DESC")
        bookings = cursor.fetchall()

        return jsonify({
            "success": True,
            "bookings": bookings
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Could not fetch all bookings: {str(e)}",
            "bookings": []
        })

@app.route("/api/admin/bookings/<int:booking_id>", methods=["PUT"])
def admin_update_booking(booking_id):
    data = request.get_json()
    status = data.get("status")
    assigned_mechanic_email = data.get("assigned_mechanic_email")

    try:
        query = """
            UPDATE bookings
            SET status = %s, assigned_mechanic_email = %s
            WHERE id = %s
        """
        cursor.execute(query, (status, assigned_mechanic_email, booking_id))
        db.commit()

        return jsonify({
            "success": True,
            "message": "Booking updated successfully"
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Update failed: {str(e)}"
        })

@app.route("/api/mechanic/bookings/<mechanic_email>", methods=["GET"])
def mechanic_get_bookings(mechanic_email):
    try:
        query = """
            SELECT * FROM bookings
            WHERE assigned_mechanic_email = %s
            ORDER BY id DESC
        """
        cursor.execute(query, (mechanic_email,))
        bookings = cursor.fetchall()

        return jsonify({
            "success": True,
            "bookings": bookings
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Could not fetch mechanic jobs: {str(e)}",
            "bookings": []
        })

@app.route("/api/mechanic/bookings/<int:booking_id>", methods=["PUT"])
def mechanic_update_booking_status(booking_id):
    data = request.get_json()
    status = data.get("status")

    try:

        cursor.execute(
            """
            UPDATE bookings
            SET status=%s
            WHERE id=%s
            """,
            (
                status,
                booking_id
            )
        )

        if status == "completed":

            cursor.execute("""
                SELECT assigned_mechanic_email
                FROM bookings
                WHERE id=%s
            """, (
                booking_id,
            ))

            booking = cursor.fetchone()

            if booking:

                cursor.execute("""
                    UPDATE mechanics
                    SET status='available'
                    WHERE email=%s
                """, (
                    booking["assigned_mechanic_email"],
                ))

        db.commit()

        return jsonify({
            "success": True,
            "message": "Job status updated successfully"
        })

    except Exception as e:

        return jsonify({
            "success": False,
            "message": f"Status update failed: {str(e)}"
        })

if __name__ == "__main__":
    app.run(debug=True)