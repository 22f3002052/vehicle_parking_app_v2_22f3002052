from flask_restful import Api
from flask import Blueprint
from .auth_resource import auth_bp
from .admin_resource import admin_bp
from .export_resource import export_bp
from .profile_resource import UserProfileResource, AdminProfileResource
from .lot_resource import LotResource, LotListResource
from .spot_resource import SpotResource, SpotListResource
from .user_resource import UserResource, UserListResource, UserStatsResource
from .reservation_resource import (
    StartReservationResource,
    EndReservationResource,
    UserReservationsResource,
    ReservationsListResource,
    QuickBookResource,
)


api_bp = Blueprint("api", __name__, url_prefix="/api")

api = Api(api_bp)

api_bp.register_blueprint(admin_bp)
api_bp.register_blueprint(export_bp)

api.add_resource(LotListResource, "/lots")
api.add_resource(LotResource, "/lots/<int:id>")

api.add_resource(SpotListResource, "/spots", "/lots/<int:lot_id>/spots")
api.add_resource(SpotResource, "/spots/<int:id>")

api.add_resource(UserListResource, "/users")
api.add_resource(UserResource, "/users/<int:id>")
api.add_resource(UserStatsResource, "/users/<int:user_id>/stats")

api.add_resource(StartReservationResource, "/reservations/start")
api.add_resource(EndReservationResource, "/reservations/end/<int:id>")
api.add_resource(UserReservationsResource, "/users/<int:user_id>/reservations")
api.add_resource(ReservationsListResource, "/reservations")
api.add_resource(QuickBookResource, "/reservation/quick-book")

api.add_resource(UserProfileResource, "/user/profile")
api.add_resource(AdminProfileResource, "/admin/profile")
