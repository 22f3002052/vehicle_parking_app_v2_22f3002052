from models import db, ParkingSpot
from services.service_errors import ServiceError

model = ParkingSpot


class SpotService:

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
    def get_by_lot_id(lot_id):
        return model.query.filter_by(lot_id=lot_id).order_by(model.spot_number).all()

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
