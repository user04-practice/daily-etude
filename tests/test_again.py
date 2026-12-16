import pytest

from dailyetude import create_app
from dailyetude.models import Draft, Work, db

TEST_CONFIG = {
    "TESTING": True,
    "SQLALCHEMY_DATABASE_URI": "sqlite://",
    "WTF_CSRF_ENABLED": False,
}
DRAW_DATA = {
    "word_count": "1",
    "genre": ["time"],
    "length_mode": "500",
    "word_mode": "exclude",
    "rule_choice": "pick",
    "rule": "no_symbols",
}


@pytest.fixture
def app():
    app = create_app(TEST_CONFIG)
    with app.app_context():
        yield app


@pytest.fixture
def client(app):
    client = app.test_client()
    client.post("/register", data={"username": "alice", "password": "password123"})
    return client


def latest(model):
    db.session.expire_all()
    return db.session.execute(
        db.select(model).order_by(model.id.desc())
    ).scalars().first()


def complete(client, body="あいう"):
    client.post("/draw", data=DRAW_DATA)
    response = client.post(f"/drafts/{latest(Draft).id}/save", data={"body": body})
    return response, latest(Work)


def test_complete_goes_to_work_page(client):
    response, work = complete(client)
    assert response.headers["Location"].endswith(f"/works/{work.id}")


def test_latest_work_offers_again(client):
    _, work = complete(client)
    html = client.get(f"/works/{work.id}").get_data(as_text=True)
    assert "同じお題でもう一度書く" in html


def test_older_work_does_not_offer_again(client):
    _, older = complete(client)
    complete(client)
    html = client.get(f"/works/{older.id}").get_data(as_text=True)
    assert "同じお題でもう一度書く" not in html


def test_again_makes_draft_with_same_topic_and_conditions(client):
    _, work = complete(client)
    response = client.post(f"/works/{work.id}/again")
    assert response.status_code == 302
    draft = latest(Draft)
    assert draft.word1 == work.word1
    assert draft.length_mode == 500
    assert draft.word_mode == "exclude"
    assert draft.rule == "no_symbols"
    assert draft.body == ""


def test_again_on_older_work_is_rejected(client):
    _, older = complete(client)
    complete(client)
    assert client.post(f"/works/{older.id}/again").status_code == 400
    assert latest(Draft) is None


def test_again_with_5_drafts_is_rejected(client):
    _, work = complete(client)
    for _ in range(5):
        client.post("/draw", data=DRAW_DATA)
    assert client.post(f"/works/{work.id}/again").status_code == 400


def test_again_on_other_users_work_is_404(app, client):
    _, work = complete(client)
    bob = app.test_client()
    bob.post("/register", data={"username": "bob", "password": "password123"})
    assert bob.post(f"/works/{work.id}/again").status_code == 404