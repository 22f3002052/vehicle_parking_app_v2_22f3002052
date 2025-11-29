from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP

from models import db, Reservation, ParkingSpot, ParkingLot
from services.service_errors import ServiceError


class ReservationService:
    @staticmethod
    def quick_book(lot_id, user_id, vehicle_number=None):
        # Check if user already has an active reservation
        existing_active = Reservation.query.filter_by(user_id=user_id, status="active").first()
        if existing_active:
            raise ServiceError("You already have an active booking. Please release it before booking a new spot.")
        
        lot = ParkingLot.query.get(lot_id)
        if not lot:
            raise ServiceError("lot not found")

        # Find first available spot
        spot = ParkingSpot.query.filter_by(lot_id=lot_id, status="A").order_by(ParkingSpot.spot_number).first()
        if not spot:
            raise ServiceError("no available spots")

        reservation = Reservation(
            user_id=user_id,
            spot_id=spot.id,
            parking_start=datetime.now(timezone.utc),
            price_at_booking=lot.price_per_hour,
            status="active",
            vehicle_number=vehicle_number,
        )

        spot.status = "O"
        db.session.add(reservation)
        db.session.add(spot)
        db.session.commit()

        return reservation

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

        reservation = Reservation(
            user_id=user_id,
            spot_id=spot_id,
            parking_start=datetime.now(timezone.utc),
            price_at_booking=lot.price_per_hour,
            status="active",
            vehicle_number=vehicle_number,
        )

        spot.status = "O"
        db.session.add(reservation)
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
        
        if reservation.parking_start.tzinfo is None:
            reservation.parking_start = reservation.parking_start.replace(tzinfo=timezone.utc)
            
        delta = reservation.parking_end - reservation.parking_start

        minutes = int(delta.total_seconds() // 60)
        if minutes <= 0:
            minutes = 1

        reservation.duration_minutes = minutes

        price = Decimal(str(reservation.price_at_booking))
        hours = Decimal(minutes) / Decimal(60)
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

    @staticmethod
    def get_reservation_by_id(reservation_id):
        """Get a reservation by ID for authorization checks."""
        return Reservation.query.get(reservation_id)

    @staticmethod
    def cancel_reservation(reservation_id):
        """Cancel a reservation (admin only). Free up spot, no charge."""
        reservation = Reservation.query.get(reservation_id)
        if not reservation:
            raise ServiceError("reservation not found")

        if reservation.status != "active":
            raise ServiceError("only active reservations can be cancelled")

        # Set reservation status to cancelled
        reservation.status = "cancelled"
        reservation.parking_end = datetime.now(timezone.utc)
        reservation.total_cost = 0  # No charge for cancelled reservations

        # Free up the parking spot
        spot = reservation.parking_spot
        if spot:
            spot.status = "A"
            db.session.add(spot)

        db.session.add(reservation)
        db.session.commit()

        return reservation

