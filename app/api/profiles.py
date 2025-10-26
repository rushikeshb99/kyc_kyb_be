from flask import jsonify, request
from app.api import profiles_bp
from app.extensions import db
from app.models.application import Application
from app.enums.application_enums import UserType, ApplicationStatus
from datetime import datetime

# profile schema for validation
INDIVIDUAL_REQUIRED_FIELDS = [
    'first_name', 'last_name', 'date_of_birth', 'nationality', 
    'phone_number', 'address_line1', 'city', 'country'
]

BUSINESS_REQUIRED_FIELDS = [
    'business_name', 'business_registration_number', 'business_type',
    'business_address_line1', 'business_city', 'business_country',
    'contact_person_name', 'contact_email'
]

def validate_profile_data(data, application_type):
    """validate profile data based on application type"""
    required_fields = INDIVIDUAL_REQUIRED_FIELDS if application_type == UserType.INDIVIDUAL else BUSINESS_REQUIRED_FIELDS
    
    missing_fields = []
    for field in required_fields:
        if not data.get(field):
            missing_fields.append(field)
        
    return missing_fields

@profiles_bp.route('/<application_id>', methods=['POST'])
def create_or_update_profile(application_id):
    """
    Create or update profile data for an application
    POST /api/profiles/<application_id>
    
    For Individual:
    {
        "first_name": "John",
        "last_name": "Doe", 
        "date_of_birth": "1990-01-01",
        "nationality": "US",
        "phone_number": "+1234567890",
        "address_line1": "123 Main St",
        "city": "New York", 
        "country": "US",
        "occupation": "Software Engineer"
    }
    
    For Business:
    {
        "business_name": "Tech Corp Inc",
        "business_registration_number": "REG123456",
        "business_type": "LLC",
        "business_address_line1": "456 Business Ave",
        "business_city": "San Francisco",
        "business_country": "US", 
        "contact_person_name": "Jane Smith",
        "contact_email": "jane@techcorp.com",
        "annual_revenue": "1M-5M"
    }
    """
    try:
        # find application
        application = Application.query.get(application_id)
        if not application:
            return { 'error': 'No application found' }, 404
        
        # check if application is still in draft status
        if application.status != ApplicationStatus.DRAFT:
            return { 'error': 'Cannot update profile after submission' }, 400
        
        data = request.get_json()
        if not data:
            return {'error': 'No data provided'}, 400
        
        # validate req fields
        missing_fields = validate_profile_data(data, application.application_type)
        if missing_fields:
            return {
                'error': 'Missing required fields',
                'missing_fields': missing_fields
            }, 400

        # store profile data in json field
        if not application.submitted_data:
            application.submitted_data = {}

        application.submitted_data['profile'] = data 
        application.submitted_data['profile_updated_at'] = datetime.utcnow().isoformat()

        db.session.commit()

        return {
            'status': 'success',
            'message': 'Profile updated successfully',
            'application': application.to_dict()
        }, 200
    
    except Exception as e:
        db.session.rollback()
        return {'error': f'Failed to update profile: {str(e)}'}, 500
    

@profiles_bp.route('/<application_id>', methods=['GET'])
def get_profile(application_id):
    """
    Get profile data for an application
    GET /api/profiles/<application_id>
    """
    try:
        application = Application.query.get(application_id)
        if not application:
            return { 'error': 'No application found' }, 404
        
        profile_data = {}
        if application.submitted_data and 'profile' in application.submitted_data:
            profile_data = application.submitted_data['profile']

        return {
            'status': 'success',
            'profile': profile_data,
            'application_type': application.application_type.value
        }, 200
        
    except Exception as e:
        return {'error': f'Failed to get profile: {str(e)}'}, 500
    
