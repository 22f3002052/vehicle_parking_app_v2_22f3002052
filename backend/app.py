from flask import Flask
from models import db, Admin

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///parking.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.secret_key = "secretkey"

db.init_app(app)


@app.route("/")
def home():
    return "Test Run"


with app.app_context():
    db.create_all()

    if not Admin.query.first():
        admin = Admin(username="admin", password="admin123")
        db.session.add(admin)
        db.session.commit()
        print("Default admin created: username=admin, password=admin123")
