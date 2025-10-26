from enum import Enum

class UserType(Enum):
    """What type of customer is applying 
    Like choosing 'Personal' or 'Business' account
    """
    INDIVIDUAL = "individual"
    BUSINESS = "business"

class ApplicationStatus(Enum):
    """
    Where the application is in the process
    Like tracking a package delivery status
    """
    DRAFT = "draft"                    # Still being filled out
    SUBMITTED = "submitted"            # Sent for review
    UNDER_REVIEW = "under_review"      # Being checked by staff
    APPROVED = "approved"              # Accepted ✓
    REJECTED = "rejected"              # Declined ✗
    INCOMPLETE = "incomplete"          # Missing information

class DocumentType(Enum):
    """
    Types of documents we accept
    Like a checklist of valid ID types
    """
    # For individual people
    PASSPORT = "passport"
    DRIVERS_LICENSE = "drivers_license"
    NATIONAL_ID = "national_id"
    UTILITY_BILL = "utility_bill"
    BANK_STATEMENT = "bank_statement"
    
    # For businesses
    BUSINESS_REGISTRATION = "business_registration"
    TAX_CERTIFICATE = "tax_certificate"
    MEMORANDUM_OF_ASSOCIATION = "memorandum_of_association"
    ARTICLES_OF_INCORPORATION = "articles_of_incorporation"
    BENEFICIAL_OWNERSHIP = "beneficial_ownership"
    DIRECTOR_LIST = "director_list"

class DocumentStatus(Enum):
    """
    Status of uploaded documents
    """
    UPLOADED = "uploaded"      # File received
    PROCESSING = "processing"  # Being checked by AI/staff
    VERIFIED = "verified"      # Approved ✓
    REJECTED = "rejected"      # Not accepted ✗

class RiskLevel(Enum):
    """
    How risky this customer might be
    Like a credit score but for compliance
    """
    LOW = "low"        # Safe customer
    MEDIUM = "medium"  # Normal checks needed
    HIGH = "high"      # Extra verification required