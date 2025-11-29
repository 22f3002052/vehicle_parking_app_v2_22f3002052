from flask import Blueprint, jsonify
from flask_security import auth_required, roles_accepted
from extensions import cache
from services import AdminService
from services.reservation_service import ReservationService
from flask_restful import marshal
from resources.marshal_fields import reservation_fields

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/stats", methods=["GET"])
@auth_required()  # User must be logged in
@roles_accepted("admin")  # Only admin role allowed
@cache.cached(timeout=60)
def get_admin_stats():
    try:
        stats = AdminService.get_stats()
        return jsonify(stats)

    except Exception as e:
        print("Error in admin stats:", e)
        return jsonify({"error": "Internal server error"}), 500


@admin_bp.route("/reservation/<int:reservation_id>/cancel", methods=["POST"])
@auth_required()
@roles_accepted("admin")
def cancel_reservation(reservation_id):
    """Cancel a reservation (admin only)."""
    try:
        reservation = ReservationService.cancel_reservation(reservation_id)
        return jsonify(marshal(reservation, reservation_fields)), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400
