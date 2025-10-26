from app.extensions import db
from app.utils.database_helpers import BaseModel

class VerificationCheck(BaseModel):
    """
    External verification checks (like ID verification services)
    Think of this as calling a 3rd party service to verify documents
    """
    __tablename__ = 'verification_checks'
    
    # Which application this check is for
    application_id = db.Column(db.String(36), db.ForeignKey('applications.id'), nullable=False)
    
    # Check Information
    check_type = db.Column(db.String(100), nullable=False)  # identity, address, sanction, etc.
    provider = db.Column(db.String(100), nullable=False)    # Jumio, Onfido, etc.
    status = db.Column(db.String(50), nullable=False)       # completed, pending, failed
    result = db.Column(db.String(50))                       # pass, fail, warn
    
    # Check Data (what we sent and received)
    request_data = db.Column(db.JSON)
    response_data = db.Column(db.JSON)
    confidence_score = db.Column(db.Integer)  # 0-100
    
    # Provider Information
    provider_check_id = db.Column(db.String(255))  # Their reference number
    provider_cost = db.Column(db.Integer)           # Cost in cents
    
    # Relationship
    application = db.relationship("Application", back_populates="verification_checks")
    
    def to_dict(self):
        return {
            'id': self.id,
            'check_type': self.check_type,
            'provider': self.provider,
            'status': self.status,
            'result': self.result,
            'confidence_score': self.confidence_score,
            'created_at': self.created_at.isoformat()
        }
    
    def __repr__(self):
        return f'<VerificationCheck {self.check_type} - {self.result}>'