import pytest

from dailyetude import create_app
from dailyetude.models import Draft, Work, db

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


@pytest.fixture
def client(app):
    client = app.test_client()
    client.post("/register", data={"username": "alice", "password": "password123"})
    return client


def draw(client, **extra):
    data = {"word_count": "1", "genre": ["time"], "length_mode": "140"}
    data.update(extra)
    return client.post("/draw", data=data)


def latest(model):
    db.session.expire_all()
    return db.session.execute(
        db.select(model).order_by(model.id.desc())
    ).scalars().first()


def draw_with_word(client, word, **extra):
    draw(client, **extra)
    draft = latest(Draft)
    draft.word1 = word
    db.session.commit()
    return draft.id


def test_draw_saves_word_mode_and_picked_rule(client):
    draw(client, word_mode="exclude", rule_choice="pick", rule="short_sentences")
    draft = latest(Draft)
    assert draft.word_mode == "exclude"
    assert draft.rule == "short_sentences"


def test_draw_without_rule_saves_none(client):
    draw(client, word_mode="free", rule_choice="none")
    assert latest(Draft).rule is None


def test_include_with_no_katakana_is_rejected(client):
    response = draw(client, word_mode="include", rule_choice="pick", rule="no_katakana")
    assert response.status_code == 400
    assert latest(Draft) is None


def test_unknown_word_mode_is_rejected(client):
    assert draw(client, word_mode="maybe").status_code == 400


def test_unknown_rule_is_rejected(client):
    assert draw(client, rule_choice="pick", rule="no_kanji").status_code == 400


def test_random_rule_with_include_never_gives_no_katakana(client):
    for _ in range(20):
        draw(client, word_mode="include", rule_choice="random")
        draft = latest(Draft)
        assert draft.rule not in (None, "no_katakana")
        client.post(f"/drafts/{draft.id}/discard")


def test_write_page_shows_rule_name(client):
    draw(client, rule_choice="pick", rule="no_symbols")
    html = client.get(f"/drafts/{latest(Draft).id}").get_data(as_text=True)
    assert "記号禁止" in html


def test_save_with_issues_keeps_results(client):
    draft_id = draw_with_word(
        client, "雨", word_mode="include", rule_choice="pick", rule="need_dialogue"
    )
    response = client.post(f"/drafts/{draft_id}/save", data={"body": "晴れた。"})
    assert response.status_code == 302
    work = latest(Work)
    assert work.word_ok is False
    assert work.rule_ok is False


def test_save_without_conditions_has_no_results(client):
    draft_id = draw_with_word(client, "雨", word_mode="free", rule_choice="none")
    client.post(f"/drafts/{draft_id}/save", data={"body": "晴れた。"})
    work = latest(Work)
    assert work.word_ok is None
    assert work.rule_ok is None


def test_save_accepts_reading_of_word(client):
    draft_id = draw_with_word(client, "林檎", word_mode="include")
    client.post(f"/drafts/{draft_id}/save", data={"body": "りんごを買った。"})
    assert latest(Work).word_ok is True


def test_work_page_marks_issues(client):
    draft_id = draw_with_word(client, "雨", word_mode="exclude")
    client.post(f"/drafts/{draft_id}/save", data={"body": "雨の日。"})
    html = client.get(f"/works/{latest(Work).id}").get_data(as_text=True)
    assert '<mark class="violation">雨</mark>' in html
    assert "1か所に入っています" in html


def test_work_page_without_issues_has_no_marks(client):
    draft_id = draw_with_word(client, "雨", word_mode="include")
    client.post(f"/drafts/{draft_id}/save", data={"body": "雨の日。"})
    html = client.get(f"/works/{latest(Work).id}").get_data(as_text=True)
    assert "<mark" not in html
    assert "条件をすべて守れています" in html