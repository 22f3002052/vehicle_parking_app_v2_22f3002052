from flask_restful import fields

lot_fields = {
    "id": fields.Integer,
    "name": fields.String,
    "price_per_hour": fields.Float,
    "max_spots": fields.Integer,
}

spot_fields = {
    "lot_id": fields.Integer,
    "spot_number": fields.Integer,
    "status": fields.String,
    # "parking_lot": fields.Nested(lot_fields),
}

user_fields = {
    "id": fields.Integer,
    "name": fields.String,
    "email": fields.String,
    "active": fields.Boolean,
}
