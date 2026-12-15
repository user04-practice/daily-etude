from datetime import date

import pytest
from sqlalchemy.exc import IntegrityError

from dailyetude import create_app
from dailyetude.models import Draft, User, db


@pytest.fixture
def app():
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite://"})
    with app.app_context():
        yield app


def make_user(username):
    user = User(username=username)
    user.set_password("password123")
    db.session.add(user)
    db.session.commit()
    return user


def count_rows(model):
    return db.session.execute(db.select(db.func.count()).select_from(model)).scalar_one()


def make_draft(user, daily_date=None):
    return Draft(
        user_id=user.id,
        daily_date=daily_date,
        word1="深夜",
        genre1="time",
        length_mode=140,
    )


def test_no_users_after_app_starts(app):
    assert count_rows(User) == 0


def test_user_can_have_many_drafts_without_daily_date(app):
    alice = make_user("alice")
    db.session.add_all([make_draft(alice), make_draft(alice)])
    db.session.commit()
    assert count_rows(Draft) == 2


def test_same_daily_date_twice_for_same_user_is_rejected(app):
    alice = make_user("alice")
    day = date(2026, 12, 15)
    db.session.add_all([make_draft(alice, day), make_draft(alice, day)])
    with pytest.raises(IntegrityError):
        db.session.commit()


def test_different_users_can_have_same_daily_date(app):
    alice = make_user("alice")
    bob = make_user("bob")
    day = date(2026, 12, 15)
    db.session.add_all([make_draft(alice, day), make_draft(bob, day)])
    db.session.commit()
    assert count_rows(Draft) == 2