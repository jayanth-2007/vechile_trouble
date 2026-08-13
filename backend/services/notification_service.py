from database import get_db_connection

def add_notification(user_email, title, message, notify_type="info"):
    """
    Log an in-app notification in the database and simulate email/SMS logs
    """
    print(f"[NOTIFICATION] User: {user_email} | Title: {title} | Message: {message} | Type: {notify_type}")
    
    # Simulating external channels
    print(f"[SIMULATED EMAIL] Sending email to {user_email} about '{title}'")
    print(f"[SIMULATED SMS] Sending SMS alert regarding '{title}'")
    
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
        print(f"Failed to log notification: {e}")
        return False
    finally:
        cursor.close()
        conn.close()
