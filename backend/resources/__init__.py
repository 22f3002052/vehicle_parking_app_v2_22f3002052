from flask_restful import Api
from flask import Blueprint
from resources.auth_resource import auth_bp
from .lot_resource import LotResource, LotListResource
from .spot_resource import SpotResource, SpotListResource
from .user_resource import UserResource, UserListResource

api_bp = Blueprint("api", __name__, url_prefix="/api")

api = Api(api_bp)

api.add_resource(LotListResource, "/lots")
api.add_resource(LotResource, "/lots/<int:id>")

api.add_resource(SpotListResource, "/spots")
api.add_resource(SpotResource, "/spots/<int:id>")

api.add_resource(UserListResource, "/users")
api.add_resource(UserResource, "/users/<int:id>")
