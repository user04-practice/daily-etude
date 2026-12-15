import pytest

from dailyetude import create_app
from dailyetude.models import Draft, db


@pytest.fixture
def app():
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite://"})
    with app.app_context():
        yield app


@pytest.fixture
def client(app):
    return app.test_client()


def all_drafts():
    return db.session.execute(db.select(Draft)).scalars().all()


def test_index_shows_genres_and_length_modes(client):
    html = client.get("/").get_data(as_text=True)
    assert "時間" in html
    assert "1000字以内" in html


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