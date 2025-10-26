from app.extensions import db
from app.utils.database_helpers import BaseModel
from app.enums.application_enums import UserType, ApplicationStatus, RiskLevel, DocumentType
from sqlalchemy import Enum as SQLEnum

class Application(BaseModel):
    """
    Main KYC/KYB application
    Like a form that customers fill out
    """
    __tablename__ = 'applications'

    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable = False)

    # business or individual application
    application_type = db.Column(SQLEnum(UserType), nullable=False)
    
    # Current status in the approval process
    status = db.Column(SQLEnum(ApplicationStatus), default=ApplicationStatus.DRAFT, nullable=False)
    
    # Risk assessment
    risk_level = db.Column(SQLEnum(RiskLevel))
    
    # Flexible storage for form data (like a JSON notebook)
    submitted_data = db.Column(db.JSON)
    
    # Review information (filled by staff)
    reviewed_by = db.Column(db.String(36), db.ForeignKey('admin_users.id'))
    reviewed_at = db.Column(db.DateTime)
    review_notes = db.Column(db.Text)
    rejection_reason = db.Column(db.Text)
 
    submitted_at = db.Column(db.DateTime)
    approved_at = db.Column(db.DateTime)
    
    # Relationships (connections to other tables)
    user = db.relationship("User", back_populates="applications")
    documents = db.relationship("Document", back_populates="application", cascade="all, delete-orphan")
    individual_profile = db.relationship("IndividualProfile", back_populates="application", uselist=False, cascade="all, delete-orphan")
    business_profile = db.relationship("BusinessProfile", back_populates="application", uselist=False, cascade="all, delete-orphan")
    verification_checks = db.relationship("VerificationCheck", back_populates="application", cascade="all, delete-orphan")
    
    def get_completion_percentage(self):
        """
        Calculate how complete the application is (0-100%)
        Like a progress bar
        """
        required_docs = self.get_required_documents()
        uploaded_docs = len([doc for doc in self.documents 
                           if doc.status != 'rejected'])
        
        # Check if profile is complete
        profile_complete = bool(self.individual_profile or self.business_profile)
        
        # Calculate percentage
        total_requirements = len(required_docs) + 1  # +1 for profile
        completed_requirements = uploaded_docs + (1 if profile_complete else 0)
        
        if total_requirements == 0:
            return 0
        
        return min(100, int((completed_requirements / total_requirements) * 100))
    
    def get_required_documents(self):
        """
        Get list of documents needed based on application type
        """
        if self.application_type == UserType.INDIVIDUAL:
            return [DocumentType.PASSPORT, DocumentType.UTILITY_BILL]
        else:  # BUSINESS
            return [
                DocumentType.BUSINESS_REGISTRATION,
                DocumentType.TAX_CERTIFICATE,
                DocumentType.BENEFICIAL_OWNERSHIP
            ]
    
    def to_dict(self):
        """
        Convert to dictionary for API responses
        """
        return {
            'id': self.id,
            'application_type': self.application_type.value,
            'status': self.status.value,
            'risk_level': self.risk_level.value if self.risk_level else None,
            'completion_percentage': self.get_completion_percentage(),
            'created_at': self.created_at.isoformat(),
            'submitted_at': self.submitted_at.isoformat() if self.submitted_at else None,
            'approved_at': self.approved_at.isoformat() if self.approved_at else None,
        }
    
    def __repr__(self):
        return f'<Application {self.id} - {self.application_type.value}>'