from flask import request
from flask_restful import Resource, marshal, reqparse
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
    def get(self, id):
        item = service.get_by_id(id)
        return marshal(item, marshal_fields), 200

    def put(self, id):
        item = service.get_by_id(id)
        if not item:
            return {"message": "not found"}, 404

        args = parser.parse_args()
        args["id"] = id
        item = service.update(args)
        return marshal(item, marshal_fields), 200

    def delete(self, id):
        item = service.get_by_id(id)
        if not item:
            return {"message": "not found"}, 404
        message = service.delete(id)
        return message, 200

    def patch(self, id):
        item = service.get_by_id(id)
        if not item:
            return {"message": "not found"}, 404
        data = request.get_json()
        data["id"] = id
        item = service.update(data)
        return marshal(item, marshal_fields), 200


# /api/lot -> get, post
class LotListResource(Resource):
    def get(self):
        items = service.get_all()
        return marshal(items, marshal_fields), 200

    def post(self):
        args = parser.parse_args()
        item = service.create(args)
        return marshal(item, marshal_fields), 200
