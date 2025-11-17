from extensions import db
from datetime import datetime, timezone
from flask_security.core import UserMixin, RoleMixin


class BaseModel(db.Model):
    __abstract__ = True

    id = db.Column(db.Integer, primary_key=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    upadated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    on_update = lambda: datetime.now(timezone.utc)


class User(BaseModel, UserMixin):
    __tablename__ = "user"

    name = db.Column(db.String, nullable=False)
    email = db.Column(db.String, nullable=False, unique=True)
    password = db.Column(db.String, nullable=False, unique=True)

    reservations = db.relationship("Reservations", backref="user", lazy=True)

    fs_uniquifier = db.Column(db.String, unique=True, nullable=False)
    active = db.Column(db.Boolean, default=True)
    roles = db.relationship("Role", backref="bearers", secondary="user_roles")


class Role(BaseModel, RoleMixin):
    name = db.Column(db.String, unique=True, nullable=False)
    description = db.Column(db.String, nullable=False)


class UserRoles(BaseModel):
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))
    role_id = db.Column(db.Integer, db.ForeignKey("role.id"))


class ParkingLot(BaseModel):
    __tablename__ = "parking_lot"

    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    address = db.Column(db.String(200))
    pincode = db.Column(db.String(10))
    max_spots = db.Column(db.Integer, nullable=False)

    parking_spots = db.relationship("ParkingSpot", backref="parking_lot", lazy=True, cascade="all, delete-orphan")


class ParkingSpot(BaseModel):
    __tablename__ = "parking_spot"

    spot_number = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(1), nullable=False, default="A")
    lot_id = db.Column(db.Integer, db.ForeignKey("parking_lot.id"), nullable=False)

    reservations = db.relationship("Reservations", backref="parking_spot", lazy=True)


class Reservations(BaseModel):
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    spot_id = db.Column(db.Integer, db.ForeignKey("parking_spot.id"), nullable=False)
    parking_time = db.Column(db.DateTime, nullable=False)
    hours = db.Column(db.Integer, nullable=False)
    leaving_time = db.Column(db.DateTime)
    cost = db.Column(db.Float)
    vehicle_number = db.Column(db.String(20))
    date = db.Column(db.Date, default=lambda: datetime.now(timezone.utc))
    rating = db.Column(db.Integer)
    remarks = db.Column(db.String(200))
