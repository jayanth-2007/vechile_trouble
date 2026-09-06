import os
import bcrypt
import mysql.connector
from dotenv import load_dotenv

# Load env variables
load_dotenv()

def migrate():
    print("Starting database migration...")
    
    # Connect to MySQL
    db = mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME", "vehicle_trouble")
    )
    cursor = db.cursor(dictionary=True)
    
    try:
        # 1. Create Payments table
        print("Checking/creating 'payments' table...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS payments (
                id INT AUTO_INCREMENT PRIMARY KEY,
                booking_id INT NOT NULL,
                razorpay_order_id VARCHAR(100) NOT NULL,
                razorpay_payment_id VARCHAR(100),
                razorpay_signature VARCHAR(255),
                amount DECIMAL(10,2) NOT NULL,
                status VARCHAR(50) DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (booking_id) REFERENCES bookings(id) ON DELETE CASCADE
            )
        """)
        
        # 2. Create Subscriptions table
        print("Checking/creating 'subscriptions' table...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS subscriptions (
                id INT AUTO_INCREMENT PRIMARY KEY,
                customer_email VARCHAR(120) NOT NULL,
                plan_name VARCHAR(50) NOT NULL,
                billing_period VARCHAR(50) NOT NULL,
                price DECIMAL(10,2) NOT NULL,
                status VARCHAR(50) DEFAULT 'active',
                starts_at DATE NOT NULL,
                ends_at DATE NOT NULL,
                remaining_washes INT DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 3. Create Reviews table
        print("Checking/creating 'reviews' table...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reviews (
                id INT AUTO_INCREMENT PRIMARY KEY,
                booking_id INT NOT NULL,
                customer_email VARCHAR(120) NOT NULL,
                mechanic_email VARCHAR(120),
                rating INT NOT NULL CHECK(rating >= 1 AND rating <= 5),
                comment TEXT,
                image_path VARCHAR(255),
                status VARCHAR(50) DEFAULT 'approved',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (booking_id) REFERENCES bookings(id) ON DELETE CASCADE
            )
        """)
        
        # 4. Create Notifications table
        print("Checking/creating 'notifications' table...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS notifications (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_email VARCHAR(120) NOT NULL,
                title VARCHAR(150) NOT NULL,
                message TEXT NOT NULL,
                read_status TINYINT(1) DEFAULT 0,
                type VARCHAR(50) DEFAULT 'info',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 5. Create Vehicles table
        print("Checking/creating 'vehicles' table...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS vehicles (
                id INT AUTO_INCREMENT PRIMARY KEY,
                customer_email VARCHAR(120) NOT NULL,
                make VARCHAR(100) NOT NULL,
                model VARCHAR(100) NOT NULL,
                year INT NOT NULL,
                license_plate VARCHAR(50) NOT NULL,
                type VARCHAR(50) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 6. Create Service Packages table
        print("Checking/creating 'service_packages' table...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS service_packages (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                service_type VARCHAR(50) NOT NULL,
                price DECIMAL(10,2) NOT NULL,
                description TEXT
            )
        """)
        
        # 7. Create Admins table
        print("Checking/creating 'admins' table...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS admins (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                email VARCHAR(120) NOT NULL UNIQUE,
                phone VARCHAR(20),
                role VARCHAR(50) DEFAULT 'admin',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 8. Seed Default Service Packages if empty
        cursor.execute("SELECT COUNT(*) as count FROM service_packages")
        if cursor.fetchone()["count"] == 0:
            print("Seeding default service packages...")
            packages = [
                ("Mechanic Assistance", "mechanic", 299.00, "Roadside mechanic help / diagnostic"),
                ("Emergency Petrol (5L)", "refuel", 525.00, "5 Litres of petrol delivered to your location"),
                ("Emergency Diesel (5L)", "refuel", 475.00, "5 Litres of diesel delivered to your location"),
                ("One Time Car Wash", "car_wash", 199.00, "Single professional car wash service"),
                ("Car Wash Weekly Subscription", "car_wash", 699.00, "4 washes in a month (1 per week)"),
                ("Car Wash Monthly Subscription", "car_wash", 1299.00, "8 washes in a month (2 per week)"),
                ("Battery Jump Start", "battery", 399.00, "Quick battery jump start services"),
                ("Tire Puncture Repair", "tire_repair", 149.00, "On-site tire puncture repair service"),
                ("Flatbed Towing", "towing", 999.00, "Professional flatbed vehicle towing service")
            ]
            cursor.executemany("""
                INSERT INTO service_packages (name, service_type, price, description)
                VALUES (%s, %s, %s, %s)
            """, packages)
        
        # 9. Alter Bookings table
        print("Altering 'bookings' table to allow custom VARCHAR types for status and service_type...")
        try:
            cursor.execute("ALTER TABLE bookings MODIFY COLUMN service_type VARCHAR(50) NOT NULL")
            cursor.execute("ALTER TABLE bookings MODIFY COLUMN status VARCHAR(50) DEFAULT 'pending'")
        except Exception as e:
            print(f"Note: Bookings table alter details: {e}")
            
        # 10. Add phone and rating columns to Mechanics if missing
        print("Checking columns for 'mechanics' table...")
        cursor.execute("SHOW COLUMNS FROM mechanics")
        columns = [col["Field"] for col in cursor.fetchall()]
        
        if "phone" not in columns:
            print("Adding 'phone' column to mechanics table...")
            cursor.execute("ALTER TABLE mechanics ADD COLUMN phone VARCHAR(20) AFTER name")
            # Populate with dummy phone number for existing mechanics
            cursor.execute("UPDATE mechanics SET phone = '9876543210' WHERE phone IS NULL")
            
        if "ratings_count" not in columns:
            print("Adding 'ratings_count' column to mechanics table...")
            cursor.execute("ALTER TABLE mechanics ADD COLUMN ratings_count INT DEFAULT 0")
            
        if "average_rating" not in columns:
            print("Adding 'average_rating' column to mechanics table...")
            cursor.execute("ALTER TABLE mechanics ADD COLUMN average_rating DECIMAL(3,2) DEFAULT 0.00")

        # Seed defaults in admins table if admin@gmail.com is not there
        cursor.execute("SELECT COUNT(*) as count FROM admins WHERE email='admin@gmail.com'")
        if cursor.fetchone()["count"] == 0:
            print("Seeding default admin profile in admins table...")
            cursor.execute("""
                INSERT INTO admins (name, email, phone)
                VALUES ('Admin User', 'admin@gmail.com', '9999988888')
            """)

        # 11. Hash Existing Plaintext Passwords
        print("Migrating plaintext user passwords to hashed passwords using bcrypt...")
        cursor.execute("SELECT id, password FROM users")
        users = cursor.fetchall()
        
        updated_count = 0
        for user in users:
            pwd = user["password"]
            # Check if password is already hashed (bcrypt hashes start with $2a$ or $2b$ and are 60 chars long)
            if pwd.startswith("$2") and len(pwd) == 60:
                continue # Already hashed
                
            hashed = bcrypt.hashpw(pwd.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            cursor.execute("UPDATE users SET password = %s WHERE id = %s", (hashed, user["id"]))
            updated_count += 1
            
        # 12. Create Quotations table
        print("Checking/creating 'quotations' table...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS quotations (
                id INT AUTO_INCREMENT PRIMARY KEY,
                booking_id INT NOT NULL,
                mechanic_email VARCHAR(120) NOT NULL,
                subtotal DECIMAL(10,2) NOT NULL DEFAULT 0.00,
                labour_amount DECIMAL(10,2) NOT NULL DEFAULT 0.00,
                parts_amount DECIMAL(10,2) NOT NULL DEFAULT 0.00,
                inspection_amount DECIMAL(10,2) NOT NULL DEFAULT 0.00,
                additional_amount DECIMAL(10,2) NOT NULL DEFAULT 0.00,
                total_amount DECIMAL(10,2) NOT NULL,
                currency VARCHAR(10) DEFAULT 'INR',
                status VARCHAR(50) DEFAULT 'sent',
                customer_notes TEXT,
                mechanic_notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                approved_at TIMESTAMP NULL DEFAULT NULL,
                rejected_at TIMESTAMP NULL DEFAULT NULL,
                paid_at TIMESTAMP NULL DEFAULT NULL,
                FOREIGN KEY (booking_id) REFERENCES bookings(id) ON DELETE CASCADE
            )
        """)

        # 13. Create Quotation Items table
        print("Checking/creating 'quotation_items' table...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS quotation_items (
                id INT AUTO_INCREMENT PRIMARY KEY,
                quote_id INT NOT NULL,
                description VARCHAR(255) NOT NULL,
                category VARCHAR(50) NOT NULL DEFAULT 'parts',
                quantity DECIMAL(8,2) NOT NULL DEFAULT 1.00,
                unit_price DECIMAL(10,2) NOT NULL DEFAULT 0.00,
                total DECIMAL(10,2) NOT NULL DEFAULT 0.00,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (quote_id) REFERENCES quotations(id) ON DELETE CASCADE
            )
        """)

        # 14. Check/update 'payments' table columns
        print("Checking columns for 'payments' table...")
        cursor.execute("SHOW COLUMNS FROM payments")
        pay_cols = [col["Field"] for col in cursor.fetchall()]

        if "quote_id" not in pay_cols:
            print("Adding 'quote_id' column to payments table...")
            cursor.execute("ALTER TABLE payments ADD COLUMN quote_id INT NULL AFTER booking_id")
            try:
                cursor.execute("ALTER TABLE payments ADD CONSTRAINT fk_payments_quote FOREIGN KEY (quote_id) REFERENCES quotations(id) ON DELETE SET NULL")
            except Exception as e:
                print(f"Note: payments quote foreign key note: {e}")

        if "customer_email" not in pay_cols:
            print("Adding 'customer_email' column to payments table...")
            cursor.execute("ALTER TABLE payments ADD COLUMN customer_email VARCHAR(120) NULL AFTER quote_id")

        if "currency" not in pay_cols:
            print("Adding 'currency' column to payments table...")
            cursor.execute("ALTER TABLE payments ADD COLUMN currency VARCHAR(10) DEFAULT 'INR' AFTER amount")

        # 15. Check/add index on razorpay_payment_id
        try:
            cursor.execute("SHOW INDEX FROM payments WHERE Key_name = 'idx_razorpay_payment_id'")
            if not cursor.fetchall():
                print("Adding index on razorpay_payment_id...")
                cursor.execute("CREATE INDEX idx_razorpay_payment_id ON payments (razorpay_payment_id)")
        except Exception as e:
            print(f"Note: index on payments note: {e}")

        # 16. Seed test mechanics with base locations and fresh location logs
        print("Seeding test mechanics and fresh location logs...")
        from services.dispatch_seed import seed_test_mechanics
        seed_test_mechanics(conn_or_cursor=cursor, refresh_locations=True, reset_status=True)

        db.commit()
        print(f"Successfully migrated {updated_count} user passwords to bcrypt!")
        print("Database migration completed successfully!")


        
    except Exception as e:
        db.rollback()
        print(f"Error during migration: {str(e)}")
        raise e
    finally:
        cursor.close()
        db.close()

if __name__ == "__main__":
    migrate()
