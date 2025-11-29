from flask_restful import fields

active_reservation_fields = {
    "id": fields.Integer,
    "vehicle_number": fields.String,
    "parking_start": fields.DateTime,
    "user_name": fields.String,
}

lot_fields = {
    "id": fields.Integer,
    "name": fields.String,
    "price_per_hour": fields.Float,
    "address": fields.String,
    "pincode": fields.Integer,
    "max_spots": fields.Integer,
}

user_fields = {
    "id": fields.Integer,
    "name": fields.String,
    "email": fields.String,
    "active": fields.Boolean,
    "created_at": fields.DateTime,
    "phone": fields.String,
    "address": fields.String,
    "pincode": fields.String,
}

reservation_fields = {
    "id": fields.Integer,
    "user_id": fields.Integer,
    "spot_id": fields.Integer,
    "parking_start": fields.DateTime,
    "parking_end": fields.DateTime,
    "duration_minutes": fields.Integer,
    "price_at_booking": fields.Float,
    "total_cost": fields.Float,
    "vehicle_number": fields.String,
    "booking_date": fields.String,
    "status": fields.String,
    "created_at": fields.DateTime,
    "updated_at": fields.DateTime,
    "user": fields.Nested(user_fields),
    "spot_number": fields.Integer(attribute="parking_spot.spot_number"),
    "lot_name": fields.String(attribute="parking_spot.parking_lot.name"),
}

spot_fields = {
    "id": fields.Integer,
    "lot_id": fields.Integer,
    "spot_number": fields.Integer,
    "status": fields.String,
    "active_reservation": fields.Nested(active_reservation_fields, allow_null=True),
}
