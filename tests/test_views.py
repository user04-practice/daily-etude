import pytest

from dailyetude import create_app
from dailyetude.models import Draft, Work, db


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


def all_drafts():
    return db.session.execute(db.select(Draft)).scalars().all()


def test_index_shows_genres_and_length_modes(client):
    html = client.get("/").get_data(as_text=True)
    assert "時間" in html
    assert "1000字以内" in html


def test_index_lists_length_modes_from_longest_with_longest_checked(client):
    html = client.get("/").get_data(as_text=True)
    assert 'value="1000" checked' in html
    assert html.index('value="1000"') < html.index('value="800"')
    assert html.index('value="800"') < html.index('value="500"')
    assert html.index('value="500"') < html.index('value="140"')

def test_draw_one_word_makes_a_draft(client):
    response = client.post(
        "/draw", data={"word_count": "1", "genre": ["time"], "length_mode": "140"}
    )
    assert response.status_code == 302
    drafts = all_drafts()
    assert len(drafts) == 1
    assert drafts[0].genre1 == "time"
    assert drafts[0].word2 is None
    assert drafts[0].length_mode == 140


def test_draw_two_words_uses_two_selected_genres(client):
    client.post(
        "/draw",
        data={"word_count": "2", "genre": ["time", "food"], "length_mode": "500"},
    )
    draft = all_drafts()[0]
    assert {draft.genre1, draft.genre2} == {"time", "food"}


def test_draw_two_words_with_one_genre_is_rejected(client):
    response = client.post(
        "/draw", data={"word_count": "2", "genre": ["time"], "length_mode": "140"}
    )
    assert response.status_code == 400
    assert "2つ以上" in response.get_data(as_text=True)
    assert all_drafts() == []


def test_draw_with_unknown_length_mode_is_rejected(client):
    response = client.post(
        "/draw", data={"word_count": "1", "genre": ["time"], "length_mode": "100"}
    )
    assert response.status_code == 400
    assert all_drafts() == []


def test_write_page_shows_drawn_word(client):
    client.post(
        "/draw", data={"word_count": "1", "genre": ["time"], "length_mode": "140"}
    )
    draft = all_drafts()[0]
    html = client.get(f"/drafts/{draft.id}").get_data(as_text=True)
    assert draft.word1 in html
    assert "140字以内" in html


def test_write_page_for_missing_draft_is_404(client):
    assert client.get("/drafts/999").status_code == 404

def draw_and_get_draft(client):
    client.post(
        "/draw", data={"word_count": "1", "genre": ["time"], "length_mode": "140"}
    )
    return all_drafts()[0]

def all_works():
    return db.session.execute(db.select(Work)).scalars().all()

def test_save_makes_a_work_and_removes_the_draft(client):
    draft = draw_and_get_draft(client)
    response = client.post(f"/drafts/{draft.id}/save", data={"body": "あい\nう"})
    assert response.status_code == 302
    works = all_works()
    assert len(works) == 1
    assert works[0].char_count == 3
    assert works[0].body == "あい\nう"
    assert all_drafts() == []

def test_save_over_limit_is_rejected_and_keeps_text_in_draft(client):
    draft = draw_and_get_draft(client)
    body = "あ" * 141
    response = client.post(f"/drafts/{draft.id}/save", data={"body": body})
    assert response.status_code == 400
    assert "140字を超えている" in response.get_data(as_text=True)
    assert all_works() == []
    db.session.expire_all()
    assert all_drafts()[0].body == body

def test_save_empty_body_is_rejected(client):
    draft = draw_and_get_draft(client)
    response = client.post(f"/drafts/{draft.id}/save", data={"body": " \n\u3000"})
    assert response.status_code == 400
    assert all_works() == []

def test_save_turns_crlf_into_lf(client):
    draft = draw_and_get_draft(client)
    client.post(f"/drafts/{draft.id}/save", data={"body": "あ\r\nい"})
    assert all_works()[0].body == "あ\nい"

def test_works_page_lists_saved_work(client):
    draft = draw_and_get_draft(client)
    word = draft.word1
    client.post(f"/drafts/{draft.id}/save", data={"body": "ありがとう"})
    html = client.get("/works").get_data(as_text=True)
    assert word in html
    assert "5字" in html


def test_works_page_shows_topic_and_preview(client):
    draft = draw_and_get_draft(client)
    client.post(f"/drafts/{draft.id}/save", data={"body": "ありがとう\nまたね"})
    html = client.get("/works").get_data(as_text=True)
    assert f"《{draft.word1}》" in html
    assert "ありがとう またね" in html

def test_work_detail_shows_body(client):
    draft = draw_and_get_draft(client)
    client.post(f"/drafts/{draft.id}/save", data={"body": "ありがとう"})
    work = all_works()[0]
    html = client.get(f"/works/{work.id}").get_data(as_text=True)
    assert "ありがとう" in html


def test_write_page_offers_timer(client):
    draft = draw_and_get_draft(client)
    html = client.get(f"/drafts/{draft.id}").get_data(as_text=True)
    assert 'id="timer-minutes"' in html
    assert 'value="60"' in html


def test_write_page_has_topic_bar(client):
    client.post(
        "/draw",
        data={"word_count": "2", "genre": ["time", "food"], "length_mode": "500"},
    )
    draft = all_drafts()[0]
    html = client.get(f"/drafts/{draft.id}").get_data(as_text=True)
    assert 'class="topic-bar"' in html
    assert f"《{draft.word1}》《{draft.word2}》" in html
    assert 'id="bar-count"' in html
    assert "／《" not in html
