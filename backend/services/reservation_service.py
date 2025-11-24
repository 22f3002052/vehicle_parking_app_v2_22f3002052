from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP

from models import db, Reservation, ParkingSpot, ParkingLot
from services.service_errors import ServiceError


class ReservationService:

    @staticmethod
    def start_reservation(user_id, spot_id, vehicle_number=None):
        spot = ParkingSpot.query.get(spot_id)
        if not spot:
            raise ServiceError("spot not found")

        if spot.status == "O":
            raise ServiceError("spot already occupied")

        lot = spot.parking_lot
        if not lot:
            raise ServiceError("parking lot not found for spot")

        price_snapshot = lot.price_per_hour

        reservation = Reservation(
            user_id=user_id,
            spot_id=spot_id,
            parking_start=datetime.now(timezone.utc),
            price_at_booking=price_snapshot,
            status="active",
            vehicle_number=vehicle_number,
        )
        db.session.add(reservation)

        spot.status = "O"
        db.session.add(spot)

        db.session.commit()
        return reservation

    @staticmethod
    def end_reservation(reservation_id):
        reservation = Reservation.query.get(reservation_id)
        if not reservation:
            raise ServiceError("reservation not found")

        if reservation.status != "active":
            raise ServiceError("reservation is not active")

        reservation.parking_end = datetime.now(timezone.utc)

        delta = reservation.parking_end - reservation.parking_start
        duration_minutes = int(delta.total_seconds() // 60)
        if duration_minutes <= 0:
            duration_minutes = 1

        reservation.duration_minutes = duration_minutes

        price = Decimal(str(reservation.price_at_booking))
        minutes = Decimal(duration_minutes)
        hours = minutes / Decimal(60)
        total_cost = (hours * price).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

        reservation.total_cost = total_cost
        reservation.status = "completed"

        spot = reservation.parking_spot
        if spot:
            spot.status = "A"
            db.session.add(spot)

        db.session.add(reservation)
        db.session.commit()

        return reservation

    @staticmethod
    def get_user_reservations(user_id):
        return Reservation.query.filter_by(user_id=user_id).order_by(Reservation.created_at.desc()).all()

    @staticmethod
    def get_all_reservations():
        return Reservation.query.order_by(Reservation.created_at.desc()).all()
