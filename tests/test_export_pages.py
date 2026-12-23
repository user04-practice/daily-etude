import pytest

from dailyetude import create_app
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


def make_client(app, username):
    client = app.test_client()
    client.post("/register", data={"username": username, "password": "password123"})
    return client


def latest(model):
    db.session.expire_all()
    return db.session.execute(
        db.select(model).order_by(model.id.desc())
    ).scalars().first()


def complete(client, body):
    client.post("/draw", data=DRAW_DATA)
    client.post(f"/drafts/{latest(Draft).id}/save", data={"body": body})
    return latest(Work)


def test_work_list_links_to_export(app):
    alice = make_client(app, "alice")
    complete(alice, "雨の匂いがした。")
    html = alice.get("/works").get_data(as_text=True)
    assert "作品をテキストで書き出す" in html


def test_export_page_has_checkboxes(app):
    alice = make_client(app, "alice")
    work = complete(alice, "雨の匂いがした。")
    html = alice.get("/works/export").get_data(as_text=True)
    assert f'name="work_id" value="{work.id}"' in html
    assert "すべて選ぶ" in html


def test_export_downloads_selected_only(app):
    alice = make_client(app, "alice")
    first = complete(alice, "雨の匂いがした。")
    complete(alice, "風が鳴った。")
    response = alice.post("/works/export", data={"work_id": [str(first.id)]})
    text = response.data.decode("utf-8-sig")
    assert response.status_code == 200
    assert "attachment" in response.headers["Content-Disposition"]
    assert "雨の匂いがした。" in text
    assert "風が鳴った。" not in text


def test_export_without_selection_is_400(app):
    alice = make_client(app, "alice")
    complete(alice, "雨の匂いがした。")
    assert alice.post("/works/export").status_code == 400


def test_export_ignores_other_users_work(app):
    alice = make_client(app, "alice")
    work = complete(alice, "雨の匂いがした。")
    bob = make_client(app, "bob")
    response = bob.post("/works/export", data={"work_id": [str(work.id)]})
    assert response.status_code == 400