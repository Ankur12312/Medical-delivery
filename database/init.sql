-- Create the database if it doesn't exist
CREATE DATABASE IF NOT EXISTS medicine_delivery;

-- Use the database
\c medicine_delivery;

-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "postgis";

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);
CREATE INDEX IF NOT EXISTS idx_prescriptions_patient_id ON prescriptions(patient_id);
CREATE INDEX IF NOT EXISTS idx_orders_customer_id ON orders(customer_id);
CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status);
CREATE INDEX IF NOT EXISTS idx_orders_pharmacy_id ON orders(pharmacy_id);
CREATE INDEX IF NOT EXISTS idx_medicines_pharmacy_id ON medicines(pharmacy_id);
CREATE INDEX IF NOT EXISTS idx_medicines_name ON medicines(name);
CREATE INDEX IF NOT EXISTS idx_reminders_user_id ON reminders(user_id);
CREATE INDEX IF NOT EXISTS idx_reminders_is_active ON reminders(is_active);

-- Sample data insertion (for development/testing)
-- This will be executed only if tables are empty

-- Insert sample pharmacy user
INSERT INTO users (email, username, role, full_name, phone, address, is_active)
SELECT 'pharmacy@example.com', 'pharmacy1', 'pharmacy', 'MediCare Pharmacy', '+91-9876543210', '123 Main St, City', true
WHERE NOT EXISTS (SELECT 1 FROM users WHERE email = 'pharmacy@example.com');

-- Insert sample patient user
INSERT INTO users (email, username, role, full_name, phone, address, is_active)
SELECT 'patient@example.com', 'patient1', 'patient', 'John Doe', '+91-9876543211', '456 Oak St, City', true
WHERE NOT EXISTS (SELECT 1 FROM users WHERE email = 'patient@example.com');

-- Insert sample delivery partner
INSERT INTO users (email, username, role, full_name, phone, address, is_active)
SELECT 'delivery@example.com', 'delivery1', 'delivery', 'Mike Wilson', '+91-9876543212', '789 Pine St, City', true
WHERE NOT EXISTS (SELECT 1 FROM users WHERE email = 'delivery@example.com');