from app.extensions import db
from app.utils.database_helpers import BaseModel

class IndividualProfile(BaseModel):
    """
    Personal information for individual customers
    Like a detailed personal profile
    """
    __tablename__ = 'individual_profiles'
    
    # Link to the main application
    application_id = db.Column(db.String(36), db.ForeignKey('applications.id'), nullable=False)
    
    # Personal Information
    first_name = db.Column(db.String(100), nullable=False)
    middle_name = db.Column(db.String(100))
    last_name = db.Column(db.String(100), nullable=False)
    date_of_birth = db.Column(db.Date, nullable=False)  # Changed to Date only
    nationality = db.Column(db.String(100), nullable=False)
    gender = db.Column(db.String(20))
    
    # Contact Information
    phone_number = db.Column(db.String(20))
    address_line1 = db.Column(db.String(255), nullable=False)
    address_line2 = db.Column(db.String(255))
    city = db.Column(db.String(100), nullable=False)
    state_province = db.Column(db.String(100), nullable=False)
    postal_code = db.Column(db.String(20), nullable=False)
    country = db.Column(db.String(100), nullable=False)
    
    # Employment Information
    occupation = db.Column(db.String(100))
    employer_name = db.Column(db.String(255))
    annual_income_range = db.Column(db.String(50))  # e.g., "50000-75000"
    source_of_funds = db.Column(db.String(255))
    
    # Document Numbers (extracted from uploaded documents)
    passport_number = db.Column(db.String(50))
    national_id_number = db.Column(db.String(50))
    drivers_license_number = db.Column(db.String(50))
    
    # Relationship
    application = db.relationship("Application", back_populates="individual_profile")
    
    def get_full_name(self):
        """Get complete name"""
        parts = [self.first_name, self.middle_name, self.last_name]
        return ' '.join([part for part in parts if part])
    
    def to_dict(self):
        return {
            'id': self.id,
            'full_name': self.get_full_name(),
            'first_name': self.first_name,
            'last_name': self.last_name,
            'date_of_birth': self.date_of_birth.isoformat() if self.date_of_birth else None,
            'nationality': self.nationality,
            'phone_number': self.phone_number,
            'city': self.city,
            'country': self.country
        }
    
    def __repr__(self):
        return f'<IndividualProfile {self.get_full_name()}>'


class BusinessProfile(BaseModel):
    """
    Business information for company customers
    Like a company profile page
    """
    __tablename__ = 'business_profiles'
    
    # Link to the main application
    application_id = db.Column(db.String(36), db.ForeignKey('applications.id'), nullable=False)
    
    # Business Information
    business_name = db.Column(db.String(255), nullable=False)
    legal_business_name = db.Column(db.String(255))
    business_registration_number = db.Column(db.String(100), nullable=False)
    tax_identification_number = db.Column(db.String(100))
    incorporation_date = db.Column(db.Date)
    business_type = db.Column(db.String(100))  # LLC, Corporation, Partnership, etc.
    industry_sector = db.Column(db.String(100))
    
    # Business Address
    business_address_line1 = db.Column(db.String(255), nullable=False)
    business_address_line2 = db.Column(db.String(255))
    business_city = db.Column(db.String(100), nullable=False)
    business_state_province = db.Column(db.String(100), nullable=False)
    business_postal_code = db.Column(db.String(20), nullable=False)
    business_country = db.Column(db.String(100), nullable=False)
    
    # Financial Information
    annual_revenue_range = db.Column(db.String(50))
    number_of_employees_range = db.Column(db.String(50))
    primary_source_of_funds = db.Column(db.String(255))
    
    # Contact Information
    business_phone = db.Column(db.String(20))
    business_email = db.Column(db.String(255))
    website_url = db.Column(db.String(255))
    
    # Regulatory Information
    is_publicly_traded = db.Column(db.Boolean, default=False)
    stock_exchange = db.Column(db.String(100))
    is_regulated_entity = db.Column(db.Boolean, default=False)
    regulatory_licenses = db.Column(db.JSON)  # List of licenses
    
    # Relationships
    application = db.relationship("Application", back_populates="business_profile")
    beneficial_owners = db.relationship("BeneficialOwner", back_populates="business_profile", 
                                      cascade="all, delete-orphan")
    authorized_representatives = db.relationship("AuthorizedRepresentative", 
                                               back_populates="business_profile", 
                                               cascade="all, delete-orphan")
    
    def to_dict(self):
        return {
            'id': self.id,
            'business_name': self.business_name,
            'business_registration_number': self.business_registration_number,
            'business_type': self.business_type,
            'industry_sector': self.industry_sector,
            'business_city': self.business_city,
            'business_country': self.business_country,
            'incorporation_date': self.incorporation_date.isoformat() if self.incorporation_date else None
        }
    
    def __repr__(self):
        return f'<BusinessProfile {self.business_name}>'


class BeneficialOwner(BaseModel):
    """
    People who own significant parts of a business (usually 25%+)
    Required by law to identify real owners
    """
    __tablename__ = 'beneficial_owners'
    
    business_profile_id = db.Column(db.String(36), db.ForeignKey('business_profiles.id'), nullable=False)
    
    # Personal Information
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    date_of_birth = db.Column(db.Date, nullable=False)
    nationality = db.Column(db.String(100), nullable=False)
    
    # Ownership Information
    ownership_percentage = db.Column(db.Integer, nullable=False)  # e.g., 30 for 30%
    position_title = db.Column(db.String(100))
    is_ultimate_beneficial_owner = db.Column(db.Boolean, default=False)
    
    # Contact Information
    email = db.Column(db.String(255))
    phone_number = db.Column(db.String(20))
    
    # Address
    address_line1 = db.Column(db.String(255), nullable=False)
    address_line2 = db.Column(db.String(255))
    city = db.Column(db.String(100), nullable=False)
    state_province = db.Column(db.String(100), nullable=False)
    postal_code = db.Column(db.String(20), nullable=False)
    country = db.Column(db.String(100), nullable=False)
    
    # Relationship
    business_profile = db.relationship("BusinessProfile", back_populates="beneficial_owners")
    
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    def __repr__(self):
        return f'<BeneficialOwner {self.get_full_name()} - {self.ownership_percentage}%>'


class AuthorizedRepresentative(BaseModel):
    """
    People authorized to act on behalf of the business
    Like employees with signing authority
    """
    __tablename__ = 'authorized_representatives'
    
    business_profile_id = db.Column(db.String(36), db.ForeignKey('business_profiles.id'), nullable=False)
    
    # Personal Information
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    position_title = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(255), nullable=False)
    phone_number = db.Column(db.String(20))
    
    # Authority Information
    authorization_scope = db.Column(db.Text)  # What they're allowed to do
    is_primary_contact = db.Column(db.Boolean, default=False)
    
    # Relationship
    business_profile = db.relationship("BusinessProfile", back_populates="authorized_representatives")
    
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    def __repr__(self):
        return f'<AuthorizedRepresentative {self.get_full_name()} - {self.position_title}>'