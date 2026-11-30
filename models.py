from datetime import datetime, date, timezone
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
import random

db = SQLAlchemy()

def utc_now():
    return datetime.now(timezone.utc)

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    shop_name = db.Column(db.String(120), nullable=False, default='Bespoke Atelier')
    tailor_name = db.Column(db.String(120), nullable=False, default='Master Tailor')
    phone = db.Column(db.String(30), nullable=True)
    address = db.Column(db.String(255), nullable=True, default='42 Craftman Row, Tailor Street')
    currency_symbol = db.Column(db.String(10), nullable=False, default='₹')
    created_at = db.Column(db.DateTime(timezone=True), default=utc_now)

    # Relationships
    orders = db.relationship('Order', backref='tailor', lazy='dynamic', cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.email} ({self.shop_name})>'


class Order(db.Model):
    __tablename__ = 'orders'

    id = db.Column(db.Integer, primary_key=True)
    tailor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    tracking_id = db.Column(db.String(32), unique=True, nullable=False, index=True)
    
    # Customer Details
    customer_name = db.Column(db.String(120), nullable=False)
    customer_phone = db.Column(db.String(30), nullable=False, index=True)
    customer_email = db.Column(db.String(120), nullable=True)
    is_vip = db.Column(db.Boolean, default=False)

    # Garment & Atelier Specifications
    article_category = db.Column(db.String(80), nullable=False, default='Suit / Blazer')
    fabric_details = db.Column(db.String(255), nullable=True)
    location_bay = db.Column(db.String(100), nullable=True, default='Bay 1 • Rack A')
    alteration_notes = db.Column(db.Text, nullable=True)
    measurements = db.Column(db.Text, nullable=True)

    # Lifecycle & Status: 'intake', 'cutting', 'sewing', 'pressing', 'ready', 'collected'
    status = db.Column(db.String(30), nullable=False, default='intake', index=True)
    is_urgent = db.Column(db.Boolean, default=False, index=True)
    due_date = db.Column(db.Date, nullable=False, default=date.today)

    # Financial / Payment Details
    total_amount = db.Column(db.Float, nullable=False, default=0.0)
    advance_amount = db.Column(db.Float, nullable=False, default=0.0)
    payment_status = db.Column(db.String(20), nullable=False, default='pending', index=True)

    created_at = db.Column(db.DateTime(timezone=True), default=utc_now)
    updated_at = db.Column(db.DateTime(timezone=True), default=utc_now, onupdate=utc_now)

    # Status logs
    status_logs = db.relationship('OrderStatusLog', backref='order', lazy='dynamic', cascade='all, delete-orphan', order_by='OrderStatusLog.timestamp.desc()')

    @property
    def balance_amount(self):
        balance = self.total_amount - self.advance_amount
        return max(0.0, round(balance, 2))

    @property
    def is_overdue(self):
        if self.status == 'collected':
            return False
        return self.due_date < date.today()

    @property
    def is_due_today(self):
        if self.status == 'collected':
            return False
        return self.due_date == date.today()

    @property
    def masked_phone(self):
        clean = ''.join(c for c in self.customer_phone if c.isdigit())
        if len(clean) >= 4:
            last4 = clean[-4:]
            return f"•••• ••{last4}"
        return "••••"

    @property
    def masked_customer_name(self):
        parts = self.customer_name.strip().split()
        if len(parts) > 1:
            return f"{parts[0]} {parts[1][0]}."
        return self.customer_name

    @staticmethod
    def generate_tracking_id():
        prefix = "ALT"
        num = random.randint(1000, 9999)
        candidate = f"{prefix}-{num}"
        while Order.query.filter_by(tracking_id=candidate).first() is not None:
            num = random.randint(1000, 9999)
            candidate = f"{prefix}-{num}"
        return candidate

    def update_payment_status(self):
        if self.advance_amount >= self.total_amount and self.total_amount > 0:
            self.payment_status = 'paid'
        elif self.advance_amount > 0:
            self.payment_status = 'partial'
        else:
            self.payment_status = 'pending'

    def __repr__(self):
        return f'<Order {self.tracking_id} - {self.customer_name}>'


class OrderStatusLog(db.Model):
    __tablename__ = 'order_status_logs'

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False, index=True)
    from_status = db.Column(db.String(30), nullable=True)
    to_status = db.Column(db.String(30), nullable=False)
    note = db.Column(db.String(255), nullable=True)
    timestamp = db.Column(db.DateTime(timezone=True), default=utc_now)

    def __repr__(self):
        return f'<OrderStatusLog Order#{self.order_id}: {self.from_status} -> {self.to_status}>'
