"""Reset only the designated development mechanic passwords.

Run from the backend directory: ``py reset_mechanic_passwords.py``.
The command writes only the bcrypt password field of matching mechanic users.
"""
from database import get_db_connection
from utils.security import check_password, hash_password


COMMON_DEVELOPMENT_PASSWORD = "Mechanic@123"
MECHANIC_EMAILS = (
    "manojkumar@vt.mc.in", "srishank@vt.mc.in", "raghav@vt.mc.in",
    "chary@vt.mc.in", "naveen@vt.mc.in", "eswar@vt.mc.in",
    "aditya@vt.mc.in", "vinay@vt.mc.in", "likhith@vt.mc.in",
    "pranay@vt.mc.in", "thanish@vt.mc.in", "saieshwar@vt.mc.in",
    "krishna@vt.mc.in", "maveesh@vt.mc.in", "venugopal@vt.mc.in",
    "goutham@vt.mc.in", "mahesh@vt.mc.in", "murali@vt.mc.in",
    "vijay@vt.mc.in", "ichigo@vt.mc.in", "luffy@vt.mc.in",
    "naruto@vt.mc.in", "nagaharsha@vt.mc.in", "srikar@vt.mc.in",
    "harshith@vt.mc.in",
)


def reset_mechanic_passwords():
    """Atomically reset the listed mechanic passwords and verify bcrypt checks."""
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    found_count = updated_count = failed_count = 0
    try:
        placeholders = ", ".join(["%s"] * len(MECHANIC_EMAILS))
        cursor.execute(
            f"""
            SELECT email
            FROM users
            WHERE role = 'mechanic' AND email IN ({placeholders})
            FOR UPDATE
            """,
            MECHANIC_EMAILS,
        )
        found_emails = {row["email"] for row in cursor.fetchall()}
        found_count = len(found_emails)
        failed_count = len(MECHANIC_EMAILS) - found_count

        # Never partially reset the fleet: an absent/non-mechanic record leaves
        # every password untouched and is reported as a failure.
        if failed_count:
            connection.rollback()
            return found_count, 0, failed_count, False

        password_hash = hash_password(COMMON_DEVELOPMENT_PASSWORD)
        for email in MECHANIC_EMAILS:
            cursor.execute(
                "UPDATE users SET password = %s WHERE email = %s AND role = 'mechanic'",
                (password_hash, email),
            )
            updated_count += cursor.rowcount

        cursor.execute(
            f"""
            SELECT email, password
            FROM users
            WHERE role = 'mechanic' AND email IN ({placeholders})
            """,
            MECHANIC_EMAILS,
        )
        verified_rows = cursor.fetchall()
        bcrypt_verified = (
            len(verified_rows) == len(MECHANIC_EMAILS)
            and all(
                row["password"].startswith("$2")
                and check_password(COMMON_DEVELOPMENT_PASSWORD, row["password"])
                for row in verified_rows
            )
        )
        if not bcrypt_verified:
            failed_count = len(MECHANIC_EMAILS)
            updated_count = 0
            connection.rollback()
            return found_count, updated_count, failed_count, False

        connection.commit()
        return found_count, updated_count, failed_count, True
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


def main():
    found, updated, failed, verified = reset_mechanic_passwords()
    print(f"Mechanic accounts found: {found}")
    print(f"Mechanic accounts successfully updated: {updated}")
    print(f"Mechanic accounts failed: {failed}")
    print(f"bcrypt/password verification works: {'yes' if verified else 'no'}")
    print("Non-mechanic accounts modified: 0")
    if not verified:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
