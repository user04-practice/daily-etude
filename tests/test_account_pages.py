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


def write_two(client):
    client.post("/draw", data=DRAW_DATA)
    draft_id = latest(Draft).id
    client.post(f"/drafts/{draft_id}/save", data={"body": "あいう"})
    client.post("/draw", data=DRAW_DATA)


def latest(model):
    db.session.expire_all()
    return db.session.execute(
        db.select(model).order_by(model.id.desc())
    ).scalars().first()


def count_rows(model):
    db.session.expire_all()
    return db.session.execute(db.select(db.func.count()).select_from(model)).scalar_one()


def test_privacy_page_is_open_without_login(app):
    response = app.test_client().get("/privacy")
    assert response.status_code == 200
    assert "管理人" in response.get_data(as_text=True)


def test_privacy_page_explains_sharing(app):
    html = app.test_client().get("/privacy").get_data(as_text=True)
    assert "ほかの人に見えるもの" in html
    assert "シェアをやめる" in html

def test_welcome_page_links_to_privacy(app):
    html = app.test_client().get("/").get_data(as_text=True)
    assert 'href="/privacy"' in html


def test_register_page_says_password_cannot_be_reissued(app):
    html = app.test_client().get("/register").get_data(as_text=True)
    assert "再発行できません" in html


def test_account_page_requires_login(app):
    response = app.test_client().get("/account")
    assert response.status_code == 302


def test_header_username_links_to_account(app):
    html = make_client(app, "alice").get("/").get_data(as_text=True)
    assert 'href="/account"' in html


def test_account_page_shows_privacy_link_and_delete(app):
    html = make_client(app, "alice").get("/account").get_data(as_text=True)
    assert 'href="/privacy"' in html
    assert "退会する" in html


def test_delete_removes_user_works_and_drafts(app):
    alice = make_client(app, "alice")
    write_two(alice)
    response = alice.post("/account/delete")
    assert response.status_code == 302
    assert count_rows(User) == 0
    assert count_rows(Work) == 0
    assert count_rows(Draft) == 0


def test_delete_logs_out(app):
    alice = make_client(app, "alice")
    alice.post("/account/delete")
    html = alice.get("/").get_data(as_text=True)
    assert "ログアウト" not in html
    assert "退会しました" in html


def test_delete_keeps_other_users_data(app):
    bob = make_client(app, "bob")
    write_two(bob)
    alice = make_client(app, "alice")
    write_two(alice)
    alice.post("/account/delete")
    assert count_rows(User) == 1
    assert count_rows(Work) == 1
    assert count_rows(Draft) == 1


def test_same_username_can_register_after_delete(app):
    make_client(app, "alice").post("/account/delete")
    make_client(app, "alice")
    assert count_rows(User) == 1


def test_delete_requires_login(app):
    response = app.test_client().post("/account/delete")
    assert response.status_code == 302