import os

from flask import Flask
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect

from .auth import bp as auth_bp
from .models import User, db
from .views import bp

DEV_ENCRYPTION_KEY = "ZGFpbHktZXR1ZGUtZGV2ZWxvcG1lbnQtb25seS1rZXk="

login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message = "ログインしてください"
csrf = CSRFProtect()


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///dailyetude.sqlite3"
    app.config["SECRET_KEY"] = os.environ.get("DAILYETUDE_SECRET_KEY", "dev")
    app.config["ENCRYPTION_KEY"] = os.environ.get(
        "DAILYETUDE_ENCRYPTION_KEY", DEV_ENCRYPTION_KEY
    )
    if test_config is not None:
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    with app.app_context():
        db.create_all()

    app.register_blueprint(bp)
    app.register_blueprint(auth_bp)

    return app