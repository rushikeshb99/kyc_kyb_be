from flask import request, jsonify, current_app
from app.api import documents_bp
from app.extensions import db
from app.models.application import Application
from app.models.document import Document
from app.enums.application_enums import DocumentStatus
from werkzeug.utils import secure_filename
import os
import uuid
from datetime import datetime

# allowed file extensions
ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg', 'gif', 'doc', 'docx'}

def allowed_file(filename):
    # check if file extension is allowed
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_file_size(file_path):
    # get file size in bytes
    return os.path.getsize(file_path)


@documents_bp.route('/upload', methods=['POST'])
@documents_bp.route('/upload/<application_id>', methods=['POST'])
def upload_document(application_id=None):
    """
    Upload a document for an application
    POST /api/documents/upload            (application_id in form data)
    POST /api/documents/upload/<id>       (application_id in URL)

    Accepts multipart/form-data with:
    - document_type: Type of document (passport, utility_bill, etc.)
    - file: The actual file
    """
    try:
        if 'file' not in request.files:
            return { 'error': 'No file provided' }, 400
        
        file = request.files['file']
        # Allow application_id to be provided either in the URL or in form data
        if not application_id:
            application_id = request.form.get('application_id')
        document_type = request.form.get('document_type')

        if not application_id or not document_type:
            return {'error': 'application_id and document_type are required'}, 400
        
        # check if file was selected
        if file.filename == '':
            return {'error': 'No file selected'}, 400
        
        # Validate file extension
        if not allowed_file(file.filename):
            return {
                'error': f'File type not allowed. Allowed types: {", ".join(ALLOWED_EXTENSIONS)}'
            }, 400
        
        # Accept any document_type string from the frontend (open-ended)
        # Do not enforce enum validation here so users can upload custom types.
        doc_type = document_type
        
        # checking if application exists
        application = Application.query.get(application_id)
        if not application:
            return {'error': 'Application not found'}, 404
        
        # generate unique filename
        file_extension = file.filename.rsplit('.', 1)[1].lower()
        stored_filename = f"{uuid.uuid4()}.{file_extension}"

        # create file path
        upload_folder = current_app.config['UPLOAD_FOLDER']
        file_path = os.path.join(upload_folder, stored_filename)

        file.save(file_path) # save file

        # get file info
        file_size = get_file_size(file_path)
        mime_type = file.content_type or 'application/octet-stream'

        # create document record
        document = Document(
            application_id=application_id,
            document_type=doc_type,
            original_filename=secure_filename(file.filename),
            stored_filename=stored_filename,
            file_path=file_path,
            file_size=file_size,
            mime_type=mime_type
        )

        db.session.add(document)
        db.session.commit()

        return {
            'status': 'success',
            'message': 'Document uploaded successfully',
            'document': document.to_dict()
        }, 201
        
    except Exception as e:
        db.session.rollback()
        # clean up file if database save failed
        if 'file_path' in locals() and os.path.exists(file_path):
            os.remove(file_path)
        return {'error': f'Upload failed: {str(e)}'}, 500
    

@documents_bp.route('/application/<application_id>', methods=['GET'])
def get_application_documents(application_id):
    """
    Get all documents for an application
    GET /api/documents/application/<application_id>
    """
    try:
        application = Application.query.get(application_id)
        if not application:
            return {'error': 'Application not found'}, 404
        
        documents = Document.query.filter_by(application_id=application_id).all()
        
        return {
            'status': 'success',
            'documents': [doc.to_dict() for doc in documents]
        }, 200
        
    except Exception as e:
        return {'error': f'Failed to get documents: {str(e)}'}, 500


@documents_bp.route('/<document_id>', methods=['DELETE'])
def delete_document(document_id):
    """
    Delete a document
    DELETE /api/documents/<document_id>
    """
    try:
        document = Document.query.get(document_id)
        if not document:
            return {'error': 'Document not found'}, 404
        
        # Delete file from disk
        if os.path.exists(document.file_path):
            os.remove(document.file_path)
        
        # Delete from database
        db.session.delete(document)
        db.session.commit()
        
        return {
            'status': 'success',
            'message': 'Document deleted successfully'
        }, 200
        
    except Exception as e:
        db.session.rollback()
        return {'error': f'Failed to delete document: {str(e)}'}, 500
