from flask import request, jsonify
from flask_restful import Resource, marshal, reqparse
from services.reservation_service import ReservationService
from .marshal_fields import reservation_fields
from flask_security.decorators import roles_required

parser = reqparse.RequestParser()
parser.add_argument("user_id")
parser.add_argument("spot_id")
parser.add_argument("parking_start")
parser.add_argument("parking_end")
parser.add_argument("duration_minutes")
parser.add_argument("price_at_booking")
parser.add_argument("total_cost")
parser.add_argument("vehicle_number")
parser.add_argument("booking_date")
parser.add_argument("status")


class StartReservationResource(Resource):
    def post(self):
        data = request.get_json() or {}
        user_id = data.get("user_id")
        spot_id = data.get("spot_id")
        vehicle_number = data.get("vehicle_number")

        if not user_id or not spot_id:
            return {"message": "user_id and spot_id required"}, 400

        try:
            res = ReservationService.start_reservation(user_id, spot_id, vehicle_number)
            return marshal(res, reservation_fields), 201
        except Exception as e:
            return {"message": str(e)}, 400


class EndReservationResource(Resource):
    def post(self, id):
        try:
            res = ReservationService.end_reservation(id)
            return marshal(res, reservation_fields), 200
        except Exception as e:
            return {"message": str(e)}, 400


class UserReservationsResource(Resource):
    def get(self, user_id):
        try:
            items = ReservationService.get_user_reservations(user_id)
            return marshal(items, reservation_fields), 200
        except Exception as e:
            return {"message": str(e)}, 400


class ReservationsListResource(Resource):
    # @roles_required("admin")
    def get(self):
        try:
            items = ReservationService.get_all_reservations()
            return marshal(items, reservation_fields), 200
        except Exception as e:
            return {"message": str(e)}, 400
