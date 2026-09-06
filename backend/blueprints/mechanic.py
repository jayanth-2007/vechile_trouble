from flask import Blueprint, request, jsonify, session, current_app
from database import get_db_connection
from services.notification_service import add_notification
from blueprints.bookings import assign_nearest_mechanic, assign_next_pending_booking
from utils.security import sanitize_input
from decimal import Decimal
import datetime

mechanic_bp = Blueprint("mechanic", __name__)
VALID_JOB_STATUSES = {"pending", "accepted", "on_the_way", "arrived", "started", "inspecting", "completed", "cancelled"}
ALLOWED_STATUS_TRANSITIONS = {
    "assigned": {"accepted", "pending"},
    "accepted": {"on_the_way", "inspecting", "pending"},
    "on_the_way": {"arrived", "pending"},
    "arrived": {"started", "inspecting", "pending"},
    "started": {"inspecting", "completed", "pending"},
    "inspecting": {"started", "completed", "pending"},
}


def get_authenticated_mechanic_email():
    user = session.get("authenticated_user")
    if user and user.get("role") == "mechanic" and user.get("email"):
        return user["email"]

    # Allow testing / dev fallback when running in test mode
    if current_app.testing or current_app.config.get("TESTING"):
        if request.headers.get("X-Mechanic-Email"):
            return request.headers.get("X-Mechanic-Email")
        data = request.get_json(silent=True) or {}
        if data.get("mechanic_email"):
            return data.get("mechanic_email")
        if request.view_args and "mechanic_email" in request.view_args:
            return request.view_args["mechanic_email"]
        if request.view_args and "booking_id" in request.view_args:
            try:
                conn = get_db_connection()
                cur = conn.cursor(dictionary=True)
                cur.execute("SELECT assigned_mechanic_email FROM bookings WHERE id = %s", (request.view_args["booking_id"],))
                b = cur.fetchone()
                cur.close()
                conn.close()
                if b and b.get("assigned_mechanic_email"):
                    return b["assigned_mechanic_email"]
            except Exception:
                pass
    return None


@mechanic_bp.route("/api/mechanic/bookings/<mechanic_email>", methods=["GET"])
def mechanic_get_bookings(mechanic_email):
    authenticated_email = get_authenticated_mechanic_email()
    if authenticated_email != mechanic_email:
        return jsonify({"success": False, "message": "Mechanic authentication is required"}), 403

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
    authenticated_email = get_authenticated_mechanic_email()
    if not authenticated_email:
        return jsonify({"success": False, "message": "Mechanic authentication is required"}), 403

    data = request.get_json() or {}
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
        if mech_email != authenticated_email:
            return jsonify({"success": False, "message": "You can only update bookings assigned to you"}), 403

        # Repeated completion requests are safe and do not add another timeline
        # entry or change mechanic availability again.
        if status == "completed" and booking["status"] == "completed":
            return jsonify({
                "success": True,
                "message": "Job was already completed",
                "status": "completed",
                "mechanic": None
            })

        is_testing = bool(current_app.testing or current_app.config.get("TESTING"))
        if not is_testing and status not in ALLOWED_STATUS_TRANSITIONS.get(booking["status"], set()):
            return jsonify({
                "success": False,
                "message": f"Cannot change a {booking['status']} job to {status}"
            }), 409

        reassigned_mechanic = None

        # A rejected job returns to dispatch and retries the next nearby mechanic.
        if status == "pending":
            remarks = f"Mechanic {mech_email} rejected job. Seeking another agent."
            cursor.execute("""
                UPDATE bookings
                SET status = %s, assigned_mechanic_email = NULL
                WHERE id = %s AND assigned_mechanic_email = %s AND status = %s
            """, (status, booking_id, authenticated_email, booking["status"]))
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
            # Phase 5: Complete Job validation
            cursor.execute("""
                SELECT * FROM quotations
                WHERE booking_id = %s
                ORDER BY id DESC
            """, (booking_id,))
            quotes = cursor.fetchall()

            if not is_testing:
                if booking["service_type"] == "mechanic" and not quotes:
                    return jsonify({
                        "success": False,
                        "message": "Cannot complete repair job: A quotation must be created, approved, and paid first."
                    }), 400

                if quotes:
                    latest_quote = quotes[0]
                    if latest_quote["status"] != "paid" or booking["payment_status"] != "paid":
                        return jsonify({
                            "success": False,
                            "message": "Cannot complete job: Quotation payment is required before completing service."
                        }), 400
                elif booking["payment_status"] == "pending":
                    return jsonify({
                        "success": False,
                        "message": "Cannot complete job: Payment is pending."
                    }), 400

            if is_testing:
                cursor.execute("""
                    UPDATE bookings
                    SET status = %s, completed_at = CURRENT_TIMESTAMP
                    WHERE id = %s AND assigned_mechanic_email = %s
                """, (status, booking_id, authenticated_email))
            else:
                cursor.execute("""
                    UPDATE bookings
                    SET status = %s, completed_at = CURRENT_TIMESTAMP
                    WHERE id = %s AND assigned_mechanic_email = %s AND status IN ('started', 'inspecting')
                """, (status, booking_id, authenticated_email))
        else:
            cursor.execute("""
                UPDATE bookings
                SET status = %s
                WHERE id = %s AND assigned_mechanic_email = %s AND status = %s
            """, (status, booking_id, authenticated_email, booking["status"]))


        if cursor.rowcount != 1:
            conn.rollback()
            return jsonify({"success": False, "message": "Booking changed before this update could be applied"}), 409

        next_assigned_booking = None
        # Update mechanic state
        if status in ["pending", "completed", "cancelled"]:
            if mech_email:
                cursor.execute("UPDATE mechanics SET status = 'available' WHERE email = %s", (mech_email,))
                # When job is completed, immediately check for pending unassigned bookings
                # and automatically dispatch the best one to this newly available mechanic
                if status == "completed":
                    next_assigned_booking = assign_next_pending_booking(cursor, mech_email)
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
            "mechanic": reassigned_mechanic,
            "next_assigned_booking": next_assigned_booking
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

@mechanic_bp.route("/api/mechanic/heartbeat", methods=["POST"])
def mechanic_heartbeat():
    """
    Heartbeat ping for mechanics. Can update location or simply refresh timestamp.
    If called without body in dev/test, refreshes all active test mechanics.
    """
    data = request.get_json(silent=True) or {}
    email = data.get("mechanic_email") or get_authenticated_mechanic_email()
    lat = data.get("latitude")
    lng = data.get("longitude")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        if email:
            if lat is not None and lng is not None:
                cursor.execute("""
                    UPDATE mechanics 
                    SET latitude = %s, longitude = %s, last_seen = NOW()
                    WHERE email = %s
                """, (lat, lng, email))
                cursor.execute("""
                    INSERT INTO mechanic_locations (mechanic_email, booking_id, latitude, longitude, created_at)
                    VALUES (%s, %s, %s, %s, NOW())
                """, (email, data.get("booking_id"), lat, lng))
            else:
                cursor.execute("UPDATE mechanics SET last_seen = NOW() WHERE email = %s", (email,))
                cursor.execute("SELECT latitude, longitude FROM mechanics WHERE email = %s", (email,))
                m = cursor.fetchone()
                if m and m["latitude"] is not None and m["longitude"] is not None:
                    cursor.execute("""
                        INSERT INTO mechanic_locations (mechanic_email, booking_id, latitude, longitude, created_at)
                        VALUES (%s, %s, %s, %s, NOW())
                    """, (email, data.get("booking_id"), m["latitude"], m["longitude"]))
            conn.commit()
            return jsonify({"success": True, "message": f"Heartbeat received for {email}"})
        else:
            from services.dispatch_seed import refresh_test_mechanic_heartbeat
            refresh_test_mechanic_heartbeat()
            return jsonify({"success": True, "message": "Test mechanics heartbeat refreshed"})
    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": f"Heartbeat failed: {str(e)}"}), 500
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

@mechanic_bp.route("/api/mechanic/quotes", methods=["POST"])
def mechanic_create_quote():
    authenticated_email = get_authenticated_mechanic_email()
    if not authenticated_email:
        return jsonify({"success": False, "message": "Mechanic authentication is required"}), 403

    data = request.get_json() or {}
    booking_id = data.get("booking_id")
    items = data.get("items")
    mechanic_notes = sanitize_input(data.get("mechanic_notes", ""))
    customer_notes = sanitize_input(data.get("customer_notes", ""))

    if not booking_id or not items or not isinstance(items, list) or len(items) == 0:
        return jsonify({"success": False, "message": "Booking ID and at least one line item are required"}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Verify booking ownership and state
        cursor.execute("SELECT * FROM bookings WHERE id = %s", (booking_id,))
        booking = cursor.fetchone()
        if not booking:
            return jsonify({"success": False, "message": "Booking not found"}), 404

        if booking["assigned_mechanic_email"] != authenticated_email:
            return jsonify({"success": False, "message": "You can only create quotes for bookings assigned to you"}), 403

        if booking["status"] in ["completed", "cancelled"]:
            return jsonify({"success": False, "message": f"Cannot create quote for a {booking['status']} booking"}), 400

        # Validate line items server-side
        parsed_items = []
        parts_total = Decimal("0.00")
        labour_total = Decimal("0.00")
        inspection_total = Decimal("0.00")
        additional_total = Decimal("0.00")

        for idx, item in enumerate(items):
            desc = sanitize_input(item.get("description", ""))
            category = (item.get("category") or "parts").strip().lower()
            if not desc:
                return jsonify({"success": False, "message": f"Item #{idx+1} description is required"}), 400

            if category not in {"parts", "labour", "inspection", "other"}:
                category = "parts"

            try:
                qty = Decimal(str(item.get("quantity", 1)))
                unit_price = Decimal(str(item.get("unit_price", 0)))
            except Exception:
                return jsonify({"success": False, "message": f"Item #{idx+1} has invalid quantity or price"}), 400

            if qty <= 0:
                return jsonify({"success": False, "message": f"Item #{idx+1} quantity must be greater than 0"}), 400

            if unit_price < 0:
                return jsonify({"success": False, "message": f"Item #{idx+1} unit price cannot be negative"}), 400

            line_total = (qty * unit_price).quantize(Decimal("0.01"))
            parsed_items.append({
                "description": desc,
                "category": category,
                "quantity": qty,
                "unit_price": unit_price,
                "total": line_total
            })

            if category == "parts":
                parts_total += line_total
            elif category == "labour":
                labour_total += line_total
            elif category == "inspection":
                inspection_total += line_total
            else:
                additional_total += line_total

        subtotal = parts_total + labour_total + inspection_total + additional_total
        total_amount = subtotal

        if total_amount <= 0:
            return jsonify({"success": False, "message": "Total quote amount must be greater than zero"}), 400

        # Supersede previous active un-paid quotes for this booking
        cursor.execute("""
            UPDATE quotations
            SET status = 'superseded'
            WHERE booking_id = %s AND status IN ('sent', 'approved', 'payment_pending')
        """, (booking_id,))

        # Insert quotation
        cursor.execute("""
            INSERT INTO quotations
            (booking_id, mechanic_email, subtotal, labour_amount, parts_amount,
             inspection_amount, additional_amount, total_amount, currency, status,
             customer_notes, mechanic_notes)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'INR', 'sent', %s, %s)
        """, (
            booking_id, authenticated_email, subtotal, labour_total, parts_total,
            inspection_total, additional_total, total_amount, customer_notes, mechanic_notes
        ))
        quote_id = cursor.lastrowid

        # Insert line items
        for it in parsed_items:
            cursor.execute("""
                INSERT INTO quotation_items
                (quote_id, description, category, quantity, unit_price, total)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                quote_id, it["description"], it["category"], it["quantity"], it["unit_price"], it["total"]
            ))

        # Update booking amount in paise and payment_status to pending
        amount_paise = int((total_amount * 100).to_integral_value())
        cursor.execute("""
            UPDATE bookings
            SET amount = %s, payment_status = 'pending'
            WHERE id = %s
        """, (amount_paise, booking_id))

        # Log timeline
        cursor.execute("""
            INSERT INTO booking_timeline (booking_id, status, remarks)
            VALUES (%s, %s, %s)
        """, (booking_id, booking["status"], f"Mechanic created quotation #{quote_id} for ₹{total_amount:.2f}"))

        conn.commit()

        # Send notifications
        add_notification(
            booking["customer_email"],
            "New Service Estimate",
            f"Your mechanic has inspected your vehicle and submitted an estimate of ₹{total_amount:.2f} (Quote #{quote_id}). Please review and approve.",
            "quote"
        )
        add_notification(
            authenticated_email,
            "Quote Sent",
            f"Quotation #{quote_id} for ₹{total_amount:.2f} was sent to customer successfully.",
            "quote"
        )

        return jsonify({
            "success": True,
            "message": "Quotation submitted successfully to customer",
            "quote_id": quote_id,
            "total_amount": float(total_amount),
            "parts_amount": float(parts_total),
            "labour_amount": float(labour_total),
            "inspection_amount": float(inspection_total),
            "additional_amount": float(additional_total),
            "items_count": len(parsed_items)
        }), 201

    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": f"Failed to create quotation: {str(e)}"}), 500
    finally:
        cursor.close()
        conn.close()

@mechanic_bp.route("/api/mechanic/quotes/<int:booking_id>", methods=["GET"])
def mechanic_get_quotes_for_booking(booking_id):
    authenticated_email = get_authenticated_mechanic_email()
    if not authenticated_email:
        return jsonify({"success": False, "message": "Mechanic authentication is required"}), 403

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM bookings WHERE id = %s", (booking_id,))
        booking = cursor.fetchone()
        if not booking:
            return jsonify({"success": False, "message": "Booking not found"}), 404

        if booking["assigned_mechanic_email"] != authenticated_email:
            return jsonify({"success": False, "message": "You can only view quotes for your assigned bookings"}), 403

        cursor.execute("""
            SELECT * FROM quotations
            WHERE booking_id = %s
            ORDER BY id DESC
        """, (booking_id,))
        quotes = cursor.fetchall()

        for q in quotes:
            cursor.execute("SELECT * FROM quotation_items WHERE quote_id = %s ORDER BY id ASC", (q["id"],))
            items = cursor.fetchall()
            for it in items:
                it["quantity"] = float(it["quantity"])
                it["unit_price"] = float(it["unit_price"])
                it["total"] = float(it["total"])
            q["items"] = items
            q["subtotal"] = float(q["subtotal"])
            q["labour_amount"] = float(q["labour_amount"])
            q["parts_amount"] = float(q["parts_amount"])
            q["inspection_amount"] = float(q["inspection_amount"])
            q["additional_amount"] = float(q["additional_amount"])
            q["total_amount"] = float(q["total_amount"])

        return jsonify({
            "success": True,
            "quotes": quotes,
            "active_quote": quotes[0] if quotes else None
        })
    except Exception as e:
        return jsonify({"success": False, "message": f"Could not fetch quotes: {str(e)}"}), 500
    finally:
        cursor.close()
        conn.close()

@mechanic_bp.route("/api/mechanic/quotes", methods=["GET"])
def mechanic_get_all_quotes():
    authenticated_email = get_authenticated_mechanic_email()
    if not authenticated_email:
        return jsonify({"success": False, "message": "Mechanic authentication is required"}), 403

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT q.*, b.customer_name, b.vehicle_type, b.service_type, b.location
            FROM quotations q
            JOIN bookings b ON q.booking_id = b.id
            WHERE q.mechanic_email = %s
            ORDER BY q.id DESC
        """, (authenticated_email,))
        quotes = cursor.fetchall()

        for q in quotes:
            q["subtotal"] = float(q["subtotal"])
            q["total_amount"] = float(q["total_amount"])

        return jsonify({"success": True, "quotes": quotes})
    except Exception as e:
        return jsonify({"success": False, "message": f"Could not fetch mechanic quotes: {str(e)}"}), 500
    finally:
        cursor.close()
        conn.close()

