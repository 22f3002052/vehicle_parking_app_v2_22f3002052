from flask import request
from flask_restful import Resource, marshal, reqparse
from services import SpotService
from .marshal_fields import spot_fields

parser = reqparse.RequestParser()
parser.add_argument("lot_id")
parser.add_argument("spot_number")
parser.add_argument("status")

marshal_fields = spot_fields
service = SpotService


# /api/lot/:id
class SpotResource(Resource):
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
class SpotListResource(Resource):
    def get(self):
        items = service.get_all()
        return marshal(items, marshal_fields), 200

    def post(self):
        args = parser.parse_args()
        item = service.create(args)
        return marshal(item, marshal_fields), 200
