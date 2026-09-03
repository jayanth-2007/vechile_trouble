from flask import Blueprint, request, jsonify
from database import get_db_connection
from utils.geo import calculate_distance
from services.notification_service import add_notification
from datetime import date, timedelta
from math import isfinite

bookings_bp = Blueprint("bookings", __name__)
VALID_SERVICES = {"mechanic", "refuel", "car_wash", "battery", "tire_repair", "towing"}
VALID_SUBSCRIPTIONS = {"one_time", "weekly", "monthly"}
ASSIGNABLE_SERVICES = {"mechanic", "refuel", "car_wash", "battery", "tire_repair", "towing"}
ACTIVE_BOOKING_STATUSES = ("assigned", "accepted", "on_the_way", "arrived", "started")
ASSIGNMENT_RADII_KM = (5, 10, 20, 50)
LOCATION_FRESHNESS_MINUTES = 5

def assign_nearest_mechanic(cursor, booking_id, customer_lat, customer_lng, service_type, excluded_emails=None):
    """Assign the nearest fresh, available mechanic without changing the schema."""
    if service_type not in ASSIGNABLE_SERVICES:
        return None

    excluded_emails = excluded_emails or set()
    if isinstance(excluded_emails, list):
        excluded_emails = set(excluded_emails)

    cursor.execute("""
        SELECT m.id, m.name, m.email, latest_location.latitude, latest_location.longitude
        FROM mechanics AS m
        INNER JOIN users AS u ON u.email = m.email AND u.role = 'mechanic'
        INNER JOIN mechanic_locations AS latest_location ON latest_location.id = (
            SELECT ml.id
            FROM mechanic_locations AS ml
            WHERE ml.mechanic_email = m.email
            ORDER BY ml.created_at DESC, ml.id DESC
            LIMIT 1
        )
        WHERE m.status = 'available'
          AND TIMESTAMPDIFF(MINUTE, latest_location.created_at, NOW()) <= %s
          AND NOT EXISTS (
              SELECT 1
              FROM bookings AS active_booking
              WHERE active_booking.assigned_mechanic_email = m.email
                AND active_booking.status IN (%s, %s, %s, %s, %s)
          )
    """, (LOCATION_FRESHNESS_MINUTES, *ACTIVE_BOOKING_STATUSES))

    ranked_candidates = []
    for mechanic in cursor.fetchall():
        if mechanic["email"] in excluded_emails:
            continue
        if mechanic["latitude"] is None or mechanic["longitude"] is None:
            continue
        try:
            m_lat = float(mechanic["latitude"])
            m_lng = float(mechanic["longitude"])
        except (ValueError, TypeError):
            continue

        if not -90 <= m_lat <= 90 or not -180 <= m_lng <= 180:
            continue

        distance_km = calculate_distance(
            customer_lat, customer_lng, m_lat, m_lng
        )
        ranked_candidates.append((distance_km, mechanic))

    ranked_candidates.sort(key=lambda candidate: candidate[0])
    for radius_km in ASSIGNMENT_RADII_KM:
        for distance_km, mechanic in ranked_candidates:
            if distance_km > radius_km:
                continue

            cursor.execute("""
                UPDATE mechanics AS m
                SET m.status = 'busy'
                WHERE m.id = %s
                  AND m.status = 'available'
                  AND NOT EXISTS (
                      SELECT 1
                      FROM bookings AS active_booking
                      WHERE active_booking.assigned_mechanic_email = m.email
                        AND active_booking.status IN (%s, %s, %s, %s, %s)
                  )
            """, (mechanic["id"], *ACTIVE_BOOKING_STATUSES))
            if cursor.rowcount != 1:
                continue

            cursor.execute("""
                UPDATE bookings
                SET assigned_mechanic_email = %s, status = 'assigned', assigned_at = CURRENT_TIMESTAMP
                WHERE id = %s AND status = 'pending' AND assigned_mechanic_email IS NULL
            """, (mechanic["email"], booking_id))
            if cursor.rowcount == 1:
                return {
                    "id": mechanic["id"],
                    "name": mechanic["name"],
                    "email": mechanic["email"],
                    "distance_km": round(distance_km, 2)
                }

            cursor.execute("UPDATE mechanics SET status = 'available' WHERE id = %s", (mechanic["id"],))

    return None

@bookings_bp.route("/api/bookings", methods=["POST"])
def create_booking():
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "message": "No data provided"}), 400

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
    subscription_type = data.get("subscription_type", "one_time")

    if not customer_name or not customer_email or not service_type or not vehicle_type or not location:
        return jsonify({"success": False, "message": "Missing required booking details"}), 400
    if service_type not in VALID_SERVICES:
        return jsonify({"success": False, "message": "Unsupported service type"}), 400
    if subscription_type not in VALID_SUBSCRIPTIONS:
        return jsonify({"success": False, "message": "Unsupported subscription type"}), 400
    try:
        latitude = float(latitude)
        longitude = float(longitude)
    except (TypeError, ValueError):
        return jsonify({"success": False, "message": "Valid booking coordinates are required"}), 400
    if not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
        return jsonify({"success": False, "message": "Booking coordinates are out of range"}), 400

    # Setup payment and price rules (amount in paise)
    payment_status = "not_required"
    amount = None
    is_subscription = False
    remaining_washes = 0
    subscription_start = None
    subscription_end = None

    # Normalise litres before the INSERT. The DECIMAL column must never receive
    # an empty string, and litres only applies to refuelling.
    if service_type == "refuel":
        payment_status = "pending"
        if litres is None or (isinstance(litres, str) and not litres.strip()):
            return jsonify({"success": False, "message": "Please enter a valid amount of litres"}), 400
        try:
            litres = float(litres)
        except (ValueError, TypeError):
            return jsonify({"success": False, "message": "Invalid fuel litres — must be a number"}), 400
        if not isfinite(litres) or litres <= 0:
            return jsonify({"success": False, "message": "Please enter a valid amount of litres (> 0)"}), 400
        rate = 105 if fuel_type == "petrol" else 95
        amount = int(litres * rate * 100)  # Amount in paise
    else:
        # Every non-refuel service: litres must be NULL in the database
        litres = None

    if service_type == "car_wash":
        # Check if the user has an active subscription that has remaining washes
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT * FROM subscriptions 
                WHERE customer_email = %s AND status = 'active' AND (remaining_washes > 0 OR plan_name = 'Gold') AND ends_at >= CURDATE()
                LIMIT 1
            """, (customer_email,))
            active_sub = cursor.fetchone()

            if active_sub:
                payment_status = "paid"
                amount = 0  # Covered under subscription!
                if active_sub["plan_name"].lower() != "gold":
                    # Deduct one wash
                    cursor.execute("""
                        UPDATE subscriptions 
                        SET remaining_washes = remaining_washes - 1 
                        WHERE id = %s
                    """, (active_sub["id"],))
                conn.commit()
            else:
                return jsonify({
                    "success": False,
                    "message": "Car Wash service requires an active subscription. Please purchase a subscription plan from the Subscriptions tab."
                }), 403
        finally:
            cursor.close()
            conn.close()

    elif service_type == "battery":
        payment_status = "pending"
        amount = 39900  # Rs. 399
    elif service_type == "tire_repair":
        payment_status = "pending"
        amount = 14900  # Rs. 149
    elif service_type == "towing":
        payment_status = "pending"
        amount = 99900  # Rs. 999

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = """
            INSERT INTO bookings
            (
                customer_email, customer_name, service_type, vehicle_type, location,
                latitude, longitude, issue_text, status, payment_status, amount,
                assigned_mechanic_email, fuel_type, litres, subscription_type,
                subscription_start, subscription_end, remaining_washes, is_subscription
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(query, (
            customer_email, customer_name, service_type, vehicle_type, location,
            latitude, longitude, issue_text, "pending", payment_status, amount,
            None, fuel_type, litres, subscription_type,
            subscription_start, subscription_end, remaining_washes, is_subscription
        ))
        booking_id = cursor.lastrowid
        
        assigned_mechanic = assign_nearest_mechanic(
            cursor, booking_id, latitude, longitude, service_type
        )
        booking_status = "assigned" if assigned_mechanic else "pending"

        # Log Timeline
        cursor.execute("""
            INSERT INTO booking_timeline (booking_id, status, remarks)
            VALUES (%s, %s, %s)
        """, (
            booking_id,
            booking_status,
            "Nearby mechanic assigned automatically" if assigned_mechanic else "Booking created and awaiting mechanic assignment"
        ))
            
        conn.commit()

        # Trigger notifications
        add_notification(customer_email, "Booking Created", f"Your booking for {service_type.replace('_', ' ')} has been created successfully (ID: {booking_id}).", "booking")
        if assigned_mechanic:
            add_notification(assigned_mechanic["email"], "New Service Request Assigned", f"You have been assigned to job ID {booking_id} for {customer_name}.", "booking")
            add_notification(customer_email, "Mechanic Assigned", f"{assigned_mechanic['name']} has been assigned to your request.", "booking")

        return jsonify({
            "success": True,
            "message": "Booking created successfully" if assigned_mechanic else "No nearby mechanic is currently available. Your request is pending.",
            "booking_id": booking_id,
            "status": booking_status,
            "assigned_mechanic": assigned_mechanic["email"] if assigned_mechanic else None,
            "assigned_mechanic_email": assigned_mechanic["email"] if assigned_mechanic else None,
            "mechanic": assigned_mechanic,
            "payment_status": payment_status,
            "amount": amount
        })

    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": f"Booking failed: {str(e)}"}), 500
    finally:
        cursor.close()
        conn.close()

@bookings_bp.route("/api/bookings/<email>", methods=["GET"])
def get_bookings(email):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = "SELECT * FROM bookings WHERE customer_email = %s ORDER BY id DESC"
        cursor.execute(query, (email,))
        bookings = cursor.fetchall()
        return jsonify({"success": True, "bookings": bookings})
    except Exception as e:
        return jsonify({"success": False, "message": f"Could not fetch bookings: {str(e)}"}), 500
    finally:
        cursor.close()
        conn.close()

@bookings_bp.route("/api/bookings/cancel/<int:booking_id>", methods=["POST"])
def cancel_booking(booking_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM bookings WHERE id = %s", (booking_id,))
        booking = cursor.fetchone()
        
        if not booking:
            return jsonify({"success": False, "message": "Booking not found"}), 404
            
        if booking["status"] in ["completed", "cancelled"]:
            return jsonify({"success": False, "message": f"Booking already {booking['status']}"}), 400

        # Update status
        cursor.execute("UPDATE bookings SET status = 'cancelled' WHERE id = %s", (booking_id,))
        
        # Log Timeline
        cursor.execute("""
            INSERT INTO booking_timeline (booking_id, status, remarks)
            VALUES (%s, 'cancelled', 'Booking cancelled by customer')
        """, (booking_id,))

        # Free up mechanic if one was assigned
        mech_email = booking["assigned_mechanic_email"]
        if mech_email:
            cursor.execute("UPDATE mechanics SET status = 'available' WHERE email = %s", (mech_email,))
            add_notification(mech_email, "Job Cancelled", f"Job ID {booking_id} has been cancelled by the customer.", "booking")

        conn.commit()
        add_notification(booking["customer_email"], "Booking Cancelled", f"Your booking ID {booking_id} has been cancelled.", "booking")

        return jsonify({"success": True, "message": "Booking cancelled successfully"})
    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": f"Cancellation failed: {str(e)}"}), 500
    finally:
        cursor.close()
        conn.close()

@bookings_bp.route("/api/bookings/reschedule/<int:booking_id>", methods=["POST"])
def reschedule_booking(booking_id):
    data = request.get_json()
    new_issue = data.get("issue_text")
    new_location = data.get("location")
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM bookings WHERE id = %s", (booking_id,))
        booking = cursor.fetchone()
        
        if not booking:
            return jsonify({"success": False, "message": "Booking not found"}), 404
            
        if booking["status"] in ["completed", "cancelled"]:
            return jsonify({"success": False, "message": "Cannot reschedule a completed or cancelled booking"}), 400

        update_fields = []
        params = []
        if new_issue:
            update_fields.append("issue_text = %s")
            params.append(new_issue)
        if new_location:
            update_fields.append("location = %s")
            params.append(new_location)
            
        if not update_fields:
            return jsonify({"success": False, "message": "No fields to update"}), 400
            
        params.append(booking_id)
        query = f"UPDATE bookings SET {', '.join(update_fields)} WHERE id = %s"
        cursor.execute(query, tuple(params))
        
        # Log Timeline
        cursor.execute("""
            INSERT INTO booking_timeline (booking_id, status, remarks)
            VALUES (%s, %s, 'Booking rescheduled/updated')
        """, (booking_id, booking["status"]))

        conn.commit()
        return jsonify({"success": True, "message": "Booking rescheduled successfully"})
    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": f"Reschedule failed: {str(e)}"}), 500
    finally:
        cursor.close()
        conn.close()

@bookings_bp.route("/api/bookings/track/<int:booking_id>", methods=["GET"])
def track_booking(booking_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM bookings WHERE id = %s", (booking_id,))
        booking = cursor.fetchone()
        
        if not booking:
            return jsonify({"success": False, "message": "Booking not found"}), 404
            
        # Get Timeline
        cursor.execute("SELECT * FROM booking_timeline WHERE booking_id = %s ORDER BY id ASC", (booking_id,))
        timeline = cursor.fetchall()

        tracking_info = {
            "booking_id": booking["id"],
            "status": booking["status"],
            "customer_location": {
                "address": booking["location"],
                "lat": float(booking["latitude"]) if booking["latitude"] else None,
                "lng": float(booking["longitude"]) if booking["longitude"] else None
            },
            "timeline": timeline,
            "mechanic": None,
            "distance_km": None,
            "eta_mins": None
        }

        if booking["assigned_mechanic_email"]:
            cursor.execute("SELECT * FROM mechanics WHERE email = %s", (booking["assigned_mechanic_email"],))
            mechanic = cursor.fetchone()
            
            if mechanic:
                # Get current dynamic tracking position from mechanic_locations table if exists, else fallback to mechanic table coords
                cursor.execute("""
                    SELECT latitude, longitude FROM mechanic_locations 
                    WHERE mechanic_email = %s AND booking_id = %s 
                    ORDER BY id DESC LIMIT 1
                """, (mechanic["email"], booking_id))
                live_loc = cursor.fetchone()
                
                mech_lat = float(live_loc["latitude"]) if live_loc else (float(mechanic["latitude"]) if mechanic["latitude"] else None)
                mech_lng = float(live_loc["longitude"]) if live_loc else (float(mechanic["longitude"]) if mechanic["longitude"] else None)
                
                tracking_info["mechanic"] = {
                    "name": mechanic["name"],
                    "email": mechanic["email"],
                    "phone": mechanic.get("phone", "9876543210"),
                    "lat": mech_lat,
                    "lng": mech_lng
                }

                # Compute Distance and ETA dynamically
                if booking["latitude"] and booking["longitude"] and mech_lat and mech_lng:
                    dist = calculate_distance(
                        float(booking["latitude"]), float(booking["longitude"]),
                        mech_lat, mech_lng
                    )
                    tracking_info["distance_km"] = round(dist, 2)
                    # Average driving speed 30km/h: 1km takes 2 minutes
                    tracking_info["eta_mins"] = int(dist * 2) if dist > 0.1 else 0

        return jsonify({"success": True, "tracking": tracking_info})
    except Exception as e:
        return jsonify({"success": False, "message": f"Could not fetch tracking details: {str(e)}"}), 500
    finally:
        cursor.close()
        conn.close()
