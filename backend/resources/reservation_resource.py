from flask import request
from flask_restful import Resource, marshal, reqparse
from flask_security import current_user, auth_required, roles_required
from extensions import cache

from services.reservation_service import ReservationService
from services.lot_service import LotService
from services.spot_service import SpotService
from services.admin_service import AdminService

from .marshal_fields import reservation_fields


class QuickBookResource(Resource):
    @auth_required()
    def post(self):
        data = request.get_json() or {}
        lot_id = data.get("lot_id")
        user_id = data.get("user_id")
        vehicle_number = data.get("vehicle_number")

        if not lot_id or not user_id:
            return {"message": "lot_id and user_id required"}, 400

        # Users can only book for themselves, admins can book for anyone
        if current_user.has_role("user") and current_user.id != user_id:
            return {"message": "not authorized"}, 401

        try:
            res = ReservationService.quick_book(lot_id, user_id, vehicle_number)
            cache.clear()
            return marshal(res, reservation_fields), 201
        except Exception as e:
            return {"message": str(e)}, 400


class ReleaseReservationResource(Resource):
    @auth_required()
    def post(self):
        try:
            reservation = ReservationService.release_reservation(current_user.id)
            return marshal(reservation, reservation_fields), 200

        except Exception as e:
            return {"message": str(e)}, 400


class ActiveReservationResource(Resource):
    @auth_required()
    def get(self):
        try:
            reservation = ReservationService.get_active_reservation(current_user.id)
            if not reservation:
                return {"message": "no active reservation"}, 404

            return marshal(reservation, reservation_fields), 200

        except Exception as e:
            return {"message": str(e)}, 400


parser = reqparse.RequestParser()
parser.add_argument("user_id")
parser.add_argument("spot_id")
parser.add_argument("vehicle_number")


class StartReservationResource(Resource):
    @auth_required()
    def post(self):
        data = parser.parse_args()
        user_id = data.get("user_id")

        # Users can only book for themselves, admins can book for anyone
        if current_user.has_role("user") and current_user.id != int(user_id):
            return {"message": "not authorized"}, 401

        try:
            reservation = ReservationService.start_reservation(
                user_id=user_id, spot_id=data["spot_id"], vehicle_number=data.get("vehicle_number")
            )
            cache.clear()

            return marshal(reservation, reservation_fields), 201

        except Exception as e:
            return {"message": str(e)}, 400


class EndReservationResource(Resource):
    @auth_required()
    def post(self, id):
        # Check if user owns this reservation or is admin
        reservation = ReservationService.get_reservation_by_id(id)
        if not reservation:
            return {"message": "reservation not found"}, 404

        if current_user.has_role("user") and current_user.id != reservation.user_id:
            return {"message": "not authorized"}, 401

        try:
            reservation = ReservationService.end_reservation(id)
            cache.clear()
            return marshal(reservation, reservation_fields), 200

        except Exception as e:
            return {"message": str(e)}, 400


class UserReservationsResource(Resource):
    @auth_required()
    def get(self, user_id):
        # Users can only view their own reservations, admins can view any user's reservations
        if current_user.has_role("user") and current_user.id != user_id:
            return {"message": "not authorized"}, 401

        try:
            reservations = ReservationService.get_user_reservations(user_id)
            return marshal(reservations, reservation_fields), 200

        except Exception as e:
            return {"message": str(e)}, 400


class ReservationsListResource(Resource):
    @auth_required()
    @roles_required("admin")
    def get(self):
        try:
            reservations = ReservationService.get_all_reservations()
            return marshal(reservations, reservation_fields), 200

        except Exception as e:
            return {"message": str(e)}, 400
