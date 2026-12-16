from datetime import UTC, date, datetime

from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from werkzeug.security import check_password_hash, generate_password_hash


class Base(DeclarativeBase):
    pass


db = SQLAlchemy(model_class=Base)


def utcnow():
    return datetime.now(UTC).replace(tzinfo=None)


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(default=utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class DailyTopic(db.Model):
    __tablename__ = "daily_topics"

    day: Mapped[date] = mapped_column(primary_key=True)
    word: Mapped[str]
    genre: Mapped[str]


class Draft(db.Model):
    __tablename__ = "drafts"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    daily_date: Mapped[date | None]
    word1: Mapped[str]
    genre1: Mapped[str]
    word2: Mapped[str | None]
    genre2: Mapped[str | None]
    genre_choice: Mapped[str | None]
    length_mode: Mapped[int]
    word_mode: Mapped[str] = mapped_column(default="free")
    rule: Mapped[str | None]
    body: Mapped[str] = mapped_column(default="")
    drawn_at: Mapped[datetime] = mapped_column(default=utcnow)
    saved_at: Mapped[datetime | None]


class Work(db.Model):
    __tablename__ = "works"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    word1: Mapped[str]
    genre1: Mapped[str]
    word2: Mapped[str | None]
    genre2: Mapped[str | None]
    length_mode: Mapped[int]
    word_mode: Mapped[str]
    rule: Mapped[str | None]
    body: Mapped[str]
    char_count: Mapped[int]
    is_daily: Mapped[bool] = mapped_column(default=False)
    daily_date: Mapped[date | None]
    drawn_at: Mapped[datetime]
    saved_at: Mapped[datetime] = mapped_column(default=utcnow)
    elapsed_seconds: Mapped[int]
    word_ok: Mapped[bool | None]
    rule_ok: Mapped[bool | None]
    share_id: Mapped[str | None] = mapped_column(unique=True)