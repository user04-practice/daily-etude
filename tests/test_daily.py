from datetime import timedelta

import pytest

from dailyetude import create_app
from dailyetude.domain.length import LENGTH_MODES
from dailyetude.domain.timeutil import jst_date
from dailyetude.models import DailyTopic, Draft, Work, db, utcnow

TEST_CONFIG = {
    "TESTING": True,
    "SQLALCHEMY_DATABASE_URI": "sqlite://",
    "WTF_CSRF_ENABLED": False,
}
CONDITIONS = {"length_mode": "140", "word_mode": "free", "rule_choice": "none"}
DRAW_DATA = {"word_count": "1", "genre": ["time"], **CONDITIONS}


@pytest.fixture
def app():
    app = create_app(TEST_CONFIG)
    with app.app_context():
        yield app


def make_client(app, username="alice"):
    client = app.test_client()
    client.post("/register", data={"username": username, "password": "password123"})
    return client


def today():
    return jst_date(utcnow())


def all_rows(model):
    db.session.expire_all()
    return db.session.execute(db.select(model).order_by(model.id)).scalars().all()


def daily_topic():
    db.session.expire_all()
    return db.session.get(DailyTopic, today())


def test_daily_topic_is_same_for_everyone(app):
    alice_html = make_client(app, "alice").get("/").get_data(as_text=True)
    bob_html = make_client(app, "bob").get("/").get_data(as_text=True)
    word = daily_topic().word
    assert word in alice_html
    assert word in bob_html


def test_daily_topic_is_saved_once_a_day(app):
    client = make_client(app)
    client.get("/")
    client.get("/")
    count = db.session.execute(db.select(db.func.count()).select_from(DailyTopic))
    assert count.scalar_one() == 1


def test_daily_makes_draft_with_todays_topic(app):
    client = make_client(app)
    response = client.post("/daily", data=CONDITIONS)
    assert response.status_code == 302
    draft = all_rows(Draft)[0]
    assert draft.daily_date == today()
    assert draft.word1 == daily_topic().word


def test_many_daily_drafts_on_same_day(app):
    client = make_client(app)
    client.post("/daily", data=CONDITIONS)
    client.post("/daily", data=CONDITIONS)
    assert len(all_rows(Draft)) == 2


def test_daily_drafts_count_toward_limit(app):
    client = make_client(app)
    for _ in range(5):
        client.post("/daily", data=CONDITIONS)
    assert client.post("/draw", data=DRAW_DATA).status_code == 400
    assert client.post("/daily", data=CONDITIONS).status_code == 400


def test_daily_draft_cannot_be_redrawn(app):
    client = make_client(app)
    client.post("/daily", data=CONDITIONS)
    draft = all_rows(Draft)[0]
    response = client.post(f"/drafts/{draft.id}/redraw")
    assert response.status_code == 400
    assert all_rows(Draft)[0].word1 == daily_topic().word


def test_index_shows_date_of_daily_draft(app):
    client = make_client(app)
    client.post("/daily", data=CONDITIONS)
    html = client.get("/").get_data(as_text=True)
    assert today().strftime("%m/%d") + "お題：" in html


def test_daily_completed_today_is_daily_work(app):
    client = make_client(app)
    client.post("/daily", data=CONDITIONS)
    client.post(f"/drafts/{all_rows(Draft)[0].id}/save", data={"body": "あいう"})
    work = all_rows(Work)[0]
    assert work.is_daily is True
    assert work.daily_date == today()


def test_daily_completed_next_day_is_own_topic(app):
    client = make_client(app)
    client.post("/daily", data=CONDITIONS)
    draft = all_rows(Draft)[0]
    draft.daily_date = today() - timedelta(days=1)
    db.session.commit()
    client.post(f"/drafts/{draft.id}/save", data={"body": "あいう"})
    work = all_rows(Work)[0]
    assert work.is_daily is False
    assert work.daily_date is None


def test_again_from_daily_work_keeps_date(app):
    client = make_client(app)
    client.post("/daily", data=CONDITIONS)
    client.post(f"/drafts/{all_rows(Draft)[0].id}/save", data={"body": "あいう"})
    client.post(f"/works/{all_rows(Work)[0].id}/again")
    assert all_rows(Draft)[0].daily_date == today()


def test_daily_requires_login(app):
    response = app.test_client().post("/daily", data=CONDITIONS)
    assert response.status_code == 302

def test_daily_uses_fixed_conditions(app):
    client = make_client(app)
    data = {"length_mode": "1000", "word_mode": "include", "rule_choice": "pick", "rule": "no_symbols"}
    client.post("/daily", data=data)
    draft = all_rows(Draft)[0]
    assert draft.length_mode == daily_topic().length_mode
    assert draft.word_mode == "free"
    assert draft.rule is None


def test_daily_topic_has_length_mode(app):
    html = make_client(app).get("/").get_data(as_text=True)
    length_mode = daily_topic().length_mode
    assert length_mode in LENGTH_MODES
    assert f"{length_mode}字以内" in html