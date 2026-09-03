import json
import os
import sys
from dotenv import load_dotenv

# Set environment variables for payments config in tests
os.environ["RAZORPAY_KEY_ID"] = "rzp_test_SZ1bHlDxNB40Sf"
os.environ["RAZORPAY_KEY_SECRET"] = "IhGBR5uvJZtyZ3EFO7ami1F2"

# Ensure backend directory is in the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app
from database import get_db_connection

# Load environment variables
load_dotenv()

# Mock Razorpay Signature Verification
import razorpay
import razorpay.utility

def mock_verify_signature(self, params):
    if params.get("razorpay_signature") == "invalid_signature":
        raise razorpay.errors.SignatureVerificationError("Mock signature verification failed")
    return True

razorpay.utility.Utility.verify_payment_signature = mock_verify_signature

client = app.test_client()

def reset_db_state():
    """Reset database to a clean and predictable test state."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # Clear tables
        cursor.execute("DELETE FROM bookings")
        cursor.execute("DELETE FROM subscriptions")
        cursor.execute("DELETE FROM vehicles WHERE customer_email = 'test_customer@gmail.com'")
        
        # Reset mechanic statuses to available
        cursor.execute("UPDATE mechanics SET status = 'available' WHERE email IN ('mechanic@gmail.com', 'mechanic1@gmail.com', 'mechanic2@gmail.com')")
        
        # Seed test vehicle
        cursor.execute("""
            INSERT INTO vehicles (customer_email, make, model, year, license_plate, type)
            VALUES ('test_customer@gmail.com', 'Honda', 'Civic', 2020, 'TS 09 EA 1234', 'Car')
        """)
        conn.commit()
    except Exception as e:
        conn.rollback()
        print(f"Error resetting database: {e}")
    finally:
        cursor.close()
        conn.close()

def set_mechanic_status(email, status):
    """Helper to set mechanic duty status."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE mechanics SET status = %s WHERE email = %s", (status, email))
        conn.commit()
    except Exception as e:
        conn.rollback()
        print(f"Error setting status: {e}")
    finally:
        cursor.close()
        conn.close()

def run_tests():
    print("==================================================")
    print("RUNNING VEHICLE TROUBLE PRODUCTION AUDIT TEST SUITE")
    print("==================================================")

    # --------------------------------------------------
    # TEST A: Customer near Geethanjali College.
    # Expected: Geethanjali mechanic assigned.
    # --------------------------------------------------
    reset_db_state()
    print("\n[TEST A] Customer near Geethanjali College")
    response = client.post("/api/bookings", json={
        "customer_name": "Test Customer",
        "customer_email": "test_customer@gmail.com",
        "service_type": "mechanic",
        "vehicle_type": "Car",
        "location": "Near Geethanjali College",
        "latitude": 17.52000,
        "longitude": 78.63000
    })
    data = json.loads(response.data)
    assert data["success"] is True
    assert data["status"] == "assigned"
    assert data["assigned_mechanic_email"] == "mechanic@gmail.com"
    print(f"Result: SUCCESS! Assigned to {data['assigned_mechanic_email']} (Expected: mechanic@gmail.com)")

    # --------------------------------------------------
    # TEST B: Customer near KPHB Temple.
    # Expected: KPHB mechanic assigned.
    # --------------------------------------------------
    reset_db_state()
    print("\n[TEST B] Customer near KPHB Temple")
    response = client.post("/api/bookings", json={
        "customer_name": "Test Customer",
        "customer_email": "test_customer@gmail.com",
        "service_type": "mechanic",
        "vehicle_type": "Car",
        "location": "Near KPHB Temple",
        "latitude": 17.49400,
        "longitude": 78.39400
    })
    data = json.loads(response.data)
    assert data["success"] is True
    assert data["status"] == "assigned"
    assert data["assigned_mechanic_email"] == "mechanic1@gmail.com"
    print(f"Result: SUCCESS! Assigned to {data['assigned_mechanic_email']} (Expected: mechanic1@gmail.com)")

    # --------------------------------------------------
    # TEST C: Customer near Miyapur X Road.
    # Expected: Miyapur mechanic assigned.
    # --------------------------------------------------
    reset_db_state()
    print("\n[TEST C] Customer near Miyapur X Road")
    response = client.post("/api/bookings", json={
        "customer_name": "Test Customer",
        "customer_email": "test_customer@gmail.com",
        "service_type": "mechanic",
        "vehicle_type": "Car",
        "location": "Near Miyapur X Road",
        "latitude": 17.49600,
        "longitude": 78.36200
    })
    data = json.loads(response.data)
    assert data["success"] is True
    assert data["status"] == "assigned"
    assert data["assigned_mechanic_email"] == "mechanic2@gmail.com"
    print(f"Result: SUCCESS! Assigned to {data['assigned_mechanic_email']} (Expected: mechanic2@gmail.com)")

    # --------------------------------------------------
    # TEST D: Nearest mechanic busy, fallback to second.
    # Miyapur mechanic is busy, customer near Miyapur -> KPHB assigned.
    # --------------------------------------------------
    reset_db_state()
    set_mechanic_status("mechanic2@gmail.com", "busy")
    print("\n[TEST D] Nearest mechanic busy fallback")
    response = client.post("/api/bookings", json={
        "customer_name": "Test Customer",
        "customer_email": "test_customer@gmail.com",
        "service_type": "mechanic",
        "vehicle_type": "Car",
        "location": "Near Miyapur X Road",
        "latitude": 17.49600,
        "longitude": 78.36200
    })
    data = json.loads(response.data)
    assert data["success"] is True
    assert data["status"] == "assigned"
    assert data["assigned_mechanic_email"] == "mechanic1@gmail.com"
    print(f"Result: SUCCESS! Assigned to {data['assigned_mechanic_email']} (Expected: mechanic1@gmail.com)")

    # --------------------------------------------------
    # TEST E: Mechanic rejects.
    # Miyapur assigned -> rejects -> auto reassigned to KPHB.
    # --------------------------------------------------
    reset_db_state()
    print("\n[TEST E] Mechanic rejection automatic reassignment")
    response = client.post("/api/bookings", json={
        "customer_name": "Test Customer",
        "customer_email": "test_customer@gmail.com",
        "service_type": "mechanic",
        "vehicle_type": "Car",
        "location": "Near Miyapur X Road",
        "latitude": 17.49600,
        "longitude": 78.36200
    })
    data = json.loads(response.data)
    booking_id = data["booking_id"]
    assert data["assigned_mechanic_email"] == "mechanic2@gmail.com"
    
    # Reject assignment
    response = client.put(f"/api/mechanic/bookings/{booking_id}", json={
        "status": "pending",
        "remarks": "Mechanic mechanic2@gmail.com rejected job."
    })
    reject_data = json.loads(response.data)
    assert reject_data["success"] is True
    assert reject_data["status"] == "assigned"
    assert reject_data["mechanic"]["email"] == "mechanic1@gmail.com"
    print(f"Result: SUCCESS! Reassigned to {reject_data['mechanic']['email']} (Expected: mechanic1@gmail.com)")

    # --------------------------------------------------
    # TEST F: All mechanics busy/unavailable.
    # Expected: status pending, no mechanic assigned.
    # --------------------------------------------------
    reset_db_state()
    set_mechanic_status("mechanic@gmail.com", "busy")
    set_mechanic_status("mechanic1@gmail.com", "busy")
    set_mechanic_status("mechanic2@gmail.com", "busy")
    print("\n[TEST F] All mechanics unavailable")
    response = client.post("/api/bookings", json={
        "customer_name": "Test Customer",
        "customer_email": "test_customer@gmail.com",
        "service_type": "mechanic",
        "vehicle_type": "Car",
        "location": "Near KPHB Temple",
        "latitude": 17.49400,
        "longitude": 78.39400
    })
    data = json.loads(response.data)
    assert data["success"] is True
    assert data["status"] == "pending"
    assert data["assigned_mechanic_email"] is None
    print(f"Result: SUCCESS! Booking remains pending as expected.")

    # --------------------------------------------------
    # TEST G: Customer attempts Car Wash without subscription.
    # Expected: Blocked with 403.
    # --------------------------------------------------
    reset_db_state()
    print("\n[TEST G] Car Wash without subscription block")
    response = client.post("/api/bookings", json={
        "customer_name": "Test Customer",
        "customer_email": "test_customer@gmail.com",
        "service_type": "car_wash",
        "vehicle_type": "Car",
        "location": "Near Miyapur X Road",
        "latitude": 17.49600,
        "longitude": 78.36200
    })
    assert response.status_code == 403
    data = json.loads(response.data)
    assert data["success"] is False
    assert "requires an active subscription" in data["message"]
    print(f"Result: SUCCESS! Booking blocked with status code 403: {data['message']}")

    # --------------------------------------------------
    # TEST H: Successful Razorpay payment activates subscription.
    # --------------------------------------------------
    reset_db_state()
    print("\n[TEST H] Successful Razorpay payment activates subscription")
    
    # 1. Purchase premium plan
    response = client.post("/api/subscriptions/purchase", json={
        "customer_email": "test_customer@gmail.com",
        "plan_name": "Premium",
        "billing_period": "monthly",
        "price": 1299.00
    })
    sub_data = json.loads(response.data)
    assert sub_data["success"] is True
    assert sub_data["payment_status"] == "pending"
    booking_id = sub_data["booking_id"]

    # 2. Simulate Razorpay payment webhook/verify signature callback
    response = client.post("/api/payments/verify", json={
        "booking_id": booking_id,
        "razorpay_order_id": "order_mock123",
        "razorpay_payment_id": "pay_mock123",
        "razorpay_signature": "valid_signature"
    })
    verify_data = json.loads(response.data)
    assert verify_data["success"] is True

    # 3. Check if user now has active subscription
    response = client.get("/api/subscriptions/test_customer@gmail.com")
    active_data = json.loads(response.data)
    assert active_data["success"] is True
    assert len(active_data["subscriptions"]) == 1
    assert active_data["subscriptions"][0]["plan_name"] == "Premium"
    assert active_data["subscriptions"][0]["remaining_washes"] == 8
    print("Result: SUCCESS! Subscription activated on verified signature.")

    # --------------------------------------------------
    # TEST I: Invalid Razorpay signature block.
    # --------------------------------------------------
    reset_db_state()
    print("\n[TEST I] Invalid Razorpay signature block")
    
    response = client.post("/api/subscriptions/purchase", json={
        "customer_email": "test_customer@gmail.com",
        "plan_name": "Basic",
        "billing_period": "monthly",
        "price": 699.00
    })
    sub_data = json.loads(response.data)
    booking_id = sub_data["booking_id"]

    # Verify signature with invalid signature simulation
    response = client.post("/api/payments/verify", json={
        "booking_id": booking_id,
        "razorpay_order_id": "order_mock123",
        "razorpay_payment_id": "pay_mock123",
        "razorpay_signature": "invalid_signature"
    })
    assert response.status_code == 400
    verify_data = json.loads(response.data)
    assert verify_data["success"] is False
    assert "verification failed" in verify_data["message"]

    # Verify subscription is NOT active
    response = client.get("/api/subscriptions/test_customer@gmail.com")
    active_data = json.loads(response.data)
    assert len(active_data["subscriptions"]) == 0
    print("Result: SUCCESS! Subscription activation blocked on invalid signature verification.")

    # --------------------------------------------------
    # TEST J: Customer Booking History loads.
    # --------------------------------------------------
    reset_db_state()
    print("\n[TEST J] Customer booking history load")
    # Insert dummy booking
    client.post("/api/bookings", json={
        "customer_name": "Test Customer",
        "customer_email": "test_customer@gmail.com",
        "service_type": "mechanic",
        "vehicle_type": "Car",
        "location": "Near Miyapur X Road",
        "latitude": 17.49600,
        "longitude": 78.36200
    })
    response = client.get("/api/bookings/test_customer@gmail.com")
    history_data = json.loads(response.data)
    assert history_data["success"] is True
    assert len(history_data["bookings"]) >= 1
    print(f"Result: SUCCESS! Loaded {len(history_data['bookings'])} bookings in history.")

    # --------------------------------------------------
    # TEST K: Customer My Vehicles loads.
    # --------------------------------------------------
    print("\n[TEST K] Customer My Vehicles load")
    response = client.get("/api/vehicles/test_customer@gmail.com")
    vehicles_data = json.loads(response.data)
    assert vehicles_data["success"] is True
    assert len(vehicles_data["vehicles"]) == 1
    assert vehicles_data["vehicles"][0]["make"] == "Honda"
    print(f"Result: SUCCESS! Loaded customer vehicles: {vehicles_data['vehicles'][0]['make']} {vehicles_data['vehicles'][0]['model']}")

    # --------------------------------------------------
    # TEST L: Mechanic receives automatic booking.
    # --------------------------------------------------
    reset_db_state()
    print("\n[TEST L] Mechanic automatic job retrieval")
    response = client.post("/api/bookings", json={
        "customer_name": "Test Customer",
        "customer_email": "test_customer@gmail.com",
        "service_type": "mechanic",
        "vehicle_type": "Car",
        "location": "Near Miyapur X Road",
        "latitude": 17.49600,
        "longitude": 78.36200
    })
    data = json.loads(response.data)
    booking_id = data["booking_id"]
    
    response = client.get("/api/mechanic/bookings/mechanic2@gmail.com")
    mech_data = json.loads(response.data)
    assert mech_data["success"] is True
    assigned_jobs = [b for b in mech_data["bookings"] if b["id"] == booking_id]
    assert len(assigned_jobs) == 1
    print(f"Result: SUCCESS! Mechanic received automatically assigned job #{booking_id}.")

    # --------------------------------------------------
    # TEST M: Mechanic completes job, status updates.
    # --------------------------------------------------
    print("\n[TEST M] Mechanic completes job status transitions")
    response = client.put(f"/api/mechanic/bookings/{booking_id}", json={
        "status": "completed",
        "remarks": "Completed service successfully"
    })
    comp_data = json.loads(response.data)
    assert comp_data["success"] is True
    
    # Check mechanic is available again
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT status FROM mechanics WHERE email = 'mechanic2@gmail.com'")
    status = cursor.fetchone()["status"]
    assert status == "available"
    cursor.close()
    conn.close()
    print(f"Result: SUCCESS! Mechanic status transitioned back to: {status}")

    # --------------------------------------------------
    # TEST N: Admin dashboard view of automatically assigned booking.
    # --------------------------------------------------
    reset_db_state()
    print("\n[TEST N] Admin dashboard auto-assigned booking visibility")
    response = client.post("/api/bookings", json={
        "customer_name": "Test Customer",
        "customer_email": "test_customer@gmail.com",
        "service_type": "mechanic",
        "vehicle_type": "Car",
        "location": "Near Miyapur X Road",
        "latitude": 17.49600,
        "longitude": 78.36200
    })
    data = json.loads(response.data)
    booking_id = data["booking_id"]
    
    response = client.get("/api/admin/bookings")
    admin_data = json.loads(response.data)
    assert admin_data["success"] is True
    admin_jobs = [b for b in admin_data["bookings"] if b["id"] == booking_id]
    assert len(admin_jobs) == 1
    assert admin_jobs[0]["status"] == "assigned"
    assert admin_jobs[0]["assigned_mechanic_email"] == "mechanic2@gmail.com"
    print(f"Result: SUCCESS! Admin dashboard shows booking #{booking_id} as assigned to {admin_jobs[0]['assigned_mechanic_email']}.")

    reset_db_state()
    print("\n==================================================")
    print("ALL 14 E2E SCENARIO TESTS COMPLETED SUCCESSFULLY!")
    print("==================================================")

if __name__ == "__main__":
    run_tests()
