from flask import Flask
from flask_security.datastore import SQLAlchemyUserDatastore
from flask_cors import CORS
from flask_security.utils import hash_password
from config import LocalDevelopmentConfig
from resources import auth_bp, api_bp
from models import db, User, Role
from extensions import security, cache
import uuid
from worker.celery_factory import celery_init_app
import worker.tasks # Register tasks
import flask_excel as excel


def create_app():
    app = Flask(__name__)
    app.config.from_object(LocalDevelopmentConfig)

    db.init_app(app)

    cache.init_app(app)
    
    excel.init_excel(app)

    CORS(app, origins=["http://localhost:5173", "http://127.0.0.1:5173"])

    datastore = SQLAlchemyUserDatastore(db, User, Role)
    security.init_app(app, datastore=datastore)
    app.datastore = datastore

    app.register_blueprint(auth_bp)
    app.register_blueprint(api_bp)

    with app.app_context():
        db.create_all()

        admin_role = Role.query.filter_by(name="admin").first()
        if not admin_role:
            admin_role = Role(name="admin", description="Administrator")
            db.session.add(admin_role)
            db.session.commit()

        user_role = Role.query.filter_by(name="user").first()
        if not user_role:
            user_role = Role(name="user", description="Regular User")
            db.session.add(user_role)
            db.session.commit()

        admin_user = User.query.filter_by(email="admin@gmail.com").first()
        if not admin_user:
            admin_user = User(
                name="Admin",
                email="admin@gmail.com",
                password=hash_password("admin"),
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
celery_app = celery_init_app(app)

from celery.schedules import crontab
from worker.tasks import daily_reminders, monthly_report

@celery_app.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):
    sender.add_periodic_task(
        crontab(hour=18, minute=0),
        daily_reminders.s(),
        name='daily reminder'
    )
    
    sender.add_periodic_task(
        crontab(day_of_month=1, hour=10, minute=0),
        monthly_report.s(),
        name='monthly report'
    )

    # Test tasks running every 10s
    sender.add_periodic_task(10.0, daily_reminders.s(), name='test daily reminder')
    sender.add_periodic_task(10.0, monthly_report.s(), name='test monthly report')

if __name__ == "__main__":
    app.run(debug=True)
