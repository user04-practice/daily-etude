from datetime import date

import pytest
from sqlalchemy.exc import IntegrityError

from dailyetude import create_app
from dailyetude.models import Draft, User, db, ensure_guest_user


@pytest.fixture
def app():
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite://"})
    with app.app_context():
        yield app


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


def test_guest_user_exists_after_app_starts(app):
    assert count_rows(User) == 1


def test_ensure_guest_user_does_not_make_a_second_guest(app):
    ensure_guest_user()
    assert count_rows(User) == 1


def test_user_can_have_many_drafts_without_daily_date(app):
    guest = ensure_guest_user()
    db.session.add_all([make_draft(guest), make_draft(guest)])
    db.session.commit()
    assert count_rows(Draft) == 2


def test_same_daily_date_twice_for_same_user_is_rejected(app):
    guest = ensure_guest_user()
    day = date(2026, 12, 15)
    db.session.add_all([make_draft(guest, day), make_draft(guest, day)])
    with pytest.raises(IntegrityError):
        db.session.commit()