import pytest

from dailyetude import create_app
from dailyetude.models import Draft, Work, db

TEST_CONFIG = {
    "TESTING": True,
    "SQLALCHEMY_DATABASE_URI": "sqlite://",
    "WTF_CSRF_ENABLED": False,
}
DRAW_DATA = {"word_count": "1", "genre": ["time"], "length_mode": "140"}
SHARE_DATA = {"direction": "vertical", "ruled": "0", "author": " bob "}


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


def test_work_page_offers_share_with_username(app):
    alice = make_client(app, "alice")
    work = complete(alice)
    html = alice.get(f"/works/{work.id}").get_data(as_text=True)
    assert "シェアする" in html
    assert 'value="alice"' in html


def test_share_saves_options(app):
    alice = make_client(app, "alice")
    work = complete(alice)
    response = alice.post(f"/works/{work.id}/share", data=SHARE_DATA)
    assert response.status_code == 302
    work = latest(Work)
    assert work.share_id is not None
    assert work.share_vertical is True
    assert work.share_ruled is False
    assert work.share_author == "bob"


def test_share_rejects_long_author(app):
    alice = make_client(app, "alice")
    work = complete(alice)
    data = {"direction": "horizontal", "ruled": "1", "author": "あ" * 11}
    assert alice.post(f"/works/{work.id}/share", data=data).status_code == 400
    assert latest(Work).share_id is None


def test_share_rejects_unknown_direction(app):
    alice = make_client(app, "alice")
    work = complete(alice)
    data = {"direction": "diagonal", "ruled": "1", "author": ""}
    assert alice.post(f"/works/{work.id}/share", data=data).status_code == 400
    assert latest(Work).share_id is None


def test_work_page_shows_url_when_shared(app):
    alice = make_client(app, "alice")
    work = complete(alice)
    alice.post(f"/works/{work.id}/share", data=SHARE_DATA)
    share_id = latest(Work).share_id
    html = alice.get(f"/works/{work.id}").get_data(as_text=True)
    assert f"/s/{share_id}" in html
    assert "シェアをやめる" in html


def test_shared_page_shows_image_without_login(app):
    alice = make_client(app, "alice")
    work = complete(alice)
    alice.post(f"/works/{work.id}/share", data=SHARE_DATA)
    share_id = latest(Work).share_id
    response = app.test_client().get(f"/s/{share_id}")
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "data:image/png;base64," in html
    assert 'aria-label="雨の匂いがした。"' in html
    assert 'content="noindex"' in html
    assert response.headers["X-Robots-Tag"] == "noindex"


def test_unknown_share_id_is_404(app):
    assert app.test_client().get("/s/nothing").status_code == 404


def test_unshare_makes_url_404(app):
    alice = make_client(app, "alice")
    work = complete(alice)
    alice.post(f"/works/{work.id}/share", data=SHARE_DATA)
    share_id = latest(Work).share_id
    assert alice.post(f"/works/{work.id}/unshare").status_code == 302
    assert app.test_client().get(f"/s/{share_id}").status_code == 404
    work = latest(Work)
    assert work.share_id is None
    assert work.share_author is None


def test_share_again_gives_new_id(app):
    alice = make_client(app, "alice")
    work = complete(alice)
    alice.post(f"/works/{work.id}/share", data=SHARE_DATA)
    first = latest(Work).share_id
    alice.post(f"/works/{work.id}/unshare")
    alice.post(f"/works/{work.id}/share", data=SHARE_DATA)
    assert latest(Work).share_id != first


def test_other_user_cannot_share(app):
    alice = make_client(app, "alice")
    work = complete(alice)
    bob = make_client(app, "bob")
    assert bob.post(f"/works/{work.id}/share", data=SHARE_DATA).status_code == 404
    assert latest(Work).share_id is None

def test_share_saves_gothic_font(app):
        alice = make_client(app, "alice")
        work = complete(alice)
        alice.post(f"/works/{work.id}/share", data={**SHARE_DATA, "font": "gothic"})
        work = latest(Work)
        assert work.share_font == "gothic"
        assert app.test_client().get(f"/s/{work.share_id}").status_code == 200

def test_share_rejects_unknown_font(app):
        alice = make_client(app, "alice")
        work = complete(alice)
        data = {**SHARE_DATA, "font": "pop"}
        assert alice.post(f"/works/{work.id}/share", data=data).status_code == 400


def test_work_page_has_copy_button_when_shared(app):
    alice = make_client(app, "alice")
    work = complete(alice)
    alice.post(f"/works/{work.id}/share", data=SHARE_DATA)
    html = alice.get(f"/works/{work.id}").get_data(as_text=True)
    assert "URLをコピー" in html