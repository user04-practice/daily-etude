import os

from flask import Flask, render_template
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


def page_not_found(error):
    return render_template(
        "error.html",
        heading="ページが見つかりません",
        message="URLが違うか、削除されたか、シェアが終わったページです。",
    ), 404


def bad_request(error):
    return render_template(
        "error.html",
        heading="操作できませんでした",
        message="前の画面に戻り、本文がある場合はコピーしてから、ページを読み込み直してください。",
    ), 400


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///dailyetude.sqlite3"
    app.config["SECRET_KEY"] = os.environ.get("DAILYETUDE_SECRET_KEY", "dev")
    app.config["ENCRYPTION_KEY"] = os.environ.get(
        "DAILYETUDE_ENCRYPTION_KEY", DEV_ENCRYPTION_KEY
    )
    app.config["WTF_CSRF_TIME_LIMIT"] = None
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
    app.register_error_handler(404, page_not_found)
    app.register_error_handler(400, bad_request)

    return app