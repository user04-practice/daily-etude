import pytest

from dailyetude import create_app
from dailyetude.models import Draft, db

TEST_CONFIG = {
    "TESTING": True,
    "SQLALCHEMY_DATABASE_URI": "sqlite://",
    "WTF_CSRF_ENABLED": False,
}


@pytest.fixture
def app():
    app = create_app(TEST_CONFIG)
    with app.app_context():
        yield app


def make_client(app, username="alice"):
    client = app.test_client()
    client.post("/register", data={"username": username, "password": "password123"})
    return client


def draw(client, genres=("time",), word_count="1"):
    data = {"word_count": word_count, "genre": list(genres), "length_mode": "140"}
    return client.post("/draw", data=data)


def all_drafts():
    db.session.expire_all()
    return db.session.execute(db.select(Draft).order_by(Draft.id)).scalars().all()


def set_body(draft, body):
    draft.body = body
    db.session.commit()


def test_index_lists_drafts(app):
    client = make_client(app)
    draw(client)
    html = client.get("/").get_data(as_text=True)
    assert all_drafts()[0].word1 in html
    assert "続きを書く" in html


def test_sixth_draft_is_rejected(app):
    client = make_client(app)
    for _ in range(5):
        draw(client)
    assert draw(client).status_code == 400
    assert len(all_drafts()) == 5


def test_index_hides_form_with_5_drafts(app):
    client = make_client(app)
    for _ in range(5):
        draw(client)
    html = client.get("/").get_data(as_text=True)
    assert 'name="word_count"' not in html
    assert "1つ捨てて" in html


def test_discard_removes_draft(app):
    client = make_client(app)
    draw(client)
    response = client.post(f"/drafts/{all_drafts()[0].id}/discard")
    assert response.status_code == 302
    assert all_drafts() == []


def test_clear_keeps_topic_and_drawn_at(app):
    client = make_client(app)
    draw(client)
    draft = all_drafts()[0]
    word, drawn_at = draft.word1, draft.drawn_at
    set_body(draft, "あいう")
    client.post(f"/drafts/{draft.id}/clear")
    draft = all_drafts()[0]
    assert draft.body == ""
    assert draft.word1 == word
    assert draft.drawn_at == drawn_at


def test_redraw_keeps_selected_genre(app):
    client = make_client(app)
    draw(client, genres=["food"])
    response = client.post(f"/drafts/{all_drafts()[0].id}/redraw")
    assert response.status_code == 302
    drafts = all_drafts()
    assert len(drafts) == 1
    assert drafts[0].genre1 == "food"


def test_redraw_two_words_keeps_two_genres(app):
    client = make_client(app)
    draw(client, genres=["time", "food"], word_count="2")
    client.post(f"/drafts/{all_drafts()[0].id}/redraw")
    draft = all_drafts()[0]
    assert {draft.genre1, draft.genre2} == {"time", "food"}


def test_redraw_skips_removed_genre(app):
    client = make_client(app)
    draw(client, genres=["food"])
    draft = all_drafts()[0]
    draft.genre_choice = "food,everyday"
    db.session.commit()
    response = client.post(f"/drafts/{draft.id}/redraw")
    assert response.status_code == 302
    assert all_drafts()[0].genre1 == "food"


def test_write_page_shows_removed_genre_name(app):
    client = make_client(app)
    draw(client)
    draft = all_drafts()[0]
    draft.genre1 = "everyday"
    db.session.commit()
    html = client.get(f"/drafts/{draft.id}").get_data(as_text=True)
    assert "日用品" in html


def test_redraw_after_writing_is_rejected(app):
    client = make_client(app)
    draw(client)
    draft = all_drafts()[0]
    set_body(draft, "あ")
    response = client.post(f"/drafts/{draft.id}/redraw")
    assert response.status_code == 400


def test_other_user_cannot_discard(app):
    alice = make_client(app, "alice")
    draw(alice)
    bob = make_client(app, "bob")
    response = bob.post(f"/drafts/{all_drafts()[0].id}/discard")
    assert response.status_code == 404
    assert len(all_drafts()) == 1