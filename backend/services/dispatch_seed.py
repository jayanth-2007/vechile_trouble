import logging
import threading
import time
from database import get_db_connection
from utils.security import hash_password

logger = logging.getLogger("dispatch_seed")
if not logger.handlers:
    logging.basicConfig(level=logging.INFO, format="[%(asctime)s] %(levelname)s in %(name)s: %(message)s")

# Development-only password for all seeded mechanic accounts.
# NEVER store the plaintext in MySQL – only the bcrypt hash is persisted.
DEV_PASSWORD = "Mechanic@123"

# 25 realistic mechanics distributed across 5 Greater Hyderabad service zones inside/around ORR
FLEET_MECHANICS = [
    # Zone 1: North Hyderabad
    {
        "name": "Manojkumar",
        "email": "manojkumar@vehicletrouble.com",
        "phone": "9876500001",
        "latitude": 17.53520,
        "longitude": 78.48620,
        "zone": "North Hyderabad",
        "landmark": "Kompally Junction"
    },
    {
        "name": "Srishank",
        "email": "srishank@vehicletrouble.com",
        "phone": "9876500002",
        "latitude": 17.50930,
        "longitude": 78.46840,
        "zone": "North Hyderabad",
        "landmark": "Suchitra Circle"
    },
    {
        "name": "Raghav",
        "email": "raghav@vehicletrouble.com",
        "phone": "9876500003",
        "latitude": 17.50240,
        "longitude": 78.50810,
        "zone": "North Hyderabad",
        "landmark": "Alwal IG Statue"
    },
    {
        "name": "Chary",
        "email": "chary@vehicletrouble.com",
        "phone": "9876500004",
        "latitude": 17.47250,
        "longitude": 78.48230,
        "zone": "North Hyderabad",
        "landmark": "Bowenpally Checkpost"
    },
    {
        "name": "Naveen",
        "email": "naveen@vehicletrouble.com",
        "phone": "9876500005",
        "latitude": 17.57560,
        "longitude": 78.48050,
        "zone": "North Hyderabad",
        "landmark": "Gundlapochampally ORR"
    },

    # Zone 2: East Hyderabad
    {
        "name": "Eswar",
        "email": "eswar@vehicletrouble.com",
        "phone": "9876500006",
        "latitude": 17.40120,
        "longitude": 78.56040,
        "zone": "East Hyderabad",
        "landmark": "Uppal Ring Road"
    },
    {
        "name": "Aditya",
        "email": "aditya@vehicletrouble.com",
        "phone": "9876500007",
        "latitude": 17.52103,
        "longitude": 78.63103,
        "zone": "East Hyderabad",
        "landmark": "Ghatkesar / Geethanjali"
    },
    {
        "name": "Vinay",
        "email": "vinay@vehicletrouble.com",
        "phone": "9876500008",
        "latitude": 17.37820,
        "longitude": 78.56410,
        "zone": "East Hyderabad",
        "landmark": "Nagole Metro Station"
    },
    {
        "name": "Likhith",
        "email": "likhith@vehicletrouble.com",
        "phone": "9876500009",
        "latitude": 17.34630,
        "longitude": 78.55240,
        "zone": "East Hyderabad",
        "landmark": "LB Nagar Junction"
    },
    {
        "name": "Pranay",
        "email": "pranay@vehicletrouble.com",
        "phone": "9876500010",
        "latitude": 17.41720,
        "longitude": 78.54150,
        "zone": "East Hyderabad",
        "landmark": "Habsiguda Cross Roads"
    },

    # Zone 3: South Hyderabad
    {
        "name": "Thanish",
        "email": "thanish@vehicletrouble.com",
        "phone": "9876500011",
        "latitude": 17.25240,
        "longitude": 78.43120,
        "zone": "South Hyderabad",
        "landmark": "Shamshabad Airport Exit"
    },
    {
        "name": "Sai Eshwar",
        "email": "saieshwar@vehicletrouble.com",
        "phone": "9876500012",
        "latitude": 17.31830,
        "longitude": 78.40540,
        "zone": "South Hyderabad",
        "landmark": "Rajendranagar Pillar 200"
    },
    {
        "name": "Krishna",
        "email": "krishna@vehicletrouble.com",
        "phone": "9876500013",
        "latitude": 17.32250,
        "longitude": 78.47210,
        "zone": "South Hyderabad",
        "landmark": "Chandrayangutta X Road"
    },
    {
        "name": "Maveesh",
        "email": "maveesh@vehicletrouble.com",
        "phone": "9876500014",
        "latitude": 17.33210,
        "longitude": 78.46730,
        "zone": "South Hyderabad",
        "landmark": "Falaknuma Bus Depot"
    },
    {
        "name": "Venugopal",
        "email": "venugopal@vehicletrouble.com",
        "phone": "9876500015",
        "latitude": 17.36220,
        "longitude": 78.43510,
        "zone": "South Hyderabad",
        "landmark": "Attapur Main Road"
    },

    # Zone 4: West Hyderabad
    {
        "name": "Goutham",
        "email": "goutham@vehicletrouble.com",
        "phone": "9876500016",
        "latitude": 17.44020,
        "longitude": 78.34830,
        "zone": "West Hyderabad",
        "landmark": "Gachibowli Stadium Junction"
    },
    {
        "name": "Mahesh",
        "email": "mahesh@vehicletrouble.com",
        "phone": "9876500017",
        "latitude": 17.45030,
        "longitude": 78.38120,
        "zone": "West Hyderabad",
        "landmark": "Hitec City Cyber Towers"
    },
    {
        "name": "Murali",
        "email": "murali@vehicletrouble.com",
        "phone": "9876500018",
        "latitude": 17.44240,
        "longitude": 78.39050,
        "zone": "West Hyderabad",
        "landmark": "Madhapur Police Station"
    },
    {
        "name": "Vijay",
        "email": "vijay@vehicletrouble.com",
        "phone": "9876500019",
        "latitude": 17.46820,
        "longitude": 78.35840,
        "zone": "West Hyderabad",
        "landmark": "Kondapur RTO"
    },
    {
        "name": "Ichigo",
        "email": "ichigo@vehicletrouble.com",
        "phone": "9876500020",
        "latitude": 17.41610,
        "longitude": 78.34230,
        "zone": "West Hyderabad",
        "landmark": "Financial District Nanakramguda"
    },

    # Zone 5: Central / West-Central Hyderabad
    {
        "name": "Luffy",
        "email": "luffy@vehicletrouble.com",
        "phone": "9876500021",
        "latitude": 17.43420,
        "longitude": 78.44830,
        "zone": "Central/West-Central Hyderabad",
        "landmark": "Ameerpet Metro Hub"
    },
    {
        "name": "Naruto",
        "email": "naruto@vehicletrouble.com",
        "phone": "9876500022",
        "latitude": 17.41530,
        "longitude": 78.44210,
        "zone": "Central/West-Central Hyderabad",
        "landmark": "Banjara Hills Road No 1"
    },
    {
        "name": "Naga Harsha",
        "email": "nagaharsha@vehicletrouble.com",
        "phone": "9876500023",
        "latitude": 17.44420,
        "longitude": 78.47350,
        "zone": "Central/West-Central Hyderabad",
        "landmark": "Begumpet Flyover"
    },
    {
        "name": "Srikar",
        "email": "srikar@vehicletrouble.com",
        "phone": "9876500024",
        "latitude": 17.49500,
        "longitude": 78.39500,
        "zone": "Central/West-Central Hyderabad",
        "landmark": "KPHB Colony Temple"
    },
    {
        "name": "Harshith",
        "email": "harshith@vehicletrouble.com",
        "phone": "9876500025",
        "latitude": 17.49675,
        "longitude": 78.36273,
        "zone": "Central/West-Central Hyderabad",
        "landmark": "Miyapur X Road Bus Stop"
    }
]

# Backward compatibility alias
TEST_MECHANICS = FLEET_MECHANICS

_HEARTBEAT_THREAD_STARTED = False
_HEARTBEAT_LOCK = threading.Lock()

def seed_test_mechanics(conn_or_cursor=None, refresh_locations=True, reset_status=True):
    """
    Idempotently seed and update the 25 realistic mechanics across Greater Hyderabad.
    Ensures user accounts, mechanic records, base coordinates, and fresh location logs exist.
    Avoids duplicate accounts or unnecessary duplicate location logs.

    Password policy: every mechanic account is (re-)hashed with DEV_PASSWORD ("Mechanic@123").
    Only the bcrypt hash is stored in MySQL – the plaintext never touches the database.
    """
    own_conn = False
    if conn_or_cursor is None:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        own_conn = True
    elif hasattr(conn_or_cursor, "cursor"):
        conn = conn_or_cursor
        cursor = conn.cursor(dictionary=True)
    else:
        cursor = conn_or_cursor
        conn = None

    try:
        # Hash the shared development password ONCE (bcrypt is intentionally slow)
        default_pwd_hash = hash_password(DEV_PASSWORD)
        fleet_emails = {m["email"] for m in FLEET_MECHANICS}

        # 1. Clean up or migrate legacy test accounts if they exist
        legacy_emails = (
            "mechanic@gmail.com", "mechanic1@gmail.com", "mechanic2@gmail.com",
        )
        for leg_email in legacy_emails:
            if leg_email not in fleet_emails:
                cursor.execute("DELETE FROM mechanic_locations WHERE mechanic_email = %s", (leg_email,))
                cursor.execute("DELETE FROM mechanics WHERE email = %s", (leg_email,))
                cursor.execute("DELETE FROM users WHERE email = %s AND role = 'mechanic'", (leg_email,))

        # 2. Upsert the 25 fleet mechanics
        for m in FLEET_MECHANICS:
            # Upsert User account (always update password hash to DEV_PASSWORD)
            cursor.execute("SELECT id, role FROM users WHERE email = %s", (m["email"],))
            user = cursor.fetchone()
            if not user:
                cursor.execute("""
                    INSERT INTO users (name, email, password, role)
                    VALUES (%s, %s, %s, 'mechanic')
                """, (m["name"], m["email"], default_pwd_hash))
            else:
                cursor.execute("""
                    UPDATE users 
                    SET name = %s, role = 'mechanic', password = %s
                    WHERE email = %s
                """, (m["name"], default_pwd_hash, m["email"]))

            # Upsert Mechanics table record
            cursor.execute("SELECT id, status FROM mechanics WHERE email = %s", (m["email"],))
            mech = cursor.fetchone()
            if not mech:
                cursor.execute("""
                    INSERT INTO mechanics (name, email, phone, latitude, longitude, status, last_seen)
                    VALUES (%s, %s, %s, %s, %s, 'available', NOW())
                """, (m["name"], m["email"], m["phone"], m["latitude"], m["longitude"]))
            else:
                update_fields = ["name = %s", "phone = %s", "latitude = %s", "longitude = %s", "last_seen = NOW()"]
                params = [m["name"], m["phone"], m["latitude"], m["longitude"]]
                if reset_status:
                    update_fields.append("status = 'available'")
                params.append(m["email"])
                cursor.execute(f"UPDATE mechanics SET {', '.join(update_fields)} WHERE email = %s", tuple(params))

            # Idempotent location refresh in mechanic_locations
            if refresh_locations:
                cursor.execute("""
                    SELECT id FROM mechanic_locations 
                    WHERE mechanic_email = %s 
                      AND TIMESTAMPDIFF(MINUTE, created_at, NOW()) <= 2
                    ORDER BY id DESC LIMIT 1
                """, (m["email"],))
                recent_loc = cursor.fetchone()
                if recent_loc:
                    cursor.execute("""
                        UPDATE mechanic_locations 
                        SET latitude = %s, longitude = %s, created_at = NOW()
                        WHERE id = %s
                    """, (m["latitude"], m["longitude"], recent_loc["id"]))
                else:
                    cursor.execute("""
                        INSERT INTO mechanic_locations (mechanic_email, booking_id, latitude, longitude, created_at)
                        VALUES (%s, NULL, %s, %s, NOW())
                    """, (m["email"], m["latitude"], m["longitude"]))

        if own_conn and conn:
            conn.commit()
        logger.info(f"Fleet of {len(FLEET_MECHANICS)} mechanics successfully seeded across Greater Hyderabad.")
        return True
    except Exception as e:
        if own_conn and conn:
            conn.rollback()
        logger.error(f"Failed to seed mechanic fleet: {e}")
        # A caller that supplied its own cursor owns the transaction and must
        # receive the error so it can roll back rather than commit a partial seed.
        if not own_conn:
            raise
        return False
    finally:
        if own_conn:
            cursor.close()
            conn.close()

def refresh_test_mechanic_heartbeat():
    """
    Heartbeat tick: Refreshes timestamp for all available mechanics
    across the fleet to ensure location freshness remains active during runtime.
    """
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT email, latitude, longitude FROM mechanics WHERE status = 'available'")
        avail_mechs = cursor.fetchall()
        for mech in avail_mechs:
            email = mech["email"]
            lat = mech["latitude"]
            lng = mech["longitude"]

            cursor.execute("UPDATE mechanics SET last_seen = NOW() WHERE email = %s AND status = 'available'", (email,))

            # Check if recent location exists in mechanic_locations (within 2 min)
            cursor.execute("""
                SELECT id FROM mechanic_locations 
                WHERE mechanic_email = %s 
                  AND TIMESTAMPDIFF(MINUTE, created_at, NOW()) <= 2
                ORDER BY id DESC LIMIT 1
            """, (email,))
            recent = cursor.fetchone()
            if recent:
                cursor.execute("UPDATE mechanic_locations SET created_at = NOW() WHERE id = %s", (recent["id"],))
            else:
                cursor.execute("""
                    INSERT INTO mechanic_locations (mechanic_email, booking_id, latitude, longitude, created_at)
                    VALUES (%s, NULL, %s, %s, NOW())
                """, (email, lat, lng))

        conn.commit()
    except Exception as e:
        conn.rollback()
        logger.warning(f"Heartbeat tick error: {e}")
    finally:
        cursor.close()
        conn.close()

def start_heartbeat_daemon(interval_seconds=60):
    """
    Starts background daemon thread that periodically refreshes location timestamps
    for available mechanics.
    """
    global _HEARTBEAT_THREAD_STARTED
    with _HEARTBEAT_LOCK:
        if _HEARTBEAT_THREAD_STARTED:
            return
        _HEARTBEAT_THREAD_STARTED = True

    def _loop():
        logger.info(f"Mechanic fleet heartbeat daemon started (interval: {interval_seconds}s).")
        while True:
            try:
                time.sleep(interval_seconds)
                refresh_test_mechanic_heartbeat()
            except Exception as e:
                logger.error(f"Heartbeat daemon exception: {e}")

    thread = threading.Thread(target=_loop, daemon=True, name="FleetHeartbeatDaemon")
    thread.start()
