from celery import shared_task
import pyexcel
import os
from datetime import datetime, timedelta, timezone

# Import models
from models import Reservation, ParkingLot, ParkingSpot, User

# Email utilities
from worker.mail_service import send_email
from utils.templates import create_html_reminder, create_html_report

@shared_task(ignore_result=False)
def create_csv(user_id=None, report_type=None):
    """Generate a CSV file based on user_id or report_type."""
    task_id = create_csv.request.id
    filename = f'report_{task_id}.csv'
    base_dir = os.path.dirname(os.path.abspath(__file__))
    directory = os.path.join(base_dir, 'user-downloads')
    if not os.path.exists(directory):
        os.makedirs(directory)
    filepath = os.path.join(directory, filename)

    if user_id:
        # User Parking History
        reservations = Reservation.query.filter_by(user_id=user_id).all()
        data = []
        for r in reservations:
            spot = r.parking_spot
            lot = spot.parking_lot if spot else None
            data.append({
                'Booking ID': r.id,
                'Lot Name': lot.name if lot else 'N/A',
                'Spot Number': spot.spot_number if spot else 'N/A',
                'Vehicle Number': r.vehicle_number,
                'Start Time': r.parking_start,
                'End Time': r.parking_end,
                'Total Cost': r.total_cost,
                'Status': r.status,
                'Remarks': r.remarks,
            })
        pyexcel.save_as(records=data, dest_file_name=filepath)
    elif report_type == 'admin_lots':
        # Admin Lots Report
        lots = ParkingLot.query.all()
        data = []
        for lot in lots:
            # Assuming status 'A' means Available
            available = sum(1 for spot in lot.parking_spots if spot.status == 'A')
            data.append({
                'ID': lot.id,
                'Name': lot.name,
                'Address': lot.address,
                'Price/Hr': lot.price_per_hour,
                'Max Spots': lot.max_spots,
                'Available Spots': available,
            })
        pyexcel.save_as(records=data, dest_file_name=filepath)
    return filepath

@shared_task(ignore_result=True)
def email_reminder(to, subject, content):
    """Send an email using the MailHog SMTP server."""
    send_email(to, subject, content)

@shared_task(ignore_result=True)
def daily_reminders():
    """Send reminder emails to users who have not made a booking today."""
    utc_now = datetime.now(timezone.utc)
    today_start = utc_now.replace(hour=0, minute=0, second=0, microsecond=0)
    
    # Bookings that started today
    bookings_today = Reservation.query.filter(Reservation.parking_start >= today_start).all()
    users_booked_ids = {b.user_id for b in bookings_today}
    
    # Get all users with 'user' role
    # Since we can't easily join in the query without importing Role and UserRoles, 
    # we'll iterate or join if possible. Let's try a simpler approach if models are available.
    # Assuming User has 'roles' relationship.
    all_users = User.query.all()
    
    for user in all_users:
        is_regular_user = any(role.name == 'user' for role in user.roles)
        if is_regular_user and user.id not in users_booked_ids:
            html = create_html_reminder(user)
            email_reminder(user.email, 'Parking Reminder', html)

@shared_task(ignore_result=True)
def monthly_report():
    """Generate and email a monthly activity report to each user."""
    now = datetime.now()
    first_day_this_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    # End of last month
    last_month_end = first_day_this_month - timedelta(seconds=1)
    # First day of last month
    first_day_last_month = (first_day_this_month - timedelta(days=1)).replace(day=1)
    
    all_users = User.query.all()
    
    for user in all_users:
        if not any(role.name == 'user' for role in user.roles):
            continue
            
        orders = Reservation.query.filter(
            Reservation.user_id == user.id,
            Reservation.parking_start >= first_day_last_month,
            Reservation.parking_start <= last_month_end
        ).all()
        
        if not orders:
            continue
            
        total_spent = sum(o.total_cost or 0 for o in orders)
        
        # Calculate most used lot
        lot_counts = {}
        for o in orders:
            # Safely access lot name
            lot_name = "Unknown"
            if o.parking_spot and o.parking_spot.parking_lot:
                lot_name = o.parking_spot.parking_lot.name
            
            lot_counts[lot_name] = lot_counts.get(lot_name, 0) + 1
            
        most_used_lot = max(lot_counts, key=lot_counts.get) if lot_counts else "N/A"
        
        html = create_html_report(user, orders, total_spent, most_used_lot)
        email_reminder(user.email, 'Monthly Activity Report', html)
