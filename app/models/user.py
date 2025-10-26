from app.extensions import db
from app.utils.database_helpers import BaseModel
from werkzeug.security import generate_password_hash, check_password_hash

class User(BaseModel):
    """
    Regular users who apply for KYC/KYB
    Like customer accounts in a banking app
    """
    __tablename__ = 'users'

    # user credentials
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable = False) #encrypted password

    # account status
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    is_verified = db.Column(db.Boolean, default=False, nullable=False)
    last_login = db.Column(db.DateTime)

    # Relationship: One user can have many applications
    applications = db.relationship("Application", back_populates="user", cascade="all, delete-orphan")

    def set_password(self, password):
        """
        Encrypt and store password safely
        Never store plain text passwords!
        """
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """
        Check if provided password matches stored hash
        """
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        """
        Convert user object to dictionary
        """
        return {
            'id': self.id,
            'email': self.email,
            'is_active': self.is_active,
            'is_verified': self.is_verified,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }
    
    def __repr__(self):
        return f"<User {self.email}>"