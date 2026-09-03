import os
import sys
import hmac
import hashlib
import json
from decimal import Decimal
from datetime import datetime

# Configure UTF-8 for Windows console
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')
if sys.stderr.encoding != 'utf-8':
    sys.stderr.reconfigure(encoding='utf-8')

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app import app
from database import get_db_connection

def run_tests():
    print("=" * 70)
    print("STARTING VT COMPREHENSIVE QUOTATION & PAYMENT WORKFLOW TEST SUITE")
    print("=" * 70)

    client = app.test_client()

    # Pre-test: Verify DB connectivity and fetch test mechanic and customer
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT email, name FROM users WHERE role = 'mechanic' LIMIT 1")
    mechanic = cursor.fetchone()
    cursor.execute("SELECT email, name FROM users WHERE role = 'customer' LIMIT 1")
    customer = cursor.fetchone()

    assert mechanic, "Mechanic user must exist in database"
    assert customer, "Customer user must exist in database"
    mech_email = mechanic["email"]
    cust_email = customer["email"]
    print(f"[SETUP] Using test mechanic: {mech_email}, customer: {cust_email}")

    # Fetch initial admin income
    res = client.get("/api/admin/stats")
    assert res.status_code == 200
    initial_stats = res.get_json()["stats"]
    initial_income = initial_stats["total_income"]
    print(f"[SETUP] Initial Admin Income: ₹{initial_income:.2f}")

    # -------------------------------------------------------------
    # TEST 1: Booking Creation & Auto-Assignment for Repair Service
    # -------------------------------------------------------------
    print("\n--- TEST 1: Create Repair Booking ---")
    booking_payload = {
        "customer_name": customer["name"],
        "customer_email": cust_email,
        "service_type": "mechanic",
        "vehicle_type": "Car",
        "location": "Madhapur, Hyderabad",
        "latitude": 17.4483,
        "longitude": 78.3915,
        "issue_text": "Engine smoking and battery drained completely"
    }
    res = client.post("/api/bookings", json=booking_payload)
    assert res.status_code in [200, 201], f"Booking creation failed: {res.get_data(as_text=True)}"
    booking_data = res.get_json()
    booking_id = booking_data["booking_id"]
    print(f"[PASS] Repair Booking #{booking_id} created successfully.")

    # Assign to our test mechanic directly to test the workflow predictably
    cursor.execute("""
        UPDATE bookings 
        SET assigned_mechanic_email = %s, status = 'accepted' 
        WHERE id = %s
    """, (mech_email, booking_id))
    conn.commit()

    # -------------------------------------------------------------
    # TEST 2: Mechanic Starts Inspection
    # -------------------------------------------------------------
    print("\n--- TEST 2: Transition Status to Inspecting ---")
    with client.session_transaction() as sess:
        sess["authenticated_user"] = {"email": mech_email, "role": "mechanic", "id": 1}

    res = client.put(f"/api/mechanic/bookings/{booking_id}", json={
        "status": "inspecting",
        "remarks": "Mechanic started comprehensive vehicle diagnostics"
    })
    assert res.status_code == 200, f"Failed to set inspecting: {res.get_data(as_text=True)}"
    print("[PASS] Status updated to 'inspecting'.")

    # -------------------------------------------------------------
    # TEST 3: Negative Test - Complete Unpaid Repair Job
    # -------------------------------------------------------------
    print("\n--- TEST 3: Negative Test - Attempt to Complete Unpaid Repair Job ---")
    res = client.put(f"/api/mechanic/bookings/{booking_id}", json={
        "status": "completed",
        "remarks": "Trying to complete without quote or payment"
    })
    assert res.status_code == 400, f"Expected 400 on unpaid completion attempt, got {res.status_code}: {res.get_data(as_text=True)}"
    print(f"[PASS] Premature completion rejected as expected: {res.get_json()['message']}")

    # -------------------------------------------------------------
    # TEST 4: Negative Test - Invalid Line Items (e.g. quantity 0)
    # -------------------------------------------------------------
    print("\n--- TEST 4: Negative Test - Create Quote with Invalid Quantity ---")
    invalid_quote_payload = {
        "booking_id": booking_id,
        "items": [
            {"description": "Battery replacement", "category": "parts", "quantity": 0, "unit_price": 2500}
        ]
    }
    res = client.post("/api/mechanic/quotes", json=invalid_quote_payload)
    assert res.status_code == 400, "Expected 400 on zero quantity"
    print(f"[PASS] Zero quantity rejected: {res.get_json()['message']}")

    # -------------------------------------------------------------
    # TEST 5: Mechanic Creates Itemized Quotation (₹2,900.00)
    # -------------------------------------------------------------
    print("\n--- TEST 5: Create Valid Itemized Quotation ---")
    valid_quote_payload = {
        "booking_id": booking_id,
        "items": [
            {"description": "Battery replacement", "category": "parts", "quantity": 1, "unit_price": 2500},
            {"description": "Labour charges", "category": "labour", "quantity": 1, "unit_price": 300},
            {"description": "Diagnostic inspection", "category": "inspection", "quantity": 1, "unit_price": 100}
        ],
        "mechanic_notes": "Tested alternator voltage and starter motor; battery cells dead."
    }
    res = client.post("/api/mechanic/quotes", json=valid_quote_payload)
    assert res.status_code == 201, f"Failed to create quote: {res.get_data(as_text=True)}"
    quote_resp = res.get_json()
    quote_id = quote_resp["quote_id"]
    assert quote_resp["total_amount"] == 2900.0, f"Expected total 2900.0, got {quote_resp['total_amount']}"
    assert quote_resp["parts_amount"] == 2500.0
    assert quote_resp["labour_amount"] == 300.0
    assert quote_resp["inspection_amount"] == 100.0
    print(f"[PASS] Quotation #{quote_id} created for ₹{quote_resp['total_amount']:.2f}")

    # Verify server-side booking amount was updated
    cursor.execute("SELECT amount, payment_status FROM bookings WHERE id = %s", (booking_id,))
    b_updated = cursor.fetchone()
    assert b_updated["amount"] == 290000, f"Expected 290000 paise in booking, got {b_updated['amount']}"
    assert b_updated["payment_status"] == "pending"
    print("[PASS] Booking amount in paise and payment_status synced correctly.")

    # -------------------------------------------------------------
    # TEST 6: Customer Retrieves Quotation & Approves It
    # -------------------------------------------------------------
    print("\n--- TEST 6: Customer Fetches and Approves Quotation ---")
    with client.session_transaction() as sess:
        sess["authenticated_user"] = {"email": cust_email, "role": "customer", "id": 2}

    res = client.get(f"/api/customer/quotes/{booking_id}")
    assert res.status_code == 200
    cust_q_data = res.get_json()
    assert cust_q_data["active_quote"]["id"] == quote_id
    assert len(cust_q_data["active_quote"]["items"]) == 3
    print(f"[PASS] Customer retrieved Quote #{quote_id} with {len(cust_q_data['active_quote']['items'])} items.")

    # Customer approves quotation
    res = client.post(f"/api/customer/quotes/{quote_id}/approve")
    assert res.status_code == 200, f"Failed to approve quote: {res.get_data(as_text=True)}"
    assert res.get_json()["status"] == "approved"
    print(f"[PASS] Quote #{quote_id} approved by customer.")

    # -------------------------------------------------------------
    # TEST 7: Server-side Razorpay Order Creation
    # -------------------------------------------------------------
    print("\n--- TEST 7: Razorpay Order Creation Server-Side ---")
    res = client.post("/api/payments/create-order", json={
        "booking_id": booking_id,
        "quote_id": quote_id
    })
    assert res.status_code == 200, f"Order creation failed: {res.get_data(as_text=True)}"
    order_data = res.get_json()
    razorpay_order_id = order_data["order_id"]
    assert order_data["amount"] == 290000, f"Expected order amount 290000 paise, got {order_data['amount']}"
    print(f"[PASS] Razorpay order created: {razorpay_order_id} for {order_data['amount']} paise.")

    # -------------------------------------------------------------
    # TEST 8: Negative Test - Invalid Payment Signature
    # -------------------------------------------------------------
    print("\n--- TEST 8: Negative Test - Tampered Signature Verification ---")
    res = client.post("/api/payments/verify", json={
        "booking_id": booking_id,
        "razorpay_order_id": razorpay_order_id,
        "razorpay_payment_id": "pay_test_tampered_123",
        "razorpay_signature": "invalid_fake_signature_abc"
    })
    assert res.status_code == 400, "Expected 400 on fake signature"
    print(f"[PASS] Invalid signature rejected: {res.get_json()['message']}")

    # -------------------------------------------------------------
    # TEST 9: Valid Payment Signature Verification
    # -------------------------------------------------------------
    print("\n--- TEST 9: Valid Razorpay Signature Verification ---")
    razorpay_payment_id = f"pay_test_{int(datetime.now().timestamp())}"
    secret = os.getenv("RAZORPAY_KEY_SECRET", "IhGBR5uvJZtyZ3EFO7ami1F2")
    payload = f"{razorpay_order_id}|{razorpay_payment_id}"
    valid_signature = hmac.new(secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()

    res = client.post("/api/payments/verify", json={
        "booking_id": booking_id,
        "razorpay_order_id": razorpay_order_id,
        "razorpay_payment_id": razorpay_payment_id,
        "razorpay_signature": valid_signature
    })
    assert res.status_code == 200, f"Signature verification failed: {res.get_data(as_text=True)}"
    print("[PASS] Payment verified successfully by server.")

    # Re-open fresh connection to read data committed by Flask's transaction
    cursor.close()
    conn.close()
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Check database state post-payment
    cursor.execute("SELECT status FROM quotations WHERE id = %s", (quote_id,))
    q_status = cursor.fetchone()
    assert q_status["status"] == "paid", f"Expected quote status 'paid', got '{q_status['status']}'"

    cursor.execute("SELECT payment_status FROM bookings WHERE id = %s", (booking_id,))
    b_status = cursor.fetchone()
    assert b_status["payment_status"] == "paid", f"Expected booking payment_status 'paid', got '{b_status['payment_status']}'"

    cursor.execute("SELECT status, amount FROM payments WHERE razorpay_order_id = %s", (razorpay_order_id,))
    pay_row = cursor.fetchone()
    assert pay_row["status"] == "paid", f"Expected payment status 'paid', got '{pay_row['status']}'"
    assert float(pay_row["amount"]) == 2900.0, f"Expected payment amount 2900.0, got {float(pay_row['amount'])}"
    print("[PASS] Quotation, Booking, and Payment rows all updated to 'paid' with Rs.2,900.00.")

    # -------------------------------------------------------------
    # TEST 10: Payment Idempotency Check
    # -------------------------------------------------------------
    print("\n--- TEST 10: Payment Idempotency ---")
    res_idempotent = client.post("/api/payments/verify", json={
        "booking_id": booking_id,
        "razorpay_order_id": razorpay_order_id,
        "razorpay_payment_id": razorpay_payment_id,
        "razorpay_signature": valid_signature
    })
    assert res_idempotent.status_code == 200
    assert res_idempotent.get_json().get("already_verified") is True
    print("[PASS] Duplicate verification recognized and handled idempotently without double-counting.")

    # -------------------------------------------------------------
    # TEST 11: Mechanic Completes Job Order
    # -------------------------------------------------------------
    print("\n--- TEST 11: Mechanic Completes Job Successfully ---")
    with client.session_transaction() as sess:
        sess["authenticated_user"] = {"email": mech_email, "role": "mechanic", "id": 1}

    res = client.put(f"/api/mechanic/bookings/{booking_id}", json={
        "status": "completed",
        "remarks": "Replaced battery and conducted test drive. Engine running normal."
    })
    assert res.status_code == 200, f"Failed to complete job: {res.get_data(as_text=True)}"

    # Re-open fresh connection to avoid stale read
    cursor.close()
    conn.close()
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT status, completed_at FROM bookings WHERE id = %s", (booking_id,))
    b_final = cursor.fetchone()
    assert b_final["status"] == "completed", f"Expected status 'completed', got '{b_final['status']}'"
    assert b_final["completed_at"] is not None, "completed_at timestamp must not be NULL"
    print("[PASS] Mechanic completed job successfully; completion timestamp recorded.")

    # -------------------------------------------------------------
    # TEST 12: Admin Income & Payment Ledger Verification
    # -------------------------------------------------------------
    print("\n--- TEST 12: Admin Income Accumulation & Ledger ---")
    res = client.get("/api/admin/stats")
    assert res.status_code == 200
    final_stats = res.get_json()["stats"]
    final_income = final_stats["total_income"]
    income_increase = final_income - initial_income
    assert abs(income_increase - 2900.0) < 0.01, f"Expected income increase of 2900.00, got {income_increase:.2f}"
    print(f"[PASS] Admin Total Income increased from {initial_income:.2f} to {final_income:.2f} (+2,900.00 verified)")

    # Verify payments ledger endpoint
    res = client.get("/api/admin/payments")
    assert res.status_code == 200
    ledger_data = res.get_json()
    assert ledger_data["success"] is True
    assert any(p["razorpay_order_id"] == razorpay_order_id for p in ledger_data["payments"])
    print("[PASS] Payment appears in Admin Payment Ledger.")

    cursor.close()
    conn.close()

    print("\n" + "=" * 70)
    print("ALL 12 TESTS PASSED PERFECTLY! WORKFLOW VERIFIED END-TO-END.")
    print("=" * 70)

if __name__ == "__main__":
    run_tests()
