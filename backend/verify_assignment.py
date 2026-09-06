from app import app
from database import get_db_connection
from services.dispatch_seed import seed_test_mechanics
import json

client = app.test_client()

def run_verification():
    print("==================================================")
    print("RUNNING AUTOMATIC ASSIGNMENT VERIFICATION")
    print("==================================================")

    # Step 1: Clean and reset state
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("DELETE FROM bookings")
    cursor.execute("DELETE FROM booking_timeline")
    seed_test_mechanics(conn_or_cursor=cursor, refresh_locations=True, reset_status=True)
    conn.commit()
    cursor.close()
    conn.close()

    # Step 2: Test automatic assignment to nearest mechanic (Geethanjali)
    res1 = client.post("/api/bookings", json={
        "customer_name": "Geethanjali Customer",
        "customer_email": "cust1@example.com",
        "service_type": "mechanic",
        "vehicle_type": "Car",
        "location": "Geethanjali Campus",
        "latitude": 17.52000,
        "longitude": 78.63000
    })
    d1 = json.loads(res1.data)
    assert d1["success"] is True, f"d1 failed: {d1}"
    assert d1["status"] == "assigned", f"d1 status not assigned: {d1}"
    assert d1["assigned_mechanic_email"] == "mechanic@gmail.com", f"d1 wrong mech: {d1}"
    b1_id = d1["booking_id"]

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Verify DB booking
    cursor.execute("SELECT id, status, assigned_mechanic_email, assigned_at FROM bookings WHERE id = %s", (b1_id,))
    b1 = cursor.fetchone()
    assert b1["status"] == "assigned"
    assert b1["assigned_mechanic_email"] == "mechanic@gmail.com"
    assert b1["assigned_at"] is not None

    # Verify DB mechanic status
    cursor.execute("SELECT email, status FROM mechanics WHERE email = %s", ("mechanic@gmail.com",))
    m1 = cursor.fetchone()
    assert m1["status"] == "busy"

    # Verify DB timeline
    cursor.execute("SELECT status, remarks FROM booking_timeline WHERE booking_id = %s", (b1_id,))
    t1 = cursor.fetchall()
    assert any(t["status"] == "assigned" and "automatically" in t["remarks"] for t in t1)

    print("CHECK 1: Geethanjali booking auto-assigned to mechanic@gmail.com -> PASSED!")
    print("         Booking status: assigned, assigned_at: populated, mechanic status: busy.")

    # Step 3: Test fallback when nearest is busy (Geethanjali is busy, so next nearest should be assigned)
    res2 = client.post("/api/bookings", json={
        "customer_name": "Geethanjali Second Customer",
        "customer_email": "cust2@example.com",
        "service_type": "mechanic",
        "vehicle_type": "Car",
        "location": "Geethanjali Campus",
        "latitude": 17.52000,
        "longitude": 78.63000
    })
    d2 = json.loads(res2.data)
    assert d2["success"] is True
    assert d2["status"] == "assigned"
    # mechanic1 (KPHB) is closer to Geethanjali than mechanic2 (Miyapur)
    assert d2["assigned_mechanic_email"] == "mechanic1@gmail.com"

    conn.commit()
    cursor.execute("SELECT email, status FROM mechanics WHERE email = %s", ("mechanic1@gmail.com",))
    m2 = cursor.fetchone()
    assert m2["status"] == "busy"


    print("CHECK 2: Busy fallback to second nearest mechanic (mechanic1@gmail.com) -> PASSED!")

    # Step 4: Edge case - NULL coordinates
    res_null = client.post("/api/bookings", json={
        "customer_name": "Bad Coord Customer",
        "customer_email": "cust3@example.com",
        "service_type": "mechanic",
        "vehicle_type": "Car",
        "location": "No coords",
        "latitude": None,
        "longitude": None
    })
    assert res_null.status_code == 400
    print("CHECK 3: NULL coordinates rejected with 400 -> PASSED!")

    # Step 5: Edge case - Out of range coordinates
    res_oor = client.post("/api/bookings", json={
        "customer_name": "OOR Customer",
        "customer_email": "cust4@example.com",
        "service_type": "mechanic",
        "vehicle_type": "Car",
        "location": "OOR",
        "latitude": 999.0,
        "longitude": 999.0
    })
    assert res_oor.status_code == 400
    print("CHECK 4: Out of range coordinates rejected with 400 -> PASSED!")

    # Step 6: Edge case - All mechanics busy
    cursor.execute("UPDATE mechanics SET status = 'busy'")
    conn.commit()

    res_busy = client.post("/api/bookings", json={
        "customer_name": "All Busy Customer",
        "customer_email": "cust5@example.com",
        "service_type": "mechanic",
        "vehicle_type": "Car",
        "location": "Near Miyapur X Road",
        "latitude": 17.49600,
        "longitude": 78.36200
    })
    d_busy = json.loads(res_busy.data)
    assert d_busy["success"] is True
    assert d_busy["status"] == "pending"
    assert d_busy["assigned_mechanic_email"] is None
    print("CHECK 5: All busy mechanics -> booking stays pending -> PASSED!")

    # Clean up
    seed_test_mechanics(conn_or_cursor=cursor, refresh_locations=True, reset_status=True)
    conn.commit()
    cursor.close()
    conn.close()

    print("==================================================")
    print("ALL VERIFICATION CHECKS COMPLETED SUCCESSFULLY!")
    print("==================================================")

if __name__ == "__main__":
    run_verification()
