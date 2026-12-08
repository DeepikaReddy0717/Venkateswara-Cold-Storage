CREATE DATABASE IF NOT EXISTS cold_storage CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE cold_storage;

CREATE TABLE users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(50) NOT NULL UNIQUE,
  full_name VARCHAR(100) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  role ENUM('admin','staff') NOT NULL DEFAULT 'staff',
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE customers (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  phone VARCHAR(15) NOT NULL UNIQUE,
  email VARCHAR(120) UNIQUE,
  address VARCHAR(255),
  registration_date DATE NOT NULL,
  is_demo BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX (name)
);

CREATE TABLE product_categories (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(60) NOT NULL UNIQUE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE products (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL UNIQUE,
  category_id INT NOT NULL,
  FOREIGN KEY (category_id) REFERENCES product_categories(id),
  description TEXT,
  storage_requirements VARCHAR(255),
  min_temp DECIMAL(5,2),
  max_temp DECIMAL(5,2),
  low_stock_threshold DECIMAL(10,2) NOT NULL DEFAULT 0,
  is_demo BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX (category_id),
  CHECK (min_temp <= max_temp),
  CHECK (low_stock_threshold >= 0)
);

CREATE TABLE storage_rooms (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(80) NOT NULL UNIQUE,
  storage_type VARCHAR(60) NOT NULL,
  total_capacity DECIMAL(10,2) NOT NULL,
  min_temp DECIMAL(5,2) NOT NULL,
  max_temp DECIMAL(5,2) NOT NULL,
  warning_margin DECIMAL(4,2) NOT NULL DEFAULT 1,
  status ENUM('active','maintenance','inactive') NOT NULL DEFAULT 'active',
  is_demo BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CHECK (total_capacity > 0),
  CHECK (min_temp < max_temp),
  CHECK (warning_margin >= 0)
);

CREATE TABLE pricing_rules (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(80) NOT NULL UNIQUE,
  basis ENUM('per_tonne_day','per_tonne_month','fixed') NOT NULL,
  rate DECIMAL(10,2) NOT NULL,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CHECK (rate >= 0)
);

CREATE TABLE bookings (
  id INT AUTO_INCREMENT PRIMARY KEY,
  customer_id INT NOT NULL,
  room_id INT NOT NULL,
  pricing_rule_id INT NOT NULL,
  agreed_rate DECIMAL(10,2) NOT NULL,
  start_date DATE NOT NULL,
  expected_end_date DATE NOT NULL,
  checked_in_at DATETIME,
  checked_out_at DATETIME,
  status ENUM('pending','confirmed','checked_in','checked_out','cancelled') NOT NULL DEFAULT 'pending',
  created_by INT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (customer_id) REFERENCES customers(id),
  FOREIGN KEY (room_id) REFERENCES storage_rooms(id),
  FOREIGN KEY (pricing_rule_id) REFERENCES pricing_rules(id),
  FOREIGN KEY (created_by) REFERENCES users(id),
  INDEX (room_id, status),
  INDEX (start_date),
  CHECK (expected_end_date >= start_date)
);

CREATE TABLE booking_items (
  id INT AUTO_INCREMENT PRIMARY KEY,
  booking_id INT NOT NULL,
  product_id INT NOT NULL,
  quantity DECIMAL(10,2) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (booking_id) REFERENCES bookings(id),
  FOREIGN KEY (product_id) REFERENCES products(id),
  UNIQUE (booking_id, product_id),
  CHECK (quantity > 0)
);

CREATE TABLE inventory (
  id INT AUTO_INCREMENT PRIMARY KEY,
  booking_item_id INT NOT NULL UNIQUE,
  quantity DECIMAL(10,2) NOT NULL DEFAULT 0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (booking_item_id) REFERENCES booking_items(id),
  CHECK (quantity >= 0)
);

CREATE TABLE inventory_transactions (
  id INT AUTO_INCREMENT PRIMARY KEY,
  inventory_id INT NOT NULL,
  txn_type ENUM('in','out') NOT NULL,
  quantity DECIMAL(10,2) NOT NULL,
  note VARCHAR(255),
  created_by INT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (inventory_id) REFERENCES inventory(id),
  FOREIGN KEY (created_by) REFERENCES users(id),
  INDEX (created_at),
  CHECK (quantity > 0)
);

CREATE TABLE temperature_records (
  id INT AUTO_INCREMENT PRIMARY KEY,
  room_id INT NOT NULL,
  temperature DECIMAL(5,2) NOT NULL,
  status ENUM('normal','warning','critical') NOT NULL,
  source ENUM('manual','sensor') NOT NULL DEFAULT 'manual',
  recorded_at DATETIME NOT NULL,
  recorded_by INT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (room_id) REFERENCES storage_rooms(id),
  FOREIGN KEY (recorded_by) REFERENCES users(id),
  INDEX (room_id, recorded_at)
);

CREATE TABLE invoices (
  id INT AUTO_INCREMENT PRIMARY KEY,
  invoice_no VARCHAR(30) NOT NULL UNIQUE,
  booking_id INT NOT NULL,
  issue_date DATE NOT NULL,
  total_amount DECIMAL(12,2) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (booking_id) REFERENCES bookings(id),
  INDEX (issue_date),
  CHECK (total_amount >= 0)
);

CREATE TABLE invoice_items (
  id INT AUTO_INCREMENT PRIMARY KEY,
  invoice_id INT NOT NULL,
  description VARCHAR(255) NOT NULL,
  quantity DECIMAL(10,2) NOT NULL,
  unit_price DECIMAL(10,2) NOT NULL,
  amount DECIMAL(12,2) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (invoice_id) REFERENCES invoices(id)
);

CREATE TABLE payments (
  id INT AUTO_INCREMENT PRIMARY KEY,
  invoice_id INT NOT NULL,
  amount DECIMAL(12,2) NOT NULL,
  payment_date DATE NOT NULL,
  method ENUM('cash','upi','bank_transfer','cheque') NOT NULL,
  reference VARCHAR(80),
  recorded_by INT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (invoice_id) REFERENCES invoices(id),
  FOREIGN KEY (recorded_by) REFERENCES users(id),
  INDEX (payment_date),
  CHECK (amount > 0)
);

CREATE TABLE alerts (
  id INT AUTO_INCREMENT PRIMARY KEY,
  alert_type ENUM('temperature','low_stock') NOT NULL,
  severity ENUM('warning','critical') NOT NULL,
  message VARCHAR(255) NOT NULL,
  temperature_record_id INT,
  inventory_id INT,
  is_resolved BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (temperature_record_id) REFERENCES temperature_records(id),
  FOREIGN KEY (inventory_id) REFERENCES inventory(id),
  INDEX (is_resolved, alert_type)
);

CREATE VIEW room_capacity AS
SELECT r.id AS room_id, r.name, r.total_capacity,
       COALESCE(SUM(i.quantity),0) AS occupied_capacity,
       r.total_capacity - COALESCE(SUM(i.quantity),0) AS available_capacity
FROM storage_rooms r
LEFT JOIN bookings b ON b.room_id = r.id AND b.status IN ('confirmed','checked_in')
LEFT JOIN booking_items i ON i.booking_id = b.id
GROUP BY r.id, r.name, r.total_capacity;

CREATE VIEW invoice_balances AS
SELECT v.id AS invoice_id, v.total_amount,
       COALESCE(SUM(p.amount),0) AS paid_amount,
       v.total_amount - COALESCE(SUM(p.amount),0) AS balance,
       CASE
         WHEN COALESCE(SUM(p.amount),0) >= v.total_amount THEN 'paid'
         WHEN COALESCE(SUM(p.amount),0) > 0 THEN 'partially_paid'
         ELSE 'pending'
       END AS payment_status
FROM invoices v
LEFT JOIN payments p ON p.invoice_id = v.id
GROUP BY v.id, v.total_amount;
