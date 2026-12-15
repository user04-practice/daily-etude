import pytest

from dailyetude import create_app
from dailyetude.models import Draft, User, Work, db

TEST_CONFIG = {
    "TESTING": True,
    "SQLALCHEMY_DATABASE_URI": "sqlite://",
    "WTF_CSRF_ENABLED": False,
}
DRAW_DATA = {"word_count": "1", "genre": ["time"], "length_mode": "140"}


@pytest.fixture
def app():
    app = create_app(TEST_CONFIG)
    with app.app_context():
        yield app


def make_client(app, username):
    client = app.test_client()
    client.post("/register", data={"username": username, "password": "password123"})
    return client


def latest(model):
    return db.session.execute(
        db.select(model).order_by(model.id.desc())
    ).scalars().first()


def find_user(username):
    return db.session.execute(
        db.select(User).filter_by(username=username)
    ).scalar_one()


def test_index_for_anonymous_shows_welcome(app):
    html = app.test_client().get("/").get_data(as_text=True)
    assert "新規登録" in html
    assert 'name="word_count"' not in html


def test_draw_requires_login(app):
    response = app.test_client().post("/draw", data=DRAW_DATA)
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_works_requires_login(app):
    response = app.test_client().get("/works")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_draft_belongs_to_logged_in_user(app):
    alice = make_client(app, "alice")
    alice.post("/draw", data=DRAW_DATA)
    assert latest(Draft).user_id == find_user("alice").id


def test_other_users_draft_is_404(app):
    alice = make_client(app, "alice")
    alice.post("/draw", data=DRAW_DATA)
    draft_id = latest(Draft).id
    bob = make_client(app, "bob")
    assert bob.get(f"/drafts/{draft_id}").status_code == 404
    response = bob.post(f"/drafts/{draft_id}/save", data={"body": "あいう"})
    assert response.status_code == 404


def test_other_users_work_is_404_and_not_listed(app):
    alice = make_client(app, "alice")
    alice.post("/draw", data=DRAW_DATA)
    alice.post(f"/drafts/{latest(Draft).id}/save", data={"body": "あいう"})
    work_id = latest(Work).id
    bob = make_client(app, "bob")
    assert bob.get(f"/works/{work_id}").status_code == 404
    assert f"/works/{work_id}" not in bob.get("/works").get_data(as_text=True)