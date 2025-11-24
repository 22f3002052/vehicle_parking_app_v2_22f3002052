from flask import request
from flask_restful import Resource, marshal, reqparse
from services import UserService
from .marshal_fields import user_fields
from flask_security import current_user
from flask_security.decorators import auth_required, roles_required

parser = reqparse.RequestParser()
parser.add_argument("name")
parser.add_argument("email")

marshal_fields = user_fields
service = UserService


# /api/lot/:id
class UserResource(Resource):
    # @auth_required()
    def get(self, id):
        if current_user.has_role("user") and current_user.id != id:
            return {"message": "not authorized"}, 401
        item = service.get_by_id(id)
        return marshal(item, marshal_fields), 200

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

    def delete(self, id):
        if current_user.has_role("user") and current_user.id != id:
            return {"message": "not authorized"}, 401
        item = service.get_by_id(id)
        if not item:
            return {"message": "not found"}, 404
        message = service.delete(id)
        return message, 200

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


# /api/lot -> get, post
class UserListResource(Resource):
    # @roles_required("admin")
    def get(self):
        items = service.get_all()
        return marshal(items, marshal_fields), 200
