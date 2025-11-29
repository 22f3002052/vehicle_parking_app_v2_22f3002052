from flask import request
from flask_restful import Resource, marshal, reqparse
from flask_security import current_user, auth_required, roles_required
from extensions import cache
from services import UserService
from .marshal_fields import user_fields

parser = reqparse.RequestParser()
parser.add_argument("name")
parser.add_argument("email")

marshal_fields = user_fields
service = UserService


class UserResource(Resource):
    @auth_required()
    def get(self, id):
        if current_user.has_role("user") and current_user.id != id:
            return {"message": "not authorized"}, 401
        item = service.get_by_id(id)
        return marshal(item, marshal_fields), 200

    @auth_required()
    def put(self, id):
        if current_user.has_role("user") and current_user.id != id:
            return {"message": "not authorized"}, 401
        item = service.get_by_id(id)
        if not item:
            return {"message": "not found"}, 404

        args = parser.parse_args()
        args["id"] = id
        item = service.update(args)
        return marshal(item, marshal_fields), 200

    @auth_required()
    def delete(self, id):
        if current_user.has_role("user") and current_user.id != id:
            return {"message": "not authorized"}, 401
        item = service.get_by_id(id)
        if not item:
            return {"message": "not found"}, 404
        message = service.delete(id)
        return message, 200

    @auth_required()
    def patch(self, id):
        if current_user.has_role("user") and current_user.id != id:
            return {"message": "not authorized"}, 401
        item = service.get_by_id(id)
        if not item:
            return {"message": "not found"}, 404
        data = request.get_json()
        data["id"] = id
        item = service.update(data)
        return marshal(item, marshal_fields), 200


class UserListResource(Resource):
    @auth_required()
    @roles_required("admin")
    def get(self):
        items = service.get_all()
        return marshal(items, marshal_fields), 200


class UserStatsResource(Resource):
    @auth_required()
    @cache.cached(timeout=60)
    def get(self, user_id):
        # Users can only view their own stats, admins can view any user's stats
        if current_user.has_role("user") and current_user.id != user_id:
            return {"message": "not authorized"}, 401
        
        try:
            stats = UserService.get_user_stats(user_id)
            return stats, 200
        except Exception as e:
            return {"message": str(e)}, 400
