import pytest

from dailyetude import create_app
from dailyetude.models import Draft, db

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


def make_client_with_draft(app, username="alice"):
    client = app.test_client()
    client.post("/register", data={"username": username, "password": "password123"})
    client.post("/draw", data=DRAW_DATA)
    return client


def latest_draft():
    db.session.expire_all()
    return db.session.execute(
        db.select(Draft).order_by(Draft.id.desc())
    ).scalars().first()


def autosave(client, body):
    return client.post(f"/drafts/{latest_draft().id}/autosave", data={"body": body})


def test_autosave_saves_body(app):
    client = make_client_with_draft(app)
    response = autosave(client, "あい う")
    assert response.status_code == 200
    assert response.get_json()["chars"] == 3
    draft = latest_draft()
    assert draft.body == "あい う"
    assert draft.saved_at is not None


def test_autosave_turns_crlf_into_lf(app):
    client = make_client_with_draft(app)
    autosave(client, "あ\r\nい")
    assert latest_draft().body == "あ\nい"


def test_autosave_keeps_text_over_limit(app):
    client = make_client_with_draft(app)
    response = autosave(client, "あ" * 141)
    assert response.status_code == 200
    assert latest_draft().body == "あ" * 141


def test_autosave_rejects_too_long_text(app):
    client = make_client_with_draft(app)
    response = autosave(client, "あ" * 10001)
    assert response.status_code == 400
    assert latest_draft().body == ""


def test_autosave_of_other_users_draft_is_404(app):
    make_client_with_draft(app, "alice")
    bob = app.test_client()
    bob.post("/register", data={"username": "bob", "password": "password123"})
    assert autosave(bob, "あいう").status_code == 404
    assert latest_draft().body == ""


def test_autosave_requires_login(app):
    response = app.test_client().post("/drafts/1/autosave", data={"body": "あいう"})
    assert response.status_code == 302