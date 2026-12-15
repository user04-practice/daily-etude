import os

from flask import Flask, render_template

from .models import db, ensure_guest_user


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///dailyetude.sqlite3"
    if test_config is not None:
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)
    db.init_app(app)
    with app.app_context():
        db.create_all()
        ensure_guest_user()

    @app.route("/")
    def index():
        return render_template("index.html")

    return app