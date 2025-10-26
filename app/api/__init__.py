# blueprint: module for organizing routes
from flask import Blueprint

# creating route groups (blueprint)
auth_bp = Blueprint('auth', __name__)
users_bp = Blueprint('users', __name__)
applications_bp = Blueprint('applications', __name__)
documents_bp = Blueprint('documents', __name__)
profiles_bp = Blueprint('profiles', __name__)
admin_bp = Blueprint('admin', __name__) 

# importing route handlers, after blueprint creation
from app.api import auth, users, applications, documents, profiles, admin