from flask import jsonify, request
from app.api import auth_bp
from app.extensions import db
from app.models.user import User
from werkzeug.security import check_password_hash
from datetime import datetime, timezone
import re

def validate_email(email):
    # check if email format is valid
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password):
    # check if password is strong enough
    if len(password) < 6:
        return False, "Password must be at least 6 characters"
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter"
    if not re.search(r'\d', password):
        return False, "Password must contain at least one number"
    return True, "Valid Password"

@auth_bp.route('/register', methods=['POST'])
def register():
    """
    Register a new user
    POST /api/auth/register
    Body: {"email": "user@example.com", "password": "MyPassword123"}
    """
    try:
        data = request.get_json() # get data from request

        if not data:
            return { 'error': 'No data provided' }, 400
        
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')

        if not email or not password:
            return { 'error': 'Email and password are required' }, 400
        
        if not validate_email(email):
            return { 'error': 'Invalid email format' }, 400
        
        is_valid, message = validate_password(password)
        if not is_valid:
            return {'error': message}, 400
        
        # check if user already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return {'error': 'User with this email already exists'}, 409
        
        # create new user
        user = User(email=email)
        user.set_password(password)

        # save user to db
        db.session.add(user)
        db.session.commit()

        return {
            'status': 'success',
            'message': 'user registered successfully',
            'user': user.to_dict()
        }, 201
    
    except Exception as e:
        db.session.rollback() #rollback any changes if error occurs
        return {'error': f'Registration failed: {str(e)}'}, 500
    
@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Login user
    POST /api/auth/login
    Body: {"email": "user@example.com", "password": "MyPassword123"}
    """
    try:
        data = request.get_json()

        if not data: 
            return { 'error': 'No data provided'}, 400
        
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')

        if not email or not password:
            return {'error': 'Email and password are required'}, 400
        
        # find user by email
        user = User.query.filter_by(email=email).first()

        if not user or not user.check_password(password):
            return {'error': 'Invalid email or password'}, 401
        
        # check if user account is active
        if not user.is_active:
            return {'error': 'Account is deactivated'}, 401
        
        # update last login time
        from datetime import datetime
        user.last_login = datetime.now(timezone.utc)
        db.session.commit()

        return {
            'status': 'success',
            'message': 'Login successful',
            'user': user.to_dict()
        }, 200
        
    except Exception as e:
        return {'error': f'Login failed: {str(e)}'}, 500