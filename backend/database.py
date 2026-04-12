"""
Database models for storing loan decisions
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class LoanDecision(db.Model):
    """Model for storing loan approval decisions"""
    
    __tablename__ = 'loan_decisions'
    
    id = db.Column(db.Integer, primary_key=True)
    applicant_data = db.Column(db.JSON, nullable=False)  # Full applicant info
    decision = db.Column(db.String(50), nullable=False)  # APPROVED/REJECTED
    probability = db.Column(db.Float, nullable=False)    # Confidence score
    decision_hash = db.Column(db.String(255), nullable=False)  # SHA256 hash (not unique - allows duplicate features)
    shap_values = db.Column(db.JSON, nullable=True)      # SHAP explanations
    blockchain_hash = db.Column(db.String(255), nullable=True)  # Tx hash
    blockchain_verified = db.Column(db.Boolean, default=False)  # Verified status
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<LoanDecision {self.id}: {self.decision}>'
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'applicant_data': self.applicant_data,
            'decision': self.decision,
            'probability': self.probability,
            'decision_hash': self.decision_hash,
            'shap_values': self.shap_values,
            'blockchain_hash': self.blockchain_hash,
            'blockchain_verified': self.blockchain_verified,
            'timestamp': self.timestamp.isoformat()
        }


class BlockchainRecord(db.Model):
    """Model for storing blockchain transaction records"""
    
    __tablename__ = 'blockchain_records'
    
    id = db.Column(db.Integer, primary_key=True)
    decision_id = db.Column(db.Integer, db.ForeignKey('loan_decisions.id'))
    transaction_hash = db.Column(db.String(255), unique=True, nullable=False)
    block_number = db.Column(db.Integer, nullable=True)
    gas_used = db.Column(db.Integer, nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(50), default='pending')  # pending/success/failed
    
    def __repr__(self):
        return f'<BlockchainRecord {self.transaction_hash}>'
