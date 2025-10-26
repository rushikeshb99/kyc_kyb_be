from flask import request, jsonify
from app.api import admin_bp
from app.extensions import db
from app.models.application import Application
from app.models.admin import AuditLog
from app.enums.application_enums import ApplicationStatus
from datetime import datetime

@admin_bp.route('/applications/pending', methods=['GET'])
def get_pending_applications():
    """
    Get all applications pending review
    GET /api/admin/applications/pending
    """
    try:
        applications = Application.query.filter_by(status=ApplicationStatus.SUBMITTED).all()

        result = []
        for app in applications:
            app_data = app.to_dict()
            app_data['user_email'] = app.user.email
            app_data['document_count'] = len(app.documents)
            result.append(app_data)
        
        return {
            'status': 'success',
            'applications': result
        }, 200
    
    except Exception as e:
        return {'error': f'Failed to get pending applications: {str(e)}'}, 500
    
@admin_bp.route('/applications/<application_id>/review', methods=['PUT'])
def review_application(application_id):
    """
    Approve or reject an application
    PUT /api/admin/applications/<application_id>/review
    
    Body:
    {
        "decision": "approved" or "rejected",
        "notes": "Review comments"
    }
    """
    try:
        application = Application.query.get(application_id)
        if not application:
            return {'error': 'Application not found'}, 404
        
        if application.status != ApplicationStatus.SUBMITTED:
            return {'error': 'Application not ready for review'}, 400
        
        data = request.get_json()
        decision = data.get('decision')
        notes = data.get('notes', '')
        
        if decision not in ['approved', 'rejected']:
            return {'error': 'Decision must be "approved" or "rejected"'}, 400
        
        # Update application
        if decision == 'approved':
            application.status = ApplicationStatus.APPROVED
            application.approved_at = datetime.utcnow()
        else:
            application.status = ApplicationStatus.REJECTED
            application.rejection_reason = notes
        
        application.reviewed_at = datetime.utcnow()
        application.review_notes = notes
        
        # Create audit log
        audit_log = AuditLog(
            action=f'application_{decision}',
            resource_type='application',
            resource_id=application_id,
            details={'decision': decision, 'notes': notes}
        )
        
        db.session.add(audit_log)
        db.session.commit()
        
        return {
            'status': 'success',
            'message': f'Application {decision} successfully',
            'application': application.to_dict()
        }, 200
        
    except Exception as e:
        db.session.rollback()
        return {'error': f'Failed to review application: {str(e)}'}, 500

@admin_bp.route('/dashboard', methods=['GET'])
def admin_dashboard():
    """
    Get admin dashboard statistics
    GET /api/admin/dashboard
    """
    try:
        stats = {
            'total_applications': Application.query.count(),
            'pending_review': Application.query.filter_by(status=ApplicationStatus.SUBMITTED).count(),
            'approved': Application.query.filter_by(status=ApplicationStatus.APPROVED).count(),
            'rejected': Application.query.filter_by(status=ApplicationStatus.REJECTED).count(),
            'draft': Application.query.filter_by(status=ApplicationStatus.DRAFT).count()
        }
        
        return {
            'status': 'success',
            'stats': stats
        }, 200
        
    except Exception as e:
        return {'error': f'Failed to get dashboard stats: {str(e)}'}, 500
