from flask import request
from flask_restful import Resource
from flask_security import current_user, auth_required
from models import db, User
from services.service_errors import ServiceError


class UserProfileResource(Resource):
    @auth_required()
    def put(self):
        if not current_user.is_authenticated:
            return {"message": "Authentication required"}, 401

        data = request.get_json() or {}
        user = current_user._get_current_object()

        # Allow updating these fields
        if "full_name" in data:
            user.name = data["full_name"]
        if "email" in data:
            user.email = data["email"]
        if "password" in data and data["password"]:
            user.password = data["password"]  # Make sure your User model hashes this!

        try:
            db.session.commit()
            return {"message": "Profile updated successfully"}, 200
        except Exception as e:
            db.session.rollback()
            return {"message": "Failed to update profile"}, 500


class AdminProfileResource(UserProfileResource):
    pass  # Same logic works for admin too
