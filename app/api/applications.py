from flask import request, jsonify, current_app
from app.api import applications_bp
from app.extensions import db
from app.models.user import User
from app.models.application import Application
from app.enums.application_enums import UserType, ApplicationStatus
from datetime import datetime

@applications_bp.route('/', methods=['POST'])
def create_application():
    """
    Create a new KYC/KYB application
    POST /api/applications/
    Body: {
        "user_id": "user-uuid",
        "application_type": "individual" or "business"
    }
    """
    try:
        data = request.get_json()
        if not data:
            return {'error': 'No data provided'}, 400
        
        user_id = data.get('user_id')
        application_type = data.get('application_type')

        if not user_id or not application_type:
            return {'error': 'user_id and application_type are required'}, 400
        
        # validate application type
        try:
            app_type = UserType(application_type)
        except ValueError:
            return {'error': 'Invalid application_type. Must be "individual" or "business"'}, 400
        
        user = User.query.get(user_id)
        if not user:
            return {'error': 'User not found'}, 404
        
        # check if user already has a pending application
        existing_app = Application.query.filter_by(
            user_id=user_id,
            status=ApplicationStatus.DRAFT
        ).first()

        if existing_app:
            return {'error': 'User already has a draft application'}, 409
        
        # create new application
        application = Application(
            user_id=user_id,
            application_type=app_type
        )

        db.session.add(application)
        db.session.commit()

        return {
            'status': 'success',
            'message': 'Application created successfully',
            'application': application.to_dict()
        }, 201

    except Exception as e:
        db.session.rollback()
        return {'error': f'Failed to create application: {str(e)}'}, 500
    

@applications_bp.route('/', methods=['GET'])
def get_all_applications():
    """
    Get all applications
    GET /api/applications/
    """
    try:
        all_applications = Application.query.all()
        if not all_applications:
            return {'error': 'No Applications found'}, 404
        
        return {
            'status': 'success',
            'all_applications': [applications.to_dict() for applications in all_applications]
        }, 200
    
    except Exception as e:
        return {'error': f'Failed to get all applications: {str(e)}'}, 500


@applications_bp.route('/<application_id>', methods=['GET'])
def get_application(application_id):
    """
    Get application details
    GET /api/applications/<application_id>
    """
    try:
        application = Application.query.get(application_id)
        if not application:
            return {'error': 'Application not found'}, 404
        
        return {
            'status': 'success',
            'application': application.to_dict()
        }, 200
    
    except Exception as e:
        return {'error': f'Failed to get application: {str(e)}'}, 500


@applications_bp.route('/user/<user_id>', methods=['GET'])
def get_user_applications(user_id):
    """
    Get all applications for a user
    GET /api/applications/user/<user_id>
    """
    try:
        user = User.query.get(user_id)
        if not user:
            return {'error': 'User not found'}, 404
        
        applications = Application.query.filter_by(user_id=user_id).all()

        return {
            'status': 'success',
            'applications': [app.to_dict() for app in applications]
        }
    
    except Exception as e:
        return {'error': f'Failed to get applications: {str(e)}'}, 500
    

@applications_bp.route('/<application_id>/submit', methods=['PUT'])
def submit_application(application_id):
    """
    Submit application for review
    PUT /api/applications/<application_id>/submit
    """
    try:
        application = Application.query.get(application_id)
        if not application:
            return {'error': 'Application not found'}, 404

        if application.status != ApplicationStatus.DRAFT:
            return {'error': 'Application already submitted'}, 400
        
        # check if profile is completed
        if not application.submitted_data or 'profile' not in application.submitted_data:
            return {'error': 'Profile information is required'}, 400
        
        # check if req docs are uploaded
        # Read required documents from application config (open to change)
        required_docs = current_app.config.get('REQUIRED_DOCUMENTS', {}).get(application.application_type.value, [])
        uploaded_doc_types = [doc.document_type for doc in application.documents]
        missing_docs = [doc_type for doc_type in required_docs if doc_type not in uploaded_doc_types]

        if missing_docs:
            return {
                'error': 'Missing required documents',
                'missing_documents': missing_docs
            }, 400
        
        # submit application
        application.status = ApplicationStatus.SUBMITTED
        application.submitted_At = datetime.utcnow()

        db.session.commit()

        return {
            'status': 'success',
            'message': 'Application submitted successfully',
            'application': application.to_dict()
        }, 200
        
    except Exception as e:
        db.session.rollback()
        return {'error': f'Failed to submit application: {str(e)}'}, 500
    

@applications_bp.route('/<application_id>/complete', methods=['GET'])
def get_complete_application(application_id):
    """
    Get complete application data including profile and documents
    GET /api/applications/<application_id>/complete
    """
    try:
        application = Application.query.get(application_id)
        if not application:
            return {'error': 'Application not found'}, 404
        
        # Get profile data
        profile_data = {}
        if application.submitted_data and 'profile' in application.submitted_data:
            profile_data = application.submitted_data['profile']
        
        # Get documents
        documents = [doc.to_dict() for doc in application.documents]
        
        return {
            'status': 'success',
            'application': application.to_dict(),
            'profile': profile_data,
            'documents': documents,
            'user': application.user.to_dict()
        }, 200
        
    except Exception as e:
        return {'error': f'Failed to get complete application: {str(e)}'}, 500

@applications_bp.route('/<application_id>/required-documents', methods=['GET'])
def get_required_documents(application_id):
    """
    Return the list of required document type strings for the given application
    GET /api/applications/<application_id>/required-documents
    Reads the list from application config `REQUIRED_DOCUMENTS`.
    """
    try:
        application = Application.query.get(application_id)
        if not application:
            return {'error': 'Application not found'}, 404

        required_docs = current_app.config.get('REQUIRED_DOCUMENTS', {}).get(application.application_type.value, [])

        return {
            'status': 'success',
            'required_documents': required_docs
        }, 200
    except Exception as e:
        return {'error': f'Failed to get required documents: {str(e)}'}, 500