import pytest

from dailyetude import create_app
from dailyetude.models import Draft, db


@pytest.fixture
def app():
    app = create_app(
        {"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite://", "WTF_CSRF_ENABLED": False}
    )
    with app.app_context():
        yield app


@pytest.fixture
def client(app):
    client = app.test_client()
    client.post("/register", data={"username": "alice", "password": "password123"})
    return client


def draw(client, **extra):
    data = {"word_count": "1", "genre": ["time"], "length_mode": "140"}
    data.update(extra)
    return client.post("/draw", data=data)


def draw_with_banned_rule(client):
    return draw(client, word_mode="include", rule_choice="pick", rule="no_katakana")


def test_csrf_token_has_no_time_limit(app):
    assert app.config["WTF_CSRF_TIME_LIMIT"] is None


def test_write_page_discard_button_says_back_to_top(client):
    draw(client)
    draft = db.session.execute(db.select(Draft)).scalar_one()
    html = client.get(f"/drafts/{draft.id}").get_data(as_text=True)
    assert "下書きを捨てて、トップに戻る" in html


def test_rule_error_uses_same_words_as_choice(client):
    html = draw_with_banned_rule(client).get_data(as_text=True)
    assert "「必ず入れる」ときは、カタカナ禁止を選べません" in html


def test_missing_page_is_shown_in_japanese(client):
    response = client.get("/s/nothing")
    assert response.status_code == 404
    assert "ページが見つかりません" in response.get_data(as_text=True)


def test_draw_error_keeps_selections(client):
    html = draw_with_banned_rule(client).get_data(as_text=True)
    assert 'value="time" checked' in html
    assert 'value="food" checked' not in html
    assert 'value="140" checked' in html
    assert 'value="no_katakana" selected' in html


def test_page_has_its_own_title(client):
    html = client.get("/works").get_data(as_text=True)
    assert "<title>自分の作品｜Daily Etude</title>" in html