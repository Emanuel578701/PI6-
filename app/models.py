from app import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import re

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256))
    role = db.Column(db.String(20), nullable=False, default='collaborator')
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    donors = db.relationship('Donor', backref='user', lazy='dynamic')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        return self.role == 'admin'
    
    def is_collaborator(self):
        return self.role in ['admin', 'collaborator']
    
    def __repr__(self):
        return f'<User {self.username}>'

class Campaign(db.Model):
    __tablename__ = 'campaigns'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    goal_amount = db.Column(db.Numeric(10, 2), nullable=False)
    current_amount = db.Column(db.Numeric(10, 2), default=0.00)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default='active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    donations = db.relationship('Donation', backref='campaign', lazy='dynamic')
    
    @property
    def progress(self):
        if self.goal_amount == 0:
            return 0
        return (float(self.current_amount) / float(self.goal_amount)) * 100
    
    @property
    def is_active(self):
        return self.status == 'active'
    
    def __repr__(self):
        return f'<Campaign {self.name}>'

class Donor(db.Model):
    __tablename__ = 'donors'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), unique=True)
    phone = db.Column(db.String(20))
    document = db.Column(db.String(20), unique=True)
    address = db.Column(db.Text)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    donations = db.relationship('Donation', backref='donor', lazy='dynamic')
    
    @property
    def total_donated(self):
        return self.donations.filter_by(status='completed').with_entities(
            db.func.sum(Donation.amount)).scalar() or 0
    
    @property
    def donations_count(self):
        return self.donations.filter_by(status='completed').count()
    
    def is_valid_document(self):
        if not self.document:
            return True
        doc = re.sub(r'\D', '', self.document)
        return len(doc) in [11, 14]
    
    def __repr__(self):
        return f'<Donor {self.name}>'

class Donation(db.Model):
    __tablename__ = 'donations'
    
    id = db.Column(db.Integer, primary_key=True)
    donor_id = db.Column(db.Integer, db.ForeignKey('donors.id'), nullable=False)
    campaign_id = db.Column(db.Integer, db.ForeignKey('campaigns.id'), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    payment_method = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(20), default='pending')
    donation_date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    receipt_number = db.Column(db.String(50), unique=True)
    receipt_issued_at = db.Column(db.DateTime)
    proof_document = db.Column(db.String(255))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def generate_receipt_number(self):
        """Gera número de recibo - funciona mesmo se a doação ainda não foi commitada"""
        if not self.receipt_number:
            date_str = datetime.now().strftime('%Y%m%d')
            # Usar ID se existir, senão usar timestamp
            if self.id:
                unique_id = f"{self.id:04d}"
            else:
                unique_id = datetime.now().strftime('%H%M%S')
            self.receipt_number = f'RC-{date_str}-{unique_id}'
            self.receipt_issued_at = datetime.utcnow()
            return True
        return False
    
    def __repr__(self):
        return f'<Donation {self.id} - R$ {self.amount}>'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
