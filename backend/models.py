from extensions import db
from datetime import datetime, date, timezone
from flask_security.core import UserMixin, RoleMixin


class BaseModel(db.Model):
    __abstract__ = True

    id = db.Column(db.Integer, primary_key=True)

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    updated_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc)
    )


class User(BaseModel, UserMixin):
    __tablename__ = "user"

    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True)
    password = db.Column(db.String(255), nullable=False)
    
    # Profile fields
    phone = db.Column(db.String(20))
    address = db.Column(db.String(255))
    pincode = db.Column(db.String(10))

    # Flask-Security fields
    fs_uniquifier = db.Column(db.String(255), unique=True, nullable=False)
    active = db.Column(db.Boolean, default=True)

    # Role relationship (many-to-many)
    roles = db.relationship("Role", secondary="user_roles", backref=db.backref("bearers", lazy="dynamic"))

    # Relationship: user → reservations
    reservations = db.relationship("Reservation", backref="user", lazy="dynamic")


class Role(BaseModel, RoleMixin):
    __tablename__ = "role"

    name = db.Column(db.String(80), unique=True, nullable=False)
    description = db.Column(db.String(255))


class UserRoles(BaseModel):
    __tablename__ = "user_roles"

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))
    role_id = db.Column(db.Integer, db.ForeignKey("role.id"))


class ParkingLot(BaseModel):
    __tablename__ = "parking_lot"

    name = db.Column(db.String(100), nullable=False)
    price_per_hour = db.Column(db.Numeric(10, 2), nullable=False)
    address = db.Column(db.String(200))
    pincode = db.Column(db.String(10), index=True)
    max_spots = db.Column(db.Integer, nullable=False)

    parking_spots = db.relationship("ParkingSpot", backref="parking_lot", cascade="all, delete-orphan", lazy=True)


class ParkingSpot(BaseModel):
    __tablename__ = "parking_spot"

    spot_number = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(1), nullable=False, default="A", index=True)
    lot_id = db.Column(db.Integer, db.ForeignKey("parking_lot.id"), nullable=False)

    # Ensure no duplicate spot_number inside a lot
    __table_args__ = (db.UniqueConstraint("spot_number", "lot_id", name="uq_spot_per_lot"),)

    reservations = db.relationship("Reservation", backref="parking_spot", lazy="dynamic")


class Reservation(BaseModel):
    __tablename__ = "reservation"

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    spot_id = db.Column(db.Integer, db.ForeignKey("parking_spot.id"), nullable=False, index=True)

    parking_start = db.Column(db.DateTime, nullable=False)
    parking_end = db.Column(db.DateTime)

    duration_minutes = db.Column(db.Integer)

    # Snapshot price — needed because admin can later change price in lot
    price_at_booking = db.Column(db.Numeric(10, 2))

    # Final cost after leaving
    total_cost = db.Column(db.Numeric(12, 2))

    vehicle_number = db.Column(db.String(20))
    booking_date = db.Column(db.Date, default=date.today)

    status = db.Column(db.String(20), default="active", index=True)
    rating = db.Column(db.Integer)
    remarks = db.Column(db.String(200))
