import pytest
from cryptography.fernet import Fernet

from dailyetude import create_app
from dailyetude.domain.cipher import TextCipher
from dailyetude.models import Draft, Work, db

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


def raw_body(table):
    return db.session.execute(db.text(f"SELECT body FROM {table}")).scalars().first()


def test_draft_body_is_stored_encrypted(client):
    client.post("/draw", data=DRAW_DATA)
    client.post(f"/drafts/{latest(Draft).id}/autosave", data={"body": "ひみつの下書き"})
    assert "ひみつ" not in raw_body("drafts")
    assert latest(Draft).body == "ひみつの下書き"


def test_work_body_is_stored_encrypted(client):
    client.post("/draw", data=DRAW_DATA)
    client.post(f"/drafts/{latest(Draft).id}/save", data={"body": "ひみつの作品"})
    assert "ひみつ" not in raw_body("works")
    assert latest(Work).body == "ひみつの作品"


def test_work_page_shows_decrypted_body(client):
    client.post("/draw", data=DRAW_DATA)
    client.post(f"/drafts/{latest(Draft).id}/save", data={"body": "ひみつの作品"})
    html = client.get(f"/works/{latest(Work).id}").get_data(as_text=True)
    assert "ひみつの作品" in html


def test_encryption_key_comes_from_config():
    key = Fernet.generate_key().decode()
    app = create_app({**TEST_CONFIG, "ENCRYPTION_KEY": key})
    with app.app_context():
        client = app.test_client()
        client.post("/register", data={"username": "alice", "password": "password123"})
        client.post("/draw", data=DRAW_DATA)
        client.post(f"/drafts/{latest(Draft).id}/autosave", data={"body": "鍵の確認"})
        assert TextCipher(key).decrypt(raw_body("drafts")) == "鍵の確認"