-- Create database if not exists
CREATE DATABASE IF NOT EXISTS vehicle_trouble;
USE vehicle_trouble;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    role ENUM('customer', 'mechanic', 'admin') NOT NULL DEFAULT 'customer',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Mechanics table
CREATE TABLE IF NOT EXISTS mechanics (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(100) UNIQUE,
    phone VARCHAR(20),
    latitude DOUBLE,
    longitude DOUBLE,
    status ENUM('available', 'busy', 'offline') DEFAULT 'available',
    active_jobs INT DEFAULT 0,
    ratings_count INT DEFAULT 0,
    average_rating DECIMAL(3,2) DEFAULT 0.00,
    last_seen TIMESTAMP NULL DEFAULT NULL
);

-- Admins table
CREATE TABLE IF NOT EXISTS admins (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    phone VARCHAR(20),
    role VARCHAR(50) DEFAULT 'admin',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Bookings table
CREATE TABLE IF NOT EXISTS bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    customer_email VARCHAR(120) NOT NULL,
    customer_name VARCHAR(100) NOT NULL,
    service_type VARCHAR(50) NOT NULL,
    vehicle_type VARCHAR(50) NOT NULL,
    location VARCHAR(255) NOT NULL,
    latitude DECIMAL(10,7),
    longitude DECIMAL(10,7),
    issue_text TEXT,
    status VARCHAR(50) DEFAULT 'pending',
    payment_status ENUM('pending', 'paid', 'not_required') DEFAULT 'not_required',
    amount INT, -- Amount in paise
    assigned_mechanic_email VARCHAR(120),
    fuel_type VARCHAR(20),
    litres DECIMAL(6,2),
    subscription_type VARCHAR(30),
    subscription_start DATE,
    subscription_end DATE,
    remaining_washes INT DEFAULT 0,
    is_subscription TINYINT(1) DEFAULT 0,
    assigned_at TIMESTAMP NULL DEFAULT NULL,
    completed_at TIMESTAMP NULL DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Booking Timeline table
CREATE TABLE IF NOT EXISTS booking_timeline (
    id INT AUTO_INCREMENT PRIMARY KEY,
    booking_id INT NOT NULL,
    status VARCHAR(50),
    remarks TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (booking_id) REFERENCES bookings(id) ON DELETE CASCADE
);

-- Mechanic Dynamic Location Tracking logs
CREATE TABLE IF NOT EXISTS mechanic_locations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    mechanic_email VARCHAR(120),
    booking_id INT,
    latitude DOUBLE,
    longitude DOUBLE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Quotations table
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
);

-- Quotation Items table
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
);

-- Payments table
CREATE TABLE IF NOT EXISTS payments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    booking_id INT NOT NULL,
    quote_id INT NULL,
    customer_email VARCHAR(120) NULL,
    razorpay_order_id VARCHAR(100) NOT NULL,
    razorpay_payment_id VARCHAR(100),
    razorpay_signature VARCHAR(255),
    amount DECIMAL(10,2) NOT NULL,
    currency VARCHAR(10) DEFAULT 'INR',
    status VARCHAR(50) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (booking_id) REFERENCES bookings(id) ON DELETE CASCADE,
    FOREIGN KEY (quote_id) REFERENCES quotations(id) ON DELETE SET NULL,
    INDEX idx_razorpay_payment_id (razorpay_payment_id)
);

-- Subscriptions table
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
);

-- Reviews table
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
);

-- Notifications table
CREATE TABLE IF NOT EXISTS notifications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_email VARCHAR(120) NOT NULL,
    title VARCHAR(150) NOT NULL,
    message TEXT NOT NULL,
    read_status TINYINT(1) DEFAULT 0,
    type VARCHAR(50) DEFAULT 'info',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Vehicles table
CREATE TABLE IF NOT EXISTS vehicles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    customer_email VARCHAR(120) NOT NULL,
    make VARCHAR(100) NOT NULL,
    model VARCHAR(100) NOT NULL,
    year INT NOT NULL,
    license_plate VARCHAR(50) NOT NULL,
    type VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Service Packages table
CREATE TABLE IF NOT EXISTS service_packages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    service_type VARCHAR(50) NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    description TEXT
);

-- Seed Service Packages
INSERT INTO service_packages (name, service_type, price, description) VALUES
('Mechanic Assistance', 'mechanic', 299.00, 'Roadside mechanic help / diagnostic'),
('Emergency Petrol (5L)', 'refuel', 525.00, '5 Litres of petrol delivered to your location'),
('Emergency Diesel (5L)', 'refuel', 475.00, '5 Litres of diesel delivered to your location'),
('One Time Car Wash', 'car_wash', 199.00, 'Single professional car wash service'),
('Car Wash Weekly Subscription', 'car_wash', 699.00, '4 washes in a month (1 per week)'),
('Car Wash Monthly Subscription', 'car_wash', 1299.00, '8 washes in a month (2 per week)'),
('Battery Jump Start', 'battery', 399.00, 'Quick battery jump start services'),
('Tire Puncture Repair', 'tire_repair', 149.00, 'On-site tire puncture repair service'),
('Flatbed Towing', 'towing', 999.00, 'Professional flatbed vehicle towing service');

-- Seed Admin
INSERT INTO users (name, email, password, role) VALUES
('Admin User', 'admin@gmail.com', '$2b$12$KkQcO1.a746kK1.nQc2nKe28vQ2jU2l86z.D223N2P2Y28.4W2192', 'admin'); -- Pass: 1234
INSERT INTO admins (name, email, phone) VALUES
('Admin User', 'admin@gmail.com', '9999988888');

-- Seed Mechanics
INSERT INTO users (name, email, password, role) VALUES
('raviteja', 'mechanic@gmail.com', '$2b$12$KkQcO1.a746kK1.nQc2nKe28vQ2jU2l86z.D223N2P2Y28.4W2192', 'mechanic'),
('manojkumar', 'mechanic1@gmail.com', '$2b$12$KkQcO1.a746kK1.nQc2nKe28vQ2jU2l86z.D223N2P2Y28.4W2192', 'mechanic'),
('venugopal', 'mechanic2@gmail.com', '$2b$12$KkQcO1.a746kK1.nQc2nKe28vQ2jU2l86z.D223N2P2Y28.4W2192', 'mechanic');

INSERT INTO mechanics (name, email, phone, latitude, longitude, status) VALUES
('raviteja', 'mechanic@gmail.com', '9876543210', 17.52103, 78.63103, 'available'),
('manojkumar', 'mechanic1@gmail.com', '9876543211', 17.49500, 78.39500, 'available'),
('venugopal', 'mechanic2@gmail.com', '9876543212', 17.49675, 78.36273, 'available');
