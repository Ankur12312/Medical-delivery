from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import enum

db = SQLAlchemy()

class UserRole(enum.Enum):
    PATIENT = "patient"
    PHARMACY = "pharmacy"
    DELIVERY = "delivery"
    ADMIN = "admin"

class OrderStatus(enum.Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PROCESSING = "processing"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class ReminderType(enum.Enum):
    DOSAGE = "dosage"
    REFILL = "refill"

class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200))
    role = db.Column(db.Enum(UserRole), default=UserRole.PATIENT)
    full_name = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    address = db.Column(db.Text)
    date_of_birth = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

    # Relationships
    prescriptions = db.relationship('Prescription', backref='patient', lazy='dynamic',
                                   foreign_keys='Prescription.patient_id')
    orders = db.relationship('Order', backref='customer', lazy='dynamic',
                            foreign_keys='Order.customer_id')
    reminders = db.relationship('Reminder', backref='user', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'username': self.username,
            'role': self.role.value,
            'full_name': self.full_name,
            'phone': self.phone,
            'address': self.address,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Pharmacy(db.Model):
    __tablename__ = 'pharmacies'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    license_number = db.Column(db.String(50), unique=True)
    address = db.Column(db.Text, nullable=False)
    phone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    opening_hours = db.Column(db.JSON)
    is_verified = db.Column(db.Boolean, default=False)
    rating = db.Column(db.Float, default=0.0)
    total_ratings = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    user = db.relationship('User', backref='pharmacy')
    orders = db.relationship('Order', backref='pharmacy', lazy='dynamic')
    inventory = db.relationship('Medicine', backref='pharmacy', lazy='dynamic')

class Medicine(db.Model):
    __tablename__ = 'medicines'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    generic_name = db.Column(db.String(200))
    manufacturer = db.Column(db.String(100))
    dosage = db.Column(db.String(50))
    form = db.Column(db.String(50))  # tablet, syrup, injection
    price = db.Column(db.Float)
    pharmacy_id = db.Column(db.Integer, db.ForeignKey('pharmacies.id'))
    stock_quantity = db.Column(db.Integer, default=0)
    requires_prescription = db.Column(db.Boolean, default=True)
    description = db.Column(db.Text)
    side_effects = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'generic_name': self.generic_name,
            'manufacturer': self.manufacturer,
            'dosage': self.dosage,
            'form': self.form,
            'price': self.price,
            'stock_quantity': self.stock_quantity,
            'requires_prescription': self.requires_prescription
        }

class Prescription(db.Model):
    __tablename__ = 'prescriptions'

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    doctor_name = db.Column(db.String(100))
    doctor_registration = db.Column(db.String(50))
    hospital_name = db.Column(db.String(200))
    diagnosis = db.Column(db.Text)
    prescription_date = db.Column(db.Date)
    image_path = db.Column(db.String(500))
    ocr_text = db.Column(db.Text)
    is_verified = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    medicines = db.relationship('PrescriptionMedicine', backref='prescription', lazy='dynamic')
    orders = db.relationship('Order', backref='prescription', lazy='dynamic')

class PrescriptionMedicine(db.Model):
    __tablename__ = 'prescription_medicines'

    id = db.Column(db.Integer, primary_key=True)
    prescription_id = db.Column(db.Integer, db.ForeignKey('prescriptions.id'), nullable=False)
    medicine_name = db.Column(db.String(200), nullable=False)
    dosage = db.Column(db.String(100))
    frequency = db.Column(db.String(50))  # e.g., "twice daily"
    duration = db.Column(db.String(50))  # e.g., "7 days"
    quantity = db.Column(db.Integer)
    instructions = db.Column(db.Text)
    extracted_by_ocr = db.Column(db.Boolean, default=False)

class Order(db.Model):
    __tablename__ = 'orders'

    id = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.String(50), unique=True, nullable=False)
    customer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    pharmacy_id = db.Column(db.Integer, db.ForeignKey('pharmacies.id'))
    prescription_id = db.Column(db.Integer, db.ForeignKey('prescriptions.id'))
    delivery_partner_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    status = db.Column(db.Enum(OrderStatus), default=OrderStatus.PENDING)
    total_amount = db.Column(db.Float, nullable=False)
    discount = db.Column(db.Float, default=0.0)
    delivery_fee = db.Column(db.Float, default=0.0)
    delivery_address = db.Column(db.Text)
    delivery_latitude = db.Column(db.Float)
    delivery_longitude = db.Column(db.Float)
    estimated_delivery = db.Column(db.DateTime)
    actual_delivery = db.Column(db.DateTime)
    tracking_id = db.Column(db.String(100))
    payment_method = db.Column(db.String(50))
    payment_status = db.Column(db.String(50))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    delivery_partner = db.relationship('User', foreign_keys=[delivery_partner_id])
    items = db.relationship('OrderItem', backref='order', lazy='dynamic')
    tracking = db.relationship('DeliveryTracking', backref='order', lazy='dynamic')

class OrderItem(db.Model):
    __tablename__ = 'order_items'

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    medicine_id = db.Column(db.Integer, db.ForeignKey('medicines.id'))
    medicine_name = db.Column(db.String(200), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Float, nullable=False)
    total_price = db.Column(db.Float, nullable=False)

    medicine = db.relationship('Medicine')

class DeliveryTracking(db.Model):
    __tablename__ = 'delivery_tracking'

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    status = db.Column(db.String(100))
    notes = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class Reminder(db.Model):
    __tablename__ = 'reminders'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    medicine_name = db.Column(db.String(200), nullable=False)
    reminder_type = db.Column(db.Enum(ReminderType), nullable=False)
    reminder_time = db.Column(db.Time, nullable=False)
    frequency = db.Column(db.String(50))  # daily, weekly, etc.
    days_of_week = db.Column(db.JSON)  # for weekly reminders
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)
    message = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'medicine_name': self.medicine_name,
            'reminder_type': self.reminder_type.value,
            'reminder_time': self.reminder_time.isoformat() if self.reminder_time else None,
            'frequency': self.frequency,
            'message': self.message,
            'is_active': self.is_active
        }