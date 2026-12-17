import pytest

from dailyetude import create_app
from dailyetude.models import Draft, Work, db

TEST_CONFIG = {
    "TESTING": True,
    "SQLALCHEMY_DATABASE_URI": "sqlite://",
    "WTF_CSRF_ENABLED": False,
}
OPTIONS = {"direction": "vertical", "ruled": "1", "author": "alice"}
LONG_TEXT = "あいうえお。" * 160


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


def complete(client, length_mode="140", body="雨の匂いがした。"):
    draw_data = {"word_count": "1", "genre": ["time"], "length_mode": length_mode}
    client.post("/draw", data=draw_data)
    client.post(f"/drafts/{latest(Draft).id}/save", data={"body": body})
    return latest(Work)


def test_work_page_offers_download(app):
    alice = make_client(app, "alice")
    work = complete(alice)
    html = alice.get(f"/works/{work.id}").get_data(as_text=True)
    assert "画像を作る" in html


def test_short_work_has_one_button(app):
    alice = make_client(app, "alice")
    work = complete(alice)
    html = alice.post(f"/works/{work.id}/download", data=OPTIONS).get_data(as_text=True)
    assert "1枚目を保存" in html
    assert "data:image/png;base64," in html
    assert "2枚目を保存" not in html


def test_long_work_has_two_buttons(app):
    alice = make_client(app, "alice")
    work = complete(alice, "1000", LONG_TEXT)
    html = alice.post(f"/works/{work.id}/download", data=OPTIONS).get_data(as_text=True)
    assert "2枚目を保存" in html
    assert "3枚目を保存" not in html


def test_download_returns_png_file(app):
    alice = make_client(app, "alice")
    work = complete(alice)
    response = alice.post(f"/works/{work.id}/download/1", data=OPTIONS)
    assert response.status_code == 200
    assert response.headers["Content-Type"] == "image/png"
    assert "attachment" in response.headers["Content-Disposition"]
    assert response.data.startswith(b"\x89PNG")


def test_download_page_out_of_range_is_404(app):
    alice = make_client(app, "alice")
    work = complete(alice)
    assert alice.post(f"/works/{work.id}/download/2", data=OPTIONS).status_code == 404


def test_download_rejects_long_author(app):
    alice = make_client(app, "alice")
    work = complete(alice)
    data = {"direction": "horizontal", "ruled": "1", "author": "あ" * 11}
    assert alice.post(f"/works/{work.id}/download", data=data).status_code == 400


def test_other_user_cannot_download(app):
    alice = make_client(app, "alice")
    work = complete(alice)
    bob = make_client(app, "bob")
    assert bob.post(f"/works/{work.id}/download/1", data=OPTIONS).status_code == 404

def test_download_with_gothic_returns_png_file(app):
        alice = make_client(app, "alice")
        work = complete(alice)
        response = alice.post(f"/works/{work.id}/download/1", data={**OPTIONS, "font": "gothic"})
        assert response.status_code == 200
        assert response.headers["Content-Type"] == "image/png"