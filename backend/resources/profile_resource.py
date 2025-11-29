from flask import request
from flask_restful import Resource
from flask_security import current_user, auth_required
from werkzeug.security import generate_password_hash
from models import db, User


class BaseProfileResource(Resource):
    method_decorators = [auth_required()]

    def get(self):
        user = current_user._get_current_object()
        from .marshal_fields import user_fields
        from flask_restful import marshal
        return marshal(user, user_fields), 200

    def patch(self):
        return self.put()

    def put(self):
        user = current_user._get_current_object()
        data = request.get_json(silent=True) or {}

        updated = False

        if "full_name" in data and data["full_name"] != user.name:
            user.name = data["full_name"]
            updated = True

        if "email" in data and data["email"] != user.email:
            # Optional: add email uniqueness check
            if User.query.filter(User.email == data["email"], User.id != user.id).first():
                return {"message": "Email already taken"}, 400
            user.email = data["email"]
            updated = True

        if "phone" in data and data["phone"] != user.phone:
            user.phone = data["phone"]
            updated = True

        if "address" in data and data["address"] != user.address:
            user.address = data["address"]
            updated = True

        if "pincode" in data and data["pincode"] != user.pincode:
            user.pincode = data["pincode"]
            updated = True

        if "password" in data and data["password"].strip():
            user.password = generate_password_hash(data["password"])
            updated = True

        if not updated:
            return {"message": "No changes detected"}, 200

        try:
            db.session.commit()
            return {"message": "Profile updated successfully"}, 200
        except Exception as e:
            db.session.rollback()
            print(e)  # for debugging
            return {"message": "Failed to update profile"}, 500


# One for regular users
class UserProfileResource(BaseProfileResource):
    pass


# One for admins (same logic, different route)
class AdminProfileResource(BaseProfileResource):
    pass
