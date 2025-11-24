from flask import Blueprint, jsonify
from flask_security import auth_required, roles_accepted, current_user
from models import db, ParkingLot, ParkingSpot, User, Reservation
from sqlalchemy import func

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/stats", methods=["GET"])
# @auth_required()  # User must be logged in
# @roles_accepted("admin")  # Only admin role allowed
def get_admin_stats():
    try:
        # 1. Basic Counts
        total_lots = ParkingLot.query.count()
        total_spots = ParkingSpot.query.count()
        available_spots = ParkingSpot.query.filter_by(status="A").count()
        occupied_spots = ParkingSpot.query.filter_by(status="O").count()
        total_users = User.query.count()

        # 2. Total Revenue (only completed reservations)
        total_revenue_result = (
            db.session.query(func.coalesce(func.sum(Reservation.total_cost), 0))
            .filter(Reservation.status == "completed")
            .scalar()
        )

        # 3. Parking Utilization %
        parking_utilization = 0
        if total_spots > 0:
            parking_utilization = round((occupied_spots / total_spots) * 100, 2)

        # 4. Revenue by Lot
        revenue_by_lot = (
            db.session.query(ParkingLot.name, func.coalesce(func.sum(Reservation.total_cost), 0).label("revenue"))
            .join(ParkingSpot, ParkingLot.id == ParkingSpot.lot_id)
            .join(Reservation, ParkingSpot.id == Reservation.spot_id)
            .filter(Reservation.status == "completed")
            .group_by(ParkingLot.id, ParkingLot.name)
            .order_by(func.sum(Reservation.total_cost).desc())
            .all()
        )

        revenue_by_lot_list = [{"name": name, "revenue": float(revenue)} for name, revenue in revenue_by_lot]

        # 5. Top Performing Lots by Utilization
        lot_stats = (
            db.session.query(
                ParkingLot.id,
                ParkingLot.name,
                func.count(ParkingSpot.id).label("total_spots"),
                func.sum(case((ParkingSpot.status == "O", 1), else_=0)).label("occupied_spots"),
            )
            .join(ParkingSpot, ParkingLot.id == ParkingSpot.lot_id)
            .group_by(ParkingLot.id, ParkingLot.name)
            .having(func.count(ParkingSpot.id) > 0)
            .all()
        )

        top_performing_lots = []
        for lot in lot_stats:
            utilization = (lot.occupied_spots / lot.total_spots) * 100 if lot.total_spots > 0 else 0
            top_performing_lots.append(
                {
                    "name": lot.name,
                    "total_spots": lot.total_spots,
                    "occupied_spots": lot.occupied_spots,
                    "utilization": round(utilization, 2),
                }
            )

        # Sort by utilization descending
        top_performing_lots.sort(key=lambda x: x["utilization"], reverse=True)
        top_performing_lots = top_performing_lots[:10]  # Top 10

        # Final Response (matches your Vue exactly)
        return jsonify(
            {
                "total_lots": total_lots,
                "total_spots": total_spots,
                "available_spots": available_spots,
                "occupied_spots": occupied_spots,
                "total_users": total_users,
                "total_revenue": float(total_revenue_result or 0),
                "parking_utilization": parking_utilization,
                "revenue_by_lot": revenue_by_lot_list,
                "top_performing_lots": top_performing_lots,
            }
        )

    except Exception as e:
        print("Error in admin stats:", e)
        return jsonify({"error": "Internal server error"}), 500


# Helper for conditional sum
from sqlalchemy import case
