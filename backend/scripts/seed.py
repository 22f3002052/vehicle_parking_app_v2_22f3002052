import uuid
import random
from datetime import datetime, timedelta, timezone

from faker import Faker
from flask_security.utils import hash_password

from models import db, User, Role, UserRoles, ParkingLot, ParkingSpot, Reservation
from app import app

fake = Faker()


def random_datetime(start, end):
    delta = end - start
    random_sec = random.randrange(int(delta.total_seconds()))
    return start + timedelta(seconds=random_sec)


with app.app_context():

    db.drop_all()
    db.create_all()

    role_admin = Role(name="admin", description="Administrator role")
    role_user = Role(name="user", description="Regular user role")

    db.session.add_all([role_admin, role_user])
    db.session.commit()

    admin = User(
        name="Admin",
        email="admin@gmail.com",
        password=hash_password("admin"),
        fs_uniquifier=str(uuid.uuid4()),
        active=True,
    )
    db.session.add(admin)
    db.session.commit()

    db.session.add(UserRoles(user_id=admin.id, role_id=role_admin.id))
    db.session.commit()

    users = []
    for _ in range(50):
        user = User(
            name=fake.name(),
            email=fake.unique.email(),
            password=hash_password("pass"),
            fs_uniquifier=str(uuid.uuid4()),
            active=True,
        )
        db.session.add(user)
        db.session.flush()

        db.session.add(UserRoles(user_id=user.id, role_id=role_user.id))
        users.append(user)

    db.session.commit()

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
        db.session.flush()

        spots = [ParkingSpot(spot_number=i + 1, status="A", lot_id=lot.id) for i in range(max_spots)]
        parking_spots_all.extend(spots)
        db.session.add_all(spots)

    db.session.commit()

    now = datetime.now(timezone.utc)
    reservations = []
    users_with_active = set()  # Track users with active reservations
    next_spot_index = 0  # Track next available spot for sequential allocation

    for user in users:
        # Determine if this user should have an active reservation
        should_have_active = random.random() < 0.1  # 10% of users have active reservation
        
        for _ in range(random.randint(5, 10)):
            # Find available spot for active reservations - SEQUENTIAL, not random
            if should_have_active and user.id not in users_with_active:
                # Find FIRST available spot (sequential allocation)
                available_spots = [s for s in parking_spots_all if s.status == "A"]
                if available_spots:
                    # Take the FIRST available spot, not random
                    spot = available_spots[0]
                    spot.status = "O"  # Mark as occupied
                    users_with_active.add(user.id)
                    
                    start = random_datetime(now - timedelta(days=7), now - timedelta(hours=1))
                    end = None
                    duration_minutes = None
                    total_cost = None
                    price = spot.parking_lot.price_per_hour
                    status = "active"
                    should_have_active = False  # Only one active per user
                else:
                    # No available spots, create completed
                    spot = random.choice(parking_spots_all)
                    duration_hours = random.randint(1, 8)
                    start = random_datetime(now - timedelta(days=180), now - timedelta(days=1))
                    end = start + timedelta(hours=duration_hours)
                    price = spot.parking_lot.price_per_hour
                    duration_minutes = duration_hours * 60
                    total_cost = duration_hours * float(price)
                    status = "completed"
            else:
                # Create completed reservation (can be any spot)
                spot = random.choice(parking_spots_all)
                duration_hours = random.randint(1, 8)
                start = random_datetime(now - timedelta(days=180), now - timedelta(days=1))
                end = start + timedelta(hours=duration_hours)
                price = spot.parking_lot.price_per_hour
                duration_minutes = duration_hours * 60
                total_cost = duration_hours * float(price)
                status = "completed"

            reservation = Reservation(
                user_id=user.id,
                spot_id=spot.id,
                parking_start=start,
                parking_end=end,
                duration_minutes=duration_minutes,
                price_at_booking=price,
                total_cost=total_cost,
                vehicle_number=fake.license_plate(),
                booking_date=start.date(),
                status=status,
                rating=random.randint(3, 5) if status == "completed" else None,
                remarks=random.choice(["Good", "Smooth", "Fast service", ""]) if status == "completed" else None,
            )

            reservations.append(reservation)

    db.session.add_all(reservations)
    db.session.commit()

    print(f"✅ Seeded database:")
    print(f"  - 1 Admin user (admin@gmail.com / admin)")
    print(f"  - 50 Regular users")
    print(f"  - 3 Parking lots with {sum([x[4] for x in lot_data])} spots")
    print(f"  - {len(reservations)} reservations")
    print(f"  - {len(users_with_active)} active reservations")
    print(f"  - Occupied spots are sequential (first-come-first-serve)")
