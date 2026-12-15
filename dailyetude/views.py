import random

from flask import Blueprint, abort, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from .domain.length import LENGTH_MODES, count_chars, is_within_limit
from .domain.timeutil import elapsed_seconds, to_jst
from .domain.topic import draw_one, draw_two, load_genres
from .models import Draft, Work, db, utcnow

bp = Blueprint("main", __name__)

GENRES = load_genres()
GENRE_NAMES = {g["id"]: g["name"] for g in GENRES}
_rng = random.SystemRandom()


@bp.app_template_filter("jst")
def format_jst(value):
    return to_jst(value).strftime("%Y-%m-%d %H:%M")


def get_own(model, item_id):
    item = db.get_or_404(model, item_id)
    if item.user_id != current_user.id:
        abort(404)
    return item


def render_index(error=None, status=200):
    html = render_template(
        "index.html", genres=GENRES, length_modes=LENGTH_MODES, error=error
    )
    return html, status


@bp.route("/")
def index():
    if not current_user.is_authenticated:
        return render_template("welcome.html")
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
@login_required
def draw():
    try:
        length_mode = parse_length_mode(request.form.get("length_mode"))
        topic = draw_topic(request.form)
    except ValueError as e:
        return render_index(error=str(e), status=400)

    second = topic[1] if len(topic) == 2 else None
    draft = Draft(
        user_id=current_user.id,
        word1=topic[0].word,
        genre1=topic[0].genre_id,
        word2=second.word if second else None,
        genre2=second.genre_id if second else None,
        length_mode=length_mode,
    )
    db.session.add(draft)
    db.session.commit()
    return redirect(url_for("main.write", draft_id=draft.id))


def render_write(draft, body, error=None, status=200):
    html = render_template(
        "write.html", draft=draft, body=body, error=error, genre_names=GENRE_NAMES
    )
    return html, status


@bp.route("/drafts/<int:draft_id>")
@login_required
def write(draft_id):
    draft = get_own(Draft, draft_id)
    return render_write(draft, draft.body)


@bp.route("/drafts/<int:draft_id>/save", methods=["POST"])
@login_required
def save(draft_id):
    draft = get_own(Draft, draft_id)
    body = request.form.get("body", "").replace("\r\n", "\n")
    now = utcnow()
    if count_chars(body) == 0:
        return render_write(draft, body, "本文を書いてください", 400)
    if not is_within_limit(body, draft.length_mode):
        draft.body = body
        draft.saved_at = now
        db.session.commit()
        error = f"{draft.length_mode}字を超えているため保存できません"
        return render_write(draft, body, error, 400)

    work = Work(
        user_id=draft.user_id,
        word1=draft.word1,
        genre1=draft.genre1,
        word2=draft.word2,
        genre2=draft.genre2,
        length_mode=draft.length_mode,
        word_mode=draft.word_mode,
        rule=draft.rule,
        body=body,
        char_count=count_chars(body),
        drawn_at=draft.drawn_at,
        saved_at=now,
        elapsed_seconds=elapsed_seconds(draft.drawn_at, now),
    )
    db.session.add(work)
    db.session.delete(draft)
    db.session.commit()
    return redirect(url_for("main.works"))


@bp.route("/works")
@login_required
def works():
    items = db.session.execute(
        db.select(Work).filter_by(user_id=current_user.id).order_by(Work.saved_at.desc())
    ).scalars().all()
    return render_template("work_list.html", works=items, genre_names=GENRE_NAMES)


@bp.route("/works/<int:work_id>")
@login_required
def work_detail(work_id):
    work = get_own(Work, work_id)
    return render_template("work_detail.html", work=work, genre_names=GENRE_NAMES)