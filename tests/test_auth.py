import pytest

from dailyetude import create_app
from dailyetude.models import User, db

TEST_CONFIG = {
    "TESTING": True,
    "SQLALCHEMY_DATABASE_URI": "sqlite://",
    "WTF_CSRF_ENABLED": False,
}


@pytest.fixture
def app():
    app = create_app(TEST_CONFIG)
    with app.app_context():
        yield app


@pytest.fixture
def client(app):
    return app.test_client()


def register(client, username="alice", password="password123"):
    return client.post("/register", data={"username": username, "password": password})


def login(client, username="alice", password="password123"):
    return client.post("/login", data={"username": username, "password": password})


def find_user(username):
    return db.session.execute(
        db.select(User).filter_by(username=username)
    ).scalar_one_or_none()


def test_register_saves_hashed_password(client):
    response = register(client)
    assert response.status_code == 302
    user = find_user("alice")
    assert user is not None
    assert user.password_hash != "password123"
    assert user.check_password("password123")


def test_register_lowers_username(client):
    register(client, username="Alice")
    assert find_user("alice") is not None


def test_register_with_short_password_is_rejected(client):
    response = register(client, password="short")
    assert response.status_code == 400
    assert find_user("alice") is None


def test_register_with_used_username_is_rejected(client):
    register(client)
    client.post("/logout")
    response = register(client, password="another123")
    assert response.status_code == 400
    assert "すでに使われています" in response.get_data(as_text=True)


def test_register_logs_in(client):
    register(client)
    html = client.get("/").get_data(as_text=True)
    assert "alice" in html
    assert "ログアウト" in html


def test_login_with_right_password(client):
    register(client)
    client.post("/logout")
    response = login(client)
    assert response.status_code == 302
    assert "ログアウト" in client.get("/").get_data(as_text=True)


def test_login_with_wrong_password_is_rejected(client):
    register(client)
    client.post("/logout")
    response = login(client, password="wrongpass1")
    assert response.status_code == 400
    assert "ログアウト" not in client.get("/").get_data(as_text=True)


def test_guest_cannot_log_in(client):
    response = login(client, username="guest", password="anything1")
    assert response.status_code == 400


def test_logout_logs_out(client):
    register(client)
    client.post("/logout")
    assert "ログアウト" not in client.get("/").get_data(as_text=True)


def test_post_without_csrf_token_is_rejected():
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite://"})
    response = app.test_client().post(
        "/register", data={"username": "alice", "password": "password123"}
    )
    assert response.status_code == 400