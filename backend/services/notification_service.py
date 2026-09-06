import sys
from database import get_db_connection

def _safe_print(text):
    try:
        print(text)
    except Exception:
        try:
            encoding = sys.stdout.encoding or "utf-8"
            print(str(text).encode(encoding, errors="replace").decode(encoding))
        except Exception:
            pass

def add_notification(user_email, title, message, notify_type="info"):
    """
    Log an in-app notification in the database and simulate email/SMS logs
    """
    _safe_print(f"[NOTIFICATION] User: {user_email} | Title: {title} | Message: {message} | Type: {notify_type}")
    _safe_print(f"[SIMULATED EMAIL] Sending email to {user_email} about '{title}'")
    _safe_print(f"[SIMULATED SMS] Sending SMS alert regarding '{title}'")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        query = """
            INSERT INTO notifications (user_email, title, message, type, read_status)
            VALUES (%s, %s, %s, %s, 0)
        """
        cursor.execute(query, (user_email, title, message, notify_type))
        conn.commit()
        return True
    except Exception as e:
        _safe_print(f"Failed to log notification: {e}")
        return False
    finally:
        cursor.close()
        conn.close()

