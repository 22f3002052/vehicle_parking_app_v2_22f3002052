from models import db, User
from .service_errors import ServiceError

model = User


class UserService:

    @staticmethod
    def get_all():
        return model.query.all()

    @staticmethod
    def get_by_id(id):
        item = model.query.get(id)
        if not item:
            raise ServiceError("not found")
        return item

    @staticmethod
    def create(data):
        allowed_fields = {c.name for c in model.__table__.columns if c.name != "id"}

        for key in data:
            if key not in allowed_fields:
                raise ServiceError(f"Invalid field: {key}")

        filtered_data = {k: v for k, v in data.items() if k in allowed_fields}

        item = model(**filtered_data)
        db.session.add(item)
        db.session.commit()
        return item

    @staticmethod
    def delete(id):
        item = model.query.get(id)
        if not item:
            raise ServiceError("not found")

        db.session.delete(item)
        db.session.commit()
        return {"message": "item with {id} deleted successfully"}

    @staticmethod
    def update(data):
        item = model.query.get(data.get("id"))
        if not item:
            raise ServiceError("not found")

        allowed_fields = {c.name for c in model.__table__.columns if c.name != "id"}

        for key, value in data.items():
            if key == "id":
                continue

            if key not in allowed_fields:
                raise ServiceError(f"Invalid field: {key}")

            setattr(item, key, value)

        db.session.commit()
        return item

    @staticmethod
    def get_user_stats(user_id):
        from models import Reservation, ParkingSpot, ParkingLot
        from sqlalchemy import func
        from datetime import timedelta

        # Total Bookings
        total_bookings = Reservation.query.filter_by(user_id=user_id).count()

        # Total Spending (only completed)
        total_spending = (
            db.session.query(func.coalesce(func.sum(Reservation.total_cost), 0))
            .filter(Reservation.user_id == user_id, Reservation.status == "completed")
            .scalar()
        )

        # Active Reservation
        active_res = Reservation.query.filter_by(user_id=user_id, status="active").first()
        active_data = None
        if active_res:
            active_data = {
                "id": active_res.id,
                "lot_name": active_res.parking_spot.parking_lot.name,
                "spot_number": active_res.parking_spot.spot_number,
                "parking_start": active_res.parking_start.isoformat() if active_res.parking_start else None,
                "vehicle_number": active_res.vehicle_number,
            }

        # Daily spending for the last 30 days (for charts)
        from datetime import datetime, timezone

        thirty_days_ago = datetime.now(timezone.utc) - timedelta(days=30)

        daily_spending_query = (
            db.session.query(
                func.date(Reservation.parking_end).label("date"), func.sum(Reservation.total_cost).label("spending")
            )
            .filter(
                Reservation.user_id == user_id,
                Reservation.status == "completed",
                Reservation.parking_end >= thirty_days_ago,
            )
            .group_by(func.date(Reservation.parking_end))
            .order_by(func.date(Reservation.parking_end))
            .all()
        )

        daily_spending = [
            {"date": str(row.date), "spending": float(row.spending) if row.spending else 0}
            for row in daily_spending_query
        ]

        # Spending by Lot
        spending_by_lot_query = (
            db.session.query(ParkingLot.name, func.sum(Reservation.total_cost).label("spending"))
            .join(ParkingSpot, Reservation.spot_id == ParkingSpot.id)
            .join(ParkingLot, ParkingSpot.lot_id == ParkingLot.id)
            .filter(Reservation.user_id == user_id, Reservation.status == "completed")
            .group_by(ParkingLot.name)
            .all()
        )

        spending_by_lot = [
            {"name": row.name, "spending": float(row.spending) if row.spending else 0} for row in spending_by_lot_query
        ]

        return {
            "total_bookings": total_bookings,
            "total_spending": float(total_spending),
            "active_reservation": active_data,
            "daily_spending": daily_spending,
            "spending_by_lot": spending_by_lot,
        }
