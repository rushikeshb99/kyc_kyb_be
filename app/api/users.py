from flask import request, jsonify
from app.api import users_bp
from app.extensions import db
from app.models.user import User

@users_bp.route('/', methods=['GET'])
def get_all_users():
    """
    Get all users
    GET /api/users/all
    """
    try:
        all_users = User.query.all()
        if not all_users:
            return {'error': 'No users found'}, 404

        return {
            'status': 'success',
            'users': [user.to_dict() for user in all_users]
        }, 200
        
    except Exception as e:
        return { 'error': f'Failed to get all users: {str(e)}'}, 500

@users_bp.route('/<user_id>', methods=['GET'])
def get_user(user_id):
    """
    Get user details
    GET /api/users/<user_id>
    """
    try:
        user = User.query.get(user_id)
        if not user:
            return {'error': 'User not found'}, 404

        return {
            'status': 'success',
            'user': user.to_dict()
        }, 200

    except Exception as e:
        return { 'error': f'Failed to get user: {str(e)}'}, 500

@users_bp.route('/<user_id>', methods=['PUT'])
def update_user(user_id):
    """
    Update user details
    PUT /api/users/<user_id>
    Body: {"email": "newemail@example.com"}
    """
    try:
        user = User.query.get(user_id)
        if not user:
            return {'error': 'User not found'}, 404
        
        data = request.get_json()
        if not data:
            return {'error': 'No data provided'}, 400
        
        # update email if provided
        if 'email' in data:
            new_email = data['email'].strip().lower()

            # Check if email is already taken by another user
            existing_user = User.query.filter_by(email=new_email).first()
            if existing_user and existing_user.id != user.id:
                return { 'error': 'Email already taken' }, 409
            
            user.email = new_email
        
        db.session.commit()

        return {
            'status': 'success',
            'message': 'User updated successfully',
            'user': user.to_dict()
        }, 200

    except Exception as e:
        db.session.rollback()
        return { 'error': f'Failed to update user: {str(e)}'}, 500   

@users_bp.route('/deactivate/<user_id>', methods=['PATCH'])
def deactivate_user(user_id):
    """
    Deactivate a user (soft delete)
    PATCH /api/users/<user_id>/deactivate
    """
    try:
        user = User.query.get(user_id)
        if not user:
            return {'error': 'User not found'}, 404

        if not user.is_active:
            return {
                'status': 'success',
                'message': f'User with id {user_id} is already inactive'
            }, 200

        user.is_active = False
        db.session.commit()

        return {
            'status': 'success',
            'message': f'User with id {user_id} deactivated successfully',
            'user': user.to_dict()
        }, 200

    except Exception as e:
        db.session.rollback()
        return {'error': f'Failed to deactivate user: {str(e)}'}, 500

@users_bp.route('/<user_id>', methods=['DELETE'])
def delete_user(user_id):
    """
    Delete a user
    DELETE /api/users/<user_id>
    """
    try:
        user = User.query.get(user_id)
        if not user:
            return {'error': 'User not found'}, 404
        
        db.session.delete(user)
        db.session.commit()

        return {
            'status': 'success',
            'message': f'User with id {user_id} deleted successfully'
        }, 200
    
    except Exception as e:
        db.session.rollback()
        return {'error': f'Failed to delete user: {str(e)}'}, 500


# updated efficient version
# # rest all imports same, add this
# from werkzeug.exceptions import NotFound

# # -------------------------
# # Helpers
# # -------------------------

# def success_response(data=None, message=None, meta=None, code=200):
#     payload = {"status": "success"}
#     if message is not None:
#         payload["message"] = message
#     if data is not None:
#         payload["data"] = data
#     if meta is not None:
#         payload["meta"] = meta
#     return jsonify(payload), code

# def error_response(message, code=400):
#     return jsonify({"status": "error", "message": message}), code

# def parse_pagination_args():
#     page = request.args.get("page", default=1, type=int)
#     per_page = request.args.get("per_page", default=20, type=int)
#     # hard caps to prevent abuse
#     if per_page <= 0:
#         per_page = 20
#     if per_page > 100:
#         per_page = 100
#     if page <= 0:
#         page = 1
#     return page, per_page

# # Make Flask/SQLAlchemy 404s return JSON (uses e.description if provided)
# @users_bp.app_errorhandler(NotFound)
# def handle_not_found(e):
#     description = getattr(e, "description", None) or "Resource not found"
#     return error_response(description, 404)

# # -------------------------
# # Routes
# # -------------------------

# @users_bp.route("/", methods=["GET"])
# def get_all_users():
#     """
#     List users (paginated)
#     GET /api/users/?page=1&per_page=20&active_only=true|false
#     """
#     try:
#         page, per_page = parse_pagination_args()
#         active_only = request.args.get("active_only", default=None, type=str)

#         query = User.query
#         if active_only is not None:
#             # treat any "true"/"1"/"yes" as True
#             val = active_only.strip().lower()
#             want_active = val in ("true", "1", "yes")
#             query = query.filter_by(is_active=want_active)

#         pagination = query.order_by(User.created_at.desc()) \
#                           .paginate(page=page, per_page=per_page, error_out=False)

#         users = [u.to_dict() for u in pagination.items]
#         if not users:
#             # Return empty list with meta instead of 404 (better for clients)
#             return success_response(
#                 data={"users": users},
#                 meta={
#                     "page": pagination.page,
#                     "per_page": pagination.per_page,
#                     "total_pages": pagination.pages,
#                     "total_items": pagination.total,
#                 },
#                 code=200
#             )

#         return success_response(
#             data={"users": users},
#             meta={
#                 "page": pagination.page,
#                 "per_page": pagination.per_page,
#                 "total_pages": pagination.pages,
#                 "total_items": pagination.total,
#             },
#             code=200
#         )

#     except Exception as e:
#         db.session.rollback()
#         return error_response(f"Failed to get users: {str(e)}", 500)


# @users_bp.route("/<user_id>", methods=["GET"])
# def get_user(user_id):
#     """
#     Get user details
#     GET /api/users/<user_id>
#     """
#     try:
#         # Uses NotFound with description -> handled by app_errorhandler above
#         user = User.query.get_or_404(user_id, description="User not found")
#         return success_response(data={"user": user.to_dict()}, code=200)
#     except NotFound:
#         # Will be handled by the error handler — re-raise
#         raise
#     except Exception as e:
#         return error_response(f"Failed to get user: {str(e)}", 500)


# @users_bp.route("/<user_id>", methods=["PUT", "PATCH"])
# def update_user(user_id):
#     """
#     Update user details
#     PUT/PATCH /api/users/<user_id>
#     Body: {"email": "newemail@example.com"}
#     """
#     try:
#         user = User.query.get_or_404(user_id, description="User not found")

#         data = request.get_json(silent=True) or {}
#         if not data:
#             return error_response("No data provided", 400)

#         # Minimal validation: only update provided fields
#         if "email" in data:
#             new_email = (data.get("email") or "").strip().lower()
#             if not new_email:
#                 return error_response("Email cannot be empty", 400)

#             # Naive email sanity check (minimal)
#             if "@" not in new_email or "." not in new_email.split("@")[-1]:
#                 return error_response("Invalid email format", 400)

#             existing = User.query.filter_by(email=new_email).first()
#             if existing and existing.id != user.id:
#                 return error_response("Email already taken", 409)

#             user.email = new_email

#         # You can add more fields here later (e.g., is_verified) with similar minimal checks

#         db.session.flush()  # early constraint check
#         db.session.commit()

#         return success_response(
#             message="User updated successfully",
#             data={"user": user.to_dict()},
#             code=200
#         )

#     except NotFound:
#         raise
#     except Exception as e:
#         db.session.rollback()
#         return error_response(f"Failed to update user: {str(e)}", 500)


# @users_bp.route("/<user_id>/deactivate", methods=["PATCH"])
# def deactivate_user(user_id):
#     """
#     Deactivate a user (soft delete)
#     PATCH /api/users/<user_id>/deactivate
#     """
#     try:
#         user = User.query.get_or_404(user_id, description="User not found")

#         if not user.is_active:
#             return success_response(message=f"User {user_id} is already inactive", code=200)

#         user.is_active = False
#         db.session.flush()
#         db.session.commit()

#         return success_response(
#             message=f"User {user_id} deactivated successfully",
#             data={"user": user.to_dict()},
#             code=200
#         )

#     except NotFound:
#         raise
#     except Exception as e:
#         db.session.rollback()
#         return error_response(f"Failed to deactivate user: {str(e)}", 500)


# @users_bp.route("/<user_id>", methods=["DELETE"])
# def delete_user(user_id):
#     """
#     Hard delete a user
#     DELETE /api/users/<user_id>
#     """
#     try:
#         user = User.query.get_or_404(user_id, description="User not found")

#         db.session.delete(user)
#         db.session.flush()
#         db.session.commit()

#         return success_response(message=f"User {user_id} deleted successfully", code=200)

#     except NotFound:
#         raise
#     except Exception as e:
#         db.session.rollback()
#         return error_response(f"Failed to delete user: {str(e)}", 500)