from flask import Flask
from flask_security import datastore
from config import LocalDevelopmentConfig
from resources import auth_bp, api, api_bp


def create_app():
    app = Flask(__name__)
    # configurations
    app.config.from_object(LocalDevelopmentConfig)
    # connection between flask and flask-sqlalchemy
    from models import db, User, Role

    db.init_app(app)
    # flask security
    from flask_security.datastore import SQLAlchemyUserDatastore
    from extensions import security

    datastore = SQLAlchemyUserDatastore(db, User, Role)
    security.init_app(app, datastore=datastore)
    app.datastore = datastore

    # blueprint
    app.register_blueprint(auth_bp)
    app.register_blueprint(api_bp)

    # flask restful
    # api.init_app(app)

    with app.app_context():
        db.create_all()
    return app


app = create_app()

if __name__ == "__main__":
    app.run()
