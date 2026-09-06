"""Seed and verify the development mechanic fleet.

Run from the backend directory with: python seed_mechanics.py
"""
from database import get_db_connection
from services.dispatch_seed import DEV_PASSWORD, FLEET_MECHANICS, seed_test_mechanics
from utils.security import check_password


def main():
    if not seed_test_mechanics():
        raise SystemExit("Mechanic fleet seed failed; database was not changed completely.")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        emails = tuple(mechanic["email"] for mechanic in FLEET_MECHANICS)
        placeholders = ", ".join(["%s"] * len(emails))
        cursor.execute(
            f"""
            SELECT u.name, u.email, u.password, u.role, m.status, m.latitude, m.longitude,
                   MAX(ml.created_at) AS location_updated_at
            FROM users AS u
            INNER JOIN mechanics AS m ON m.email = u.email
            LEFT JOIN mechanic_locations AS ml ON ml.mechanic_email = m.email
            WHERE u.email IN ({placeholders})
            GROUP BY u.id, u.name, u.email, u.password, u.role,
                     m.status, m.latitude, m.longitude
            ORDER BY u.email
            """,
            emails,
        )
        rows = cursor.fetchall()
        if len(rows) != len(FLEET_MECHANICS):
            raise RuntimeError(f"Expected {len(FLEET_MECHANICS)} fleet mechanics, found {len(rows)}")

        for row in rows:
            if row["role"] != "mechanic" or row["status"] != "available":
                raise RuntimeError(f"Invalid role/status for {row['email']}")
            if not row["password"].startswith("$2") or not check_password(DEV_PASSWORD, row["password"]):
                raise RuntimeError(f"Password verification failed for {row['email']}")
            if row["latitude"] is None or row["longitude"] is None or row["location_updated_at"] is None:
                raise RuntimeError(f"Missing location for {row['email']}")

        print("DEVELOPMENT LOGIN TABLE")
        print("Name | Email | Temporary Password")
        print("--- | --- | ---")
        for mechanic in FLEET_MECHANICS:
            print(f"{mechanic['name']} | {mechanic['email']} | {DEV_PASSWORD}")

        print(f"\nTotal mechanics created/updated: {len(rows)}")
        print("Service areas and coordinates:")
        for mechanic in FLEET_MECHANICS:
            print(f"- {mechanic['name']}: {mechanic['zone']} ({mechanic['latitude']:.5f}, {mechanic['longitude']:.5f})")
        print(f"All {len(rows)} accounts authenticate with the development password; only bcrypt hashes are stored.")
    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    main()
