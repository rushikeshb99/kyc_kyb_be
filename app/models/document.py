from app.extensions import db
from app.utils.database_helpers import BaseModel
from app.enums.application_enums import DocumentStatus
from sqlalchemy import Enum as SQLEnum

class Document(BaseModel):
    """
    Information about uploaded files/documents
    Like a filing cabinet record for each document
    """
    __tablename__ = 'documents'
    
    # Which application this belongs to
    application_id = db.Column(db.String(36), db.ForeignKey('applications.id'), nullable=False)
    
    # Document Information
    # Keep document type open-ended as a plain string to allow frontend-defined types
    document_type = db.Column(db.String(100), nullable=False)
    status = db.Column(SQLEnum(DocumentStatus), default=DocumentStatus.UPLOADED, nullable=False)
    
    # File Information
    original_filename = db.Column(db.String(255), nullable=False)  # What user named it
    stored_filename = db.Column(db.String(255), nullable=False)    # What we renamed it to
    file_path = db.Column(db.String(500), nullable=False)          # Where we saved it
    file_size = db.Column(db.Integer, nullable=False)              # Size in bytes
    mime_type = db.Column(db.String(100), nullable=False)          # File type (pdf, jpg, etc.)
    
    # AI Processing Results
    is_processed = db.Column(db.Boolean, default=False, nullable=False)
    extracted_data = db.Column(db.JSON)      # What AI found in the document
    confidence_score = db.Column(db.Integer) # How confident AI is (0-100)
    
    # Review Information (filled by staff)
    reviewed_by = db.Column(db.String(36), db.ForeignKey('admin_users.id'))
    reviewed_at = db.Column(db.DateTime)
    review_notes = db.Column(db.Text)
    rejection_reason = db.Column(db.Text)
    
    # Relationships
    application = db.relationship("Application", back_populates="documents")
    
    def get_file_size_mb(self):
        """Convert file size to MB for easier reading"""
        return round(self.file_size / (1024 * 1024), 2)
    
    def to_dict(self):
        return {
            'id': self.id,
            'document_type': self.document_type,
            'status': self.status.value,
            'original_filename': self.original_filename,
            'file_size_mb': self.get_file_size_mb(),
            'is_processed': self.is_processed,
            'confidence_score': self.confidence_score,
            'uploaded_at': self.created_at.isoformat()
        }
    
    def __repr__(self):
        return f'<Document {self.document_type} - {self.original_filename}>'