from app.extensions import db
from app.utils.database_helpers import BaseModel
from werkzeug.security import generate_password_hash, check_password_hash

class AdminUser(BaseModel):
    """
    Staff members who review and approve applications
    Separate from regular users for security
    """
    __tablename__ = 'admin_users'
    
    # Login Information
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    
    # Personal Information
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    
    # Role and Permissions
    role = db.Column(db.String(50), nullable=False)  # reviewer, supervisor, admin
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    permissions = db.Column(db.JSON)  # What they can do
    
    # Activity Tracking
    last_login = db.Column(db.DateTime)
    total_reviews = db.Column(db.Integer, default=0)
    
    def set_password(self, password):
        """Encrypt and store password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify password"""
        return check_password_hash(self.password_hash, password)
    
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'full_name': self.get_full_name(),
            'role': self.role,
            'total_reviews': self.total_reviews,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }
    
    def __repr__(self):
        return f'<AdminUser {self.email} - {self.role}>'


class AuditLog(BaseModel):
    """
    Track all important actions in the system
    Like security cameras for data changes
    """
    __tablename__ = 'audit_logs'
    
    # Who did the action
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'))
    admin_user_id = db.Column(db.String(36), db.ForeignKey('admin_users.id'))
    
    # What was done
    action = db.Column(db.String(100), nullable=False)      # created, updated, approved, etc.
    resource_type = db.Column(db.String(50), nullable=False) # application, document, etc.
    resource_id = db.Column(db.String(36), nullable=False)   # ID of what was changed
    
    # Additional Information
    details = db.Column(db.JSON)              # What exactly changed
    ip_address = db.Column(db.String(45))     # Where action came from
    user_agent = db.Column(db.String(500))    # What browser/app was used
    
    # Relationships
    user = db.relationship("User", foreign_keys=[user_id])
    admin_user = db.relationship("AdminUser", foreign_keys=[admin_user_id])
    
    def to_dict(self):
        return {
            'id': self.id,
            'action': self.action,
            'resource_type': self.resource_type,
            'resource_id': self.resource_id,
            'details': self.details,
            'created_at': self.created_at.isoformat()
        }
    
    def __repr__(self):
        return f'<AuditLog {self.action} on {self.resource_type}>'