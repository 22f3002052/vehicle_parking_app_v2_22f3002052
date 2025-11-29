from flask import request
from flask_restful import Resource, marshal, reqparse
from flask_security import auth_required, roles_required
from extensions import cache
from services import SpotService
from .marshal_fields import spot_fields

parser = reqparse.RequestParser()
parser.add_argument("lot_id")
parser.add_argument("spot_number")
parser.add_argument("status")

marshal_fields = spot_fields
service = SpotService


def attach_active_reservation(spot):
    active = next((r for r in spot.reservations if r.status == "active"), None)

    if active:
        spot.active_reservation = {
            "id": active.id,
            "vehicle_number": active.vehicle_number,
            "parking_start": active.parking_start,
            "user_name": active.user.name if active.user else None,
            "user_email": active.user.email if active.user else None,
        }
    else:
        spot.active_reservation = None

    return spot


# /api/lot/:id
class SpotResource(Resource):
    @auth_required()
    @cache.cached(timeout=120)
    def get(self, id):
        item = service.get_by_id(id)
        item = attach_active_reservation(item)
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
        item = attach_active_reservation(item)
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
        item = attach_active_reservation(item)
        return marshal(item, marshal_fields), 200


class SpotListResource(Resource):
    @auth_required()
    @cache.cached(timeout=120)
    def get(self, lot_id=None):
        if lot_id is not None:
            items = service.get_by_lot_id(lot_id)
        else:
            items = service.get_all()

        items = [attach_active_reservation(i) for i in items]
        return marshal(items, marshal_fields), 200

    @auth_required()
    @roles_required("admin")
    def post(self):
        args = parser.parse_args()
        item = service.create(args)
        cache.clear()
        item = attach_active_reservation(item)
        return marshal(item, marshal_fields), 200
