import random

from flask import Blueprint, redirect, render_template, request, url_for

from .domain.length import LENGTH_MODES
from .domain.topic import draw_one, draw_two, load_genres
from .models import Draft, db, ensure_guest_user

bp = Blueprint("main", __name__)

GENRES = load_genres()
GENRE_NAMES = {g["id"]: g["name"] for g in GENRES}
_rng = random.SystemRandom()


def render_index(error=None, status=200):
    html = render_template(
        "index.html", genres=GENRES, length_modes=LENGTH_MODES, error=error
    )
    return html, status


@bp.route("/")
def index():
    return render_index()


def draw_topic(form):
    word_count = form.get("word_count")
    genre_ids = form.getlist("genre")
    if word_count == "1":
        return draw_one(GENRES, _rng, genre_ids)
    if word_count == "2":
        return draw_two(GENRES, _rng, genre_ids)
    raise ValueError("単語の数を選んでください")


def parse_length_mode(value):
    if value is None or not value.isdigit() or int(value) not in LENGTH_MODES:
        raise ValueError("長さを選んでください")
    return int(value)


@bp.route("/draw", methods=["POST"])
def draw():
    try:
        length_mode = parse_length_mode(request.form.get("length_mode"))
        topic = draw_topic(request.form)
    except ValueError as e:
        return render_index(error=str(e), status=400)

    second = topic[1] if len(topic) == 2 else None
    draft = Draft(
        user_id=ensure_guest_user().id,
        word1=topic[0].word,
        genre1=topic[0].genre_id,
        word2=second.word if second else None,
        genre2=second.genre_id if second else None,
        length_mode=length_mode,
    )
    db.session.add(draft)
    db.session.commit()
    return redirect(url_for("main.write", draft_id=draft.id))


@bp.route("/drafts/<int:draft_id>")
def write(draft_id):
    draft = db.get_or_404(Draft, draft_id)
    return render_template("write.html", draft=draft, genre_names=GENRE_NAMES)