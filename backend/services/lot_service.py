from models import db, ParkingLot
from models import Reservation, ParkingSpot
from services.service_errors import ServiceError

model = ParkingLot


class LotService:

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

        filtered = {k: v for k, v in data.items() if k in allowed_fields}

        item = model(**filtered)
        db.session.add(item)
        db.session.flush()

        max_spots = int(filtered.get("max_spots", 0))
        for i in range(max_spots):
            db.session.add(ParkingSpot(spot_number=i + 1, lot_id=item.id, status="A"))

        db.session.commit()
        return item

    @staticmethod
    def delete(id):
        item = model.query.get(id)
        if not item:
            raise ServiceError("not found")

        active = (
            Reservation.query.join(ParkingSpot).filter(ParkingSpot.lot_id == id, Reservation.status == "active").first()
        )
        if active:
            raise ServiceError("cannot delete lot with active reservations")

        ParkingSpot.query.filter_by(lot_id=id).delete()

        db.session.delete(item)
        db.session.commit()
        return {"message": f"Lot {id} deleted successfully"}

    @staticmethod
    def update(data):
        item = model.query.get(data.get("id"))
        if not item:
            raise ServiceError("not found")

        new_max = data.get("max_spots")
        if new_max is not None:
            new_max = int(new_max)

            existing_spots = ParkingSpot.query.filter_by(lot_id=item.id).count()
            
            # Check if we are reducing spots below the highest occupied spot number
            if new_max < existing_spots:
                highest_occupied = ParkingSpot.query.filter_by(lot_id=item.id, status="O").order_by(ParkingSpot.spot_number.desc()).first()
                if highest_occupied and highest_occupied.spot_number > new_max:
                     raise ServiceError(f"Cannot reduce max_spots to {new_max}. Spot {highest_occupied.spot_number} is occupied.")

            if new_max > existing_spots:
                for num in range(existing_spots + 1, new_max + 1):
                    db.session.add(ParkingSpot(spot_number=num, lot_id=item.id, status="A"))

            elif new_max < existing_spots:
                spots_to_delete = ParkingSpot.query.filter(
                    ParkingSpot.lot_id == item.id, ParkingSpot.spot_number > new_max
                ).all()
                for s in spots_to_delete:
                    db.session.delete(s)

            item.max_spots = new_max

        allowed_fields = {c.name for c in model.__table__.columns if c.name != "id"}
        for key, value in data.items():
            if key != "id" and key in allowed_fields:
                setattr(item, key, value)

        db.session.commit()
        return item
