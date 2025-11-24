from flask import Flask
from flask_security.datastore import SQLAlchemyUserDatastore
from flask_cors import CORS
from config import LocalDevelopmentConfig
from resources import auth_bp, api_bp, admin_bp
from models import db, User, Role
from extensions import security
from werkzeug.security import generate_password_hash
import uuid


def create_app():
    app = Flask(__name__)
    app.config.from_object(LocalDevelopmentConfig)

    # Initialize database
    db.init_app(app)

    # Enable CORS
    CORS(app, origins=["http://localhost:5173", "http://127.0.0.1:5173"])

    # Flask-Security
    datastore = SQLAlchemyUserDatastore(db, User, Role)
    security.init_app(app, datastore=datastore)
    app.datastore = datastore

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(api_bp)

    # Create tables and default admin
    with app.app_context():
        db.create_all()

        # Check if admin role exists
        admin_role = Role.query.filter_by(name="admin").first()
        if not admin_role:
            admin_role = Role(name="admin", description="Administrator")
            db.session.add(admin_role)
            db.session.commit()

        # Check if an admin user exists
        admin_user = User.query.filter_by(email="admin@gmail.com").first()
        if not admin_user:
            admin_user = User(
                name="Admin",
                email="admin@gmail.com",
                password=generate_password_hash("admin"),
                fs_uniquifier=str(uuid.uuid4()),
                active=True,
            )
            admin_user.roles.append(admin_role)
            db.session.add(admin_user)
            db.session.commit()
            print("Default admin created: admin@gmail.com / admin")
        else:
            print("Admin already exists")

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
