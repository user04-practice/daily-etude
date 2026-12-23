import pytest

from dailyetude import create_app
from dailyetude.models import Draft, Work, db

TEST_CONFIG = {
    "TESTING": True,
    "SQLALCHEMY_DATABASE_URI": "sqlite://",
    "WTF_CSRF_ENABLED": False,
}
DRAW_DATA = {"word_count": "1", "genre": ["time"], "length_mode": "140"}
SHARE_DATA = {"direction": "vertical", "ruled": "0", "author": ""}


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
    db.session.expire_all()
    return db.session.execute(
        db.select(model).order_by(model.id.desc())
    ).scalars().first()


def complete(client):
    client.post("/draw", data=DRAW_DATA)
    client.post(f"/drafts/{latest(Draft).id}/save", data={"body": "雨の匂いがした。"})
    return latest(Work)


def test_work_page_has_delete_button(app):
    alice = make_client(app, "alice")
    work = complete(alice)
    html = alice.get(f"/works/{work.id}").get_data(as_text=True)
    assert "この作品を削除する" in html


def test_delete_removes_work(app):
    alice = make_client(app, "alice")
    work = complete(alice)
    response = alice.post(f"/works/{work.id}/delete")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/works")
    assert latest(Work) is None


def test_delete_shared_work_makes_url_404(app):
    alice = make_client(app, "alice")
    work = complete(alice)
    alice.post(f"/works/{work.id}/share", data=SHARE_DATA)
    share_id = latest(Work).share_id
    alice.post(f"/works/{work.id}/delete")
    assert app.test_client().get(f"/s/{share_id}").status_code == 404


def test_other_user_cannot_delete(app):
    alice = make_client(app, "alice")
    work = complete(alice)
    bob = make_client(app, "bob")
    assert bob.post(f"/works/{work.id}/delete").status_code == 404
    assert latest(Work) is not None