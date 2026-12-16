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


def make_client(app, username):
    client = app.test_client()
    client.post("/register", data={"username": username, "password": "password123"})
    return client


def latest_draft():
    db.session.expire_all()
    return db.session.execute(
        db.select(Draft).order_by(Draft.id.desc())
    ).scalars().first()


def complete(client):
    client.post("/draw", data=DRAW_DATA)
    client.post(f"/drafts/{latest_draft().id}/save", data={"body": "あいう"})


def test_records_requires_login(app):
    response = app.test_client().get("/records")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_header_links_to_records(app):
    alice = make_client(app, "alice")
    html = alice.get("/").get_data(as_text=True)
    assert 'href="/records"' in html


def test_records_without_works(app):
    alice = make_client(app, "alice")
    html = alice.get("/records").get_data(as_text=True)
    assert "今の連続日数：0日／最長記録：0日" in html
    assert "140字：まだ作品がありません" in html


def test_records_after_completing_today(app):
    alice = make_client(app, "alice")
    complete(alice)
    html = alice.get("/records").get_data(as_text=True)
    assert "今の連続日数：1日／最長記録：1日" in html
    assert "書いた日" in html
    assert "140字：0.0分" in html


def test_records_shows_chosen_month(app):
    alice = make_client(app, "alice")
    html = alice.get("/records?year=2026&month=1").get_data(as_text=True)
    assert "2026年1月" in html
    assert "year=2025&amp;month=12" in html


def test_records_ignores_wrong_month(app):
    alice = make_client(app, "alice")
    assert alice.get("/records?year=2026&month=13").status_code == 200

    def test_records_marks_today(app):
        alice = make_client(app, "alice")
        html = alice.get("/records").get_data(as_text=True)
        assert '<td class="today">' in html
        assert '<span class="sr-only">今日</span>' in html