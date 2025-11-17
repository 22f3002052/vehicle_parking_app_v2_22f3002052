from app import app
from models import db
from flask_security.datastore import SQLAlchemyUserDatastore
from flask_security.utils import hash_password

with app.app_context():
    db.drop_all()
    db.create_all()
    datastore: SQLAlchemyUserDatastore = app.datastore

    admin_role = datastore.find_or_create_role("admin", description="super user")
    user_role = datastore.find_or_create_role("user", description="normal user")

    if not datastore.find_user(email="admin@gmail.com"):
        datastore.create_user(email="admin@gmail.com", name="admin_1", password=hash_password("admin"))

    if not datastore.find_user(email="user@gmail.com"):
        datastore.create_user(email="user@gmail.com", name="user_1", password=hash_password("pass"))

    try:
        db.session.commit()
        print("Created Successfully")
    except:
        db.session.rollback()
        print("Error while creating")

    admin_1 = datastore.find_user(email="admin@gmail.com")
    user_1 = datastore.find_user(email="user@gmail.com")

    admin_role = datastore.find_role("admin")
    user_role = datastore.find_role("user")

    datastore.add_role_to_user(admin_1, admin_role)
    datastore.add_role_to_user(user_1, user_role)

    try:
        db.session.commit()
        print("Added roles")
    except:
        db.session.rollback()
        print("Error adding roles")
