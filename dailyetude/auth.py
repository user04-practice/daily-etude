from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from .domain.account import normalize_username, validate_password, validate_username
from .models import Draft, User, Work, db

bp = Blueprint("auth", __name__)


def find_user(username):
    return db.session.execute(
        db.select(User).filter_by(username=username)
    ).scalar_one_or_none()


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.host == "dailyetude.pythonanywhere.com":
        return redirect(url_for("main.index"))
    if request.method == "GET":
        return render_template("register.html", error=None, username="")
    username = normalize_username(request.form.get("username", ""))
    password = request.form.get("password", "")
    error = validate_username(username) or validate_password(password)
    if error is None and find_user(username) is not None:
        error = "そのユーザー名はすでに使われています"
    if error is not None:
        return render_template("register.html", error=error, username=username), 400
    user = User(username=username)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    login_user(user)
    return redirect(url_for("main.index"))


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html", error=None, username="")
    username = normalize_username(request.form.get("username", ""))
    password = request.form.get("password", "")
    user = find_user(username)
    if user is None or not user.check_password(password):
        error = "ユーザー名かパスワードが違います"
        return render_template("login.html", error=error, username=username), 400
    login_user(user, remember=request.form.get("remember") == "on")
    return redirect(url_for("main.index"))


@bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return redirect(url_for("main.index"))


@bp.route("/account")
@login_required
def account():
    return render_template("account.html")


@bp.route("/account/delete", methods=["POST"])
@login_required
def delete_account():
    user_id = current_user.id
    logout_user()
    db.session.execute(db.delete(Draft).where(Draft.user_id == user_id))
    db.session.execute(db.delete(Work).where(Work.user_id == user_id))
    db.session.execute(db.delete(User).where(User.id == user_id))
    db.session.commit()
    flash("退会しました。アカウントと、すべての作品・下書きを消しました。")
    return redirect(url_for("main.index"))