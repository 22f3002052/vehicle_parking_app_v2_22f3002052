import uuid
import random
from datetime import datetime, timedelta, timezone

from faker import Faker
from flask_security.utils import hash_password

from models import db, User, Role, UserRoles, ParkingLot, ParkingSpot, Reservation
from app import app  # your Flask app entry

fake = Faker()


# --------------------------------------------
# UTILITY: random datetime between range
# --------------------------------------------
def random_datetime(start, end):
    """Return random datetime between start and end."""
    delta = end - start
    random_sec = random.randrange(int(delta.total_seconds()))
    return start + timedelta(seconds=random_sec)


# --------------------------------------------
# SEED SCRIPT
# --------------------------------------------
with app.app_context():

    print("\n🔄 Dropping & creating all tables...")
    db.drop_all()
    db.create_all()
    print("✅ Database reset complete.\n")
    #
    # ----------------------------------------
    # ROLES
    # ----------------------------------------
    print("🔹 Creating roles...")

    role_admin = Role(name="admin", description="Administrator role")
    role_user = Role(name="user", description="Regular user role")

    db.session.add_all([role_admin, role_user])
    db.session.commit()

    print("✅ Roles created.")

    # ----------------------------------------
    # ADMIN USER
    # ----------------------------------------
    print("🔹 Creating admin user...")

    admin = User(
        name="Admin User",
        email="admin@gmail.com",
        password=hash_password("admin"),  # you will hash this later
        fs_uniquifier=str(uuid.uuid4()),
        active=True,
    )

    admin.roles.append(role_admin)
    db.session.add(admin)
    db.session.commit()

    print("✅ Admin user created.")

    # ----------------------------------------
    # 50 USERS
    # ----------------------------------------
    print("🔹 Creating 50 users...")

    users = []
    for _ in range(50):
        user = User(
            name=fake.name(),
            email=fake.unique.email(),
            password=hash_password("pass"),  # hash later
            fs_uniquifier=str(uuid.uuid4()),
            active=True,
        )
        user.roles.append(role_user)
        users.append(user)

    db.session.add_all(users)
    db.session.commit()

    print("✅ 50 users created.\n")

    # ----------------------------------------
    # PARKING LOTS (3 lots)
    # ----------------------------------------
    print("🔹 Creating parking lots + spots...")

    lot_data = [
        ("Central Mall Parking", 40, "Delhi", "110001", 40),
        ("Airport Premium Parking", 80, "Mumbai", "400099", 60),
        ("City Center Lot", 20, "Bangalore", "560001", 30),
    ]

    parking_spots_all = []

    for name, price, addr, pin, max_spots in lot_data:
        lot = ParkingLot(
            name=name,
            price_per_hour=price,
            address=addr,
            pincode=pin,
            max_spots=max_spots,
        )
        db.session.add(lot)
        db.session.flush()  # we need lot.id

        # auto-generate spots
        spots = [ParkingSpot(spot_number=i + 1, status="A", lot_id=lot.id) for i in range(max_spots)]

        parking_spots_all.extend(spots)
        db.session.add_all(spots)

    db.session.commit()
    print("✅ Parking lots + spots created.\n")

    # ----------------------------------------
    # RESERVATIONS (historical)
    # ----------------------------------------
    print("🔹 Generating reservation history...")

    now = datetime.now(timezone.utc)

    reservations = []

    for user in users:
        # each user makes 5–10 bookings over past 6 months
        for _ in range(random.randint(5, 10)):

            spot = random.choice(parking_spots_all)

            start = random_datetime(now - timedelta(days=180), now - timedelta(days=1))

            duration_hours = random.randint(1, 8)
            end = start + timedelta(hours=duration_hours)

            # final pricing (based on lot price)
            price = spot.parking_lot.price_per_hour
            total_cost = duration_hours * float(price)

            reservation = Reservation(
                user_id=user.id,
                spot_id=spot.id,
                parking_start=start,
                parking_end=end,
                price_at_booking=price,
                total_cost=total_cost,
                vehicle_number=fake.license_plate(),
                booking_date=start.date(),
                rating=random.randint(3, 5),
                remarks=random.choice(["Good", "Smooth", "Fast service", ""]),
            )

            reservations.append(reservation)

    db.session.add_all(reservations)
    db.session.commit()

    print("✅ Reservation history generated.\n")

    print("🎉 DATABASE SEEDING COMPLETE!")
