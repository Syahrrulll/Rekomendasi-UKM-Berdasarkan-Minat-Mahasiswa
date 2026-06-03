from . import db
from datetime import datetime

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(150), nullable=False)
    angkatan = db.Column(db.String(10), nullable=False)
    jurusan = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class UkmProfile(db.Model):
    __tablename__ = 'ukm_profiles'
    id = db.Column(db.Integer, primary_key=True)
    ukm_name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=False)
    nlp_profile = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class RecommendationLog(db.Model):
    __tablename__ = 'recommendation_logs'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    input_interest = db.Column(db.Text, nullable=False)
    top_recommended_ukm_id = db.Column(db.Integer, db.ForeignKey('ukm_profiles.id'), nullable=True)
    similarity_score = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref=db.backref('recommendations', lazy=True))
    ukm = db.relationship('UkmProfile', backref=db.backref('recommendations', lazy=True))
