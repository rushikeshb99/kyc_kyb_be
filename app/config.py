import os
from dotenv import load_dotenv

load_dotenv()

class Config():
    # Secret key for security (like a password for your app)
    SECRET_KEY = os.environ.get('SECRET_KEY')
    # SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'

    # Database connection string (SQLite - simpler for development)
    SQLALCHEMY_DATABASE_URI  = os.environ.get('DTABASE_URL') or \
        'sqlite:///kyc_database.db'  # Creates a file called kyc_database.db
    
    # Don't track modifications (saves memory)
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # upload settings
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024 # 16mb max file size
    UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER') or 'uploads'
    # Required documents configuration by application type
    # Example: {'individual': ['passport', 'proof_of_address'], 'business': ['incorporation_certificate']}
    REQUIRED_DOCUMENTS = {
        'individual': [],
        'business': []
    }