from flask import request
from flask_restful import Resource, marshal, reqparse
from flask_security import auth_required, roles_required
from extensions import cache
from services import LotService
from .marshal_fields import lot_fields

parser = reqparse.RequestParser()
parser.add_argument("name")
parser.add_argument("price_per_hour")
parser.add_argument("address")
parser.add_argument("pincode")
parser.add_argument("max_spots")

marshal_fields = lot_fields
service = LotService


# /api/lot/:id
class LotResource(Resource):
    @auth_required()
    @cache.cached(timeout=300)
    def get(self, id):
        item = service.get_by_id(id)
        return marshal(item, marshal_fields), 200

    @auth_required()
    @roles_required("admin")
    def put(self, id):
        item = service.get_by_id(id)
        if not item:
            return {"message": "not found"}, 404

        args = parser.parse_args()
        args["id"] = id
        item = service.update(args)
        cache.clear()
        return marshal(item, marshal_fields), 200

    @auth_required()
    @roles_required("admin")
    def delete(self, id):
        item = service.get_by_id(id)
        if not item:
            return {"message": "not found"}, 404
        message = service.delete(id)
        cache.clear()
        return message, 200

    @auth_required()
    @roles_required("admin")
    def patch(self, id):
        item = service.get_by_id(id)
        if not item:
            return {"message": "not found"}, 404
        data = request.get_json()
        data["id"] = id
        item = service.update(data)
        cache.clear()
        return marshal(item, marshal_fields), 200


# /api/lot -> get, post
class LotListResource(Resource):
    @auth_required()
    @cache.cached(timeout=300)
    def get(self):
        items = service.get_all()
        return marshal(items, marshal_fields), 200

    @auth_required()
    @roles_required("admin")
    def post(self):
        args = parser.parse_args()
        item = service.create(args)
        cache.clear()
        return marshal(item, marshal_fields), 200
