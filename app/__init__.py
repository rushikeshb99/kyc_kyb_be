from flask import Flask
from flask_cors import CORS
from app.config import Config
from app.extensions import db, migrate

def create_app(config_class=Config):
    # create flask application
    app = Flask(__name__)
    
    # Enable CORS for all routes
    CORS(app, resources={r"/api/*": {"origins": "http://localhost:5173"}})

    # load configuration
    app.config.from_object(config_class)

    # initialize extensions with app
    db.init_app(app)
    migrate.init_app(app, db)

    """ Import models so they are registered with SQLAlchemy
    This must be done after db is initialized but before creating tables """
    from app.models import user, application, profile, document, verification, admin

    # register api routes
    from app.api import auth_bp, users_bp, applications_bp, documents_bp, profiles_bp, admin_bp

    # add url prefix to all api routes
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(users_bp, url_prefix='/api/users') 
    app.register_blueprint(applications_bp, url_prefix='/api/applications')
    app.register_blueprint(documents_bp, url_prefix='/api/documents')
    app.register_blueprint(profiles_bp, url_prefix='/api/profiles')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')

    #create upload directory if it doesnt exists
    import os
    upload_dir = app.config['UPLOAD_FOLDER']
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)

    # health check route
    @app.route('/')
    def health_check():
        return {
            'status': 'success',
            'message': 'KYC/KYB API is running!',
            'version': '1.0.0'
        }
    
    # error handlers
    @app.errorhandler(404)
    def not_found(error):
        return { 'error': 'Not found' }, 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return { 'error': 'Internal server error' }, 500
    
    return app