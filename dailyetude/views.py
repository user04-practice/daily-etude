import base64
import random

from flask import (
    Blueprint, abort, jsonify, make_response, redirect, render_template, request, url_for,
)
from flask_login import current_user, login_required
from sqlalchemy.exc import IntegrityError

from .domain.drafts import (
    MAX_OWN_DRAFTS,
    can_redraw,
    can_start_new_draft,
    decode_genres,
    encode_genres,
    is_storable,
    usable_genres,
)
from .domain.export import export_text
from .domain.judge import WORD_MODES
from .domain.judgement import judge
from .domain.length import LENGTH_MODES, count_chars, draw_length_mode, is_within_limit
from .domain.listing import preview_text
from .domain.marking import split_by_spans
from .domain.records import (
    average_minutes, current_streak, longest_streak, month_weeks, shift_month,
)
from .domain.rules import RULE_NAMES, RULES, allowed_rules, is_allowed
from .domain.share import heading_text, info_text, new_share_id, normalize_author
from .domain.share_image import DEFAULT_FONT, FONTS, render_pages
from .domain.timeutil import elapsed_seconds, jst_date, to_jst, until_next_day
from .domain.topic import draw_one, draw_two, load_genres, load_readings
from .models import DailyTopic, Draft, Work, db, utcnow

bp = Blueprint("main", __name__)

GENRES = load_genres()
RETIRED_GENRE_NAMES = {"everyday": "日用品"}
GENRE_NAMES = {**RETIRED_GENRE_NAMES, **{g["id"]: g["name"] for g in GENRES}}
READINGS = load_readings()
WORD_MODE_NAMES = {
    "include": "必ず入れる",
    "free": "どちらでもよい",
    "exclude": "入れない",
}
DRAFT_LIMIT_MESSAGE = f"下書きは{MAX_OWN_DRAFTS}つまでです。1つ捨ててから始めてください"
DAILY_WORD_MODE = "free"
_rng = random.SystemRandom()


@bp.app_template_filter("jst")
def format_jst(value):
    return to_jst(value).strftime("%Y-%m-%d %H:%M")

@bp.app_template_filter("jstdate")
def format_jst_date(value):
    return to_jst(value).strftime("%Y-%m-%d")
@bp.app_template_filter("mmdd")
def format_mmdd(value):
    return value.strftime("%m/%d")


@bp.app_template_filter("chars")
def format_chars(text):
    return count_chars(text)

@bp.app_template_filter("preview")
def format_preview(text):
    return preview_text(text)


@bp.app_context_processor
def inject_names():
    return {
        "genre_names": GENRE_NAMES,
        "word_mode_names": WORD_MODE_NAMES,
        "rule_names": RULE_NAMES,
    }


def today_jst():
    return jst_date(utcnow())


def get_daily_topic(day):
    topic = db.session.get(DailyTopic, day)
    if topic is not None:
        return topic
    word = draw_one(GENRES, _rng)[0]
    length_mode = draw_length_mode(_rng)
    db.session.add(DailyTopic(day=day, word=word.word, genre=word.genre_id, length_mode=length_mode))
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
    return db.session.get(DailyTopic, day)


def get_own(model, item_id):
    item = db.get_or_404(model, item_id)
    if item.user_id != current_user.id:
        abort(404)
    return item


def topic_words(item):
    return [word for word in (item.word1, item.word2) if word]


def own_drafts():
    return db.session.execute(
        db.select(Draft)
        .filter_by(user_id=current_user.id)
        .order_by(Draft.drawn_at.desc())
    ).scalars().all()


def render_index(error=None, status=200, form=None):
    drafts = own_drafts()
    html = render_template(
        "index.html",
        genres=GENRES,
        length_modes=LENGTH_MODES,
        word_modes=WORD_MODES,
        rules=RULES,
        drafts=drafts,
        max_drafts=MAX_OWN_DRAFTS,
        can_start=can_start_new_draft(len(drafts)),
        daily_topic=get_daily_topic(today_jst()),
        remaining=until_next_day(utcnow()),
        error=error,
        form=form,
    )
    return html, status


@bp.route("/")
def index():
    if not current_user.is_authenticated:
        return render_template("welcome.html")
    return render_index()


@bp.route("/privacy")
def privacy():
    return render_template("privacy.html")


def parse_word_count(value):
    if value not in ("1", "2"):
        raise ValueError("単語の数を選んでください")
    return int(value)


def parse_length_mode(value):
    if value is None or not value.isdigit() or int(value) not in LENGTH_MODES:
        raise ValueError("文字数を選んでください")
    return int(value)


def parse_word_mode(value):
    if value not in WORD_MODES:
        raise ValueError("お題の語の扱いを選んでください")
    return value


def choose_rule(form, word_mode):
    choice = form.get("rule_choice", "none")
    if choice == "none":
        return None
    if choice == "random":
        return _rng.choice(allowed_rules(word_mode))
    if choice != "pick":
        raise ValueError("縛りの決め方を選んでください")
    rule = form.get("rule")
    if rule not in RULES:
        raise ValueError("縛りを選んでください")
    if not is_allowed(word_mode, rule):
        raise ValueError("お題の語を「必ず入れる」ときは、カタカナ禁止を選べません")
    return rule


def parse_conditions(form):
    length_mode = parse_length_mode(form.get("length_mode"))
    word_mode = parse_word_mode(form.get("word_mode", "free"))
    rule = choose_rule(form, word_mode)
    return length_mode, word_mode, rule


def draw_topic(word_count, genre_ids):
    if word_count == 1:
        return draw_one(GENRES, _rng, genre_ids)
    return draw_two(GENRES, _rng, genre_ids)


def apply_topic(draft, topic):
    second = topic[1] if len(topic) == 2 else None
    draft.word1 = topic[0].word
    draft.genre1 = topic[0].genre_id
    draft.word2 = second.word if second else None
    draft.genre2 = second.genre_id if second else None


@bp.route("/draw", methods=["POST"])
@login_required
def draw():
    if not can_start_new_draft(len(own_drafts())):
        return render_index(error=DRAFT_LIMIT_MESSAGE, status=400)
    genre_ids = request.form.getlist("genre")
    try:
        length_mode, word_mode, rule = parse_conditions(request.form)
        word_count = parse_word_count(request.form.get("word_count"))
        topic = draw_topic(word_count, genre_ids)
    except ValueError as e:
        return render_index(error=str(e), status=400, form=request.form)

    draft = Draft(
        user_id=current_user.id,
        length_mode=length_mode,
        word_mode=word_mode,
        rule=rule,
        genre_choice=encode_genres(genre_ids),
    )
    apply_topic(draft, topic)
    db.session.add(draft)
    db.session.commit()
    return redirect(url_for("main.write", draft_id=draft.id))


@bp.route("/daily", methods=["POST"])
@login_required
def daily():
    if not can_start_new_draft(len(own_drafts())):
        return render_index(error=DRAFT_LIMIT_MESSAGE, status=400)

    day = today_jst()
    topic = get_daily_topic(day)
    draft = Draft(
        user_id=current_user.id,
        daily_date=day,
        word1=topic.word,
        genre1=topic.genre,
        length_mode=topic.length_mode,
        word_mode=DAILY_WORD_MODE,
        rule=None,
    )
    db.session.add(draft)
    db.session.commit()
    return redirect(url_for("main.write", draft_id=draft.id))


def render_write(draft, body, error=None, status=200):
    html = render_template("write.html", draft=draft, body=body, error=error)
    return html, status


@bp.route("/drafts/<int:draft_id>")
@login_required
def write(draft_id):
    draft = get_own(Draft, draft_id)
    return render_write(draft, draft.body)


@bp.route("/drafts/<int:draft_id>/redraw", methods=["POST"])
@login_required
def redraw(draft_id):
    draft = get_own(Draft, draft_id)
    if draft.daily_date is not None:
        return render_write(draft, draft.body, "デイリーお題は引き直せません", 400)
    if not can_redraw(draft.body):
        return render_write(draft, draft.body, "書き始めた下書きは引き直せません", 400)
    word_count = 2 if draft.word2 else 1
    known_ids = {g["id"] for g in GENRES}
    genre_ids = usable_genres(decode_genres(draft.genre_choice), known_ids, word_count)
    apply_topic(draft, draw_topic(word_count, genre_ids))
    draft.drawn_at = utcnow()
    db.session.commit()
    return redirect(url_for("main.write", draft_id=draft.id))


@bp.route("/drafts/<int:draft_id>/clear", methods=["POST"])
@login_required
def clear(draft_id):
    draft = get_own(Draft, draft_id)
    draft.body = ""
    draft.saved_at = utcnow()
    db.session.commit()
    return redirect(url_for("main.write", draft_id=draft.id))


@bp.route("/drafts/<int:draft_id>/discard", methods=["POST"])
@login_required
def discard(draft_id):
    draft = get_own(Draft, draft_id)
    db.session.delete(draft)
    db.session.commit()
    return redirect(url_for("main.index"))


@bp.route("/drafts/<int:draft_id>/autosave", methods=["POST"])
@login_required
def autosave(draft_id):
    draft = get_own(Draft, draft_id)
    body = request.form.get("body", "").replace("\r\n", "\n")
    if not is_storable(body):
        return jsonify(error="長すぎるため保存できません"), 400
    draft.body = body
    draft.saved_at = utcnow()
    db.session.commit()
    return jsonify(saved_at=format_jst(draft.saved_at), chars=count_chars(body))


@bp.route("/drafts/<int:draft_id>/save", methods=["POST"])
@login_required
def save(draft_id):
    draft = get_own(Draft, draft_id)
    body = request.form.get("body", "").replace("\r\n", "\n")
    now = utcnow()
    if count_chars(body) == 0:
        return render_write(draft, body, "本文が空のため完成できません", 400)
    if not is_within_limit(body, draft.length_mode):
        draft.body = body
        draft.saved_at = now
        db.session.commit()
        error = f"{draft.length_mode}字を超えているため完成できません。下書きには保存されています"
        return render_write(draft, body, error, 400)

    result = judge(body, topic_words(draft), draft.word_mode, draft.rule, READINGS)
    is_daily = draft.daily_date == jst_date(now)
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
        is_daily=is_daily,
        daily_date=draft.daily_date if is_daily else None,
        drawn_at=draft.drawn_at,
        saved_at=now,
        elapsed_seconds=elapsed_seconds(draft.drawn_at, now),
        word_ok=result.word_ok,
        rule_ok=result.rule_ok,
    )
    db.session.add(work)
    db.session.delete(draft)
    db.session.commit()
    return redirect(url_for("main.work_detail", work_id=work.id))


@bp.route("/works")
@login_required
def works():
    items = db.session.execute(
        db.select(Work).filter_by(user_id=current_user.id).order_by(Work.saved_at.desc())
    ).scalars().all()
    return render_template("work_list.html", works=items)


def latest_work():
    return db.session.execute(
        db.select(Work)
        .filter_by(user_id=current_user.id)
        .order_by(Work.saved_at.desc(), Work.id.desc())
    ).scalars().first()


def render_work_detail(work, error=None, status=200, download_error=None):
    result = judge(work.body, topic_words(work), work.word_mode, work.rule, READINGS)
    segments = split_by_spans(work.body, result.spans)
    latest = latest_work()
    html = render_template(
        "work_detail.html",
        work=work,
        result=result,
        segments=segments,
        is_latest=latest is not None and latest.id == work.id,
        error=error,
        download_error=download_error,
    )
    return html, status


@bp.route("/works/<int:work_id>")
@login_required
def work_detail(work_id):
    return render_work_detail(get_own(Work, work_id))


@bp.route("/works/<int:work_id>/again", methods=["POST"])
@login_required
def again(work_id):
    work = get_own(Work, work_id)
    latest = latest_work()
    if latest is None or latest.id != work.id:
        abort(400)
    if not can_start_new_draft(len(own_drafts())):
        return render_index(error=DRAFT_LIMIT_MESSAGE, status=400)
    draft = Draft(
        user_id=current_user.id,
        daily_date=work.daily_date,
        word1=work.word1,
        genre1=work.genre1,
        word2=work.word2,
        genre2=work.genre2,
        genre_choice=encode_genres([g for g in (work.genre1, work.genre2) if g]),
        length_mode=work.length_mode,
        word_mode=work.word_mode,
        rule=work.rule,
    )
    db.session.add(draft)
    db.session.commit()
    return redirect(url_for("main.write", draft_id=draft.id))


def parse_share_options(form):
    direction = form.get("direction")
    if direction not in ("horizontal", "vertical"):
        raise ValueError("横書きか縦書きかを選んでください")
    ruled = form.get("ruled")
    if ruled not in ("1", "0"):
        raise ValueError("罫線のあり・なしを選んでください")
    font = form.get("font", DEFAULT_FONT)
    if font not in FONTS:
        raise ValueError("書体を選んでください")
    return direction == "vertical", ruled == "1", normalize_author(form.get("author")), font

def share_pngs(work, vertical, ruled, author, font):
    daily = work.daily_date if work.is_daily else None
    return render_pages(
            work.body,
            work.length_mode,
            vertical,
            ruled,
            heading_text(work.word1, work.word2, daily),
            info_text(work.length_mode, work.char_count, work.rule),
            author,
            font,
    )


@bp.route("/works/<int:work_id>/share", methods=["POST"])
@login_required
def share(work_id):
    work = get_own(Work, work_id)
    if work.share_id is not None:
        return redirect(url_for("main.work_detail", work_id=work.id))
    try:
        vertical, ruled, author, font = parse_share_options(request.form)
    except ValueError as e:
        return render_work_detail(work, str(e), 400)
    work.share_id = new_share_id()
    work.share_vertical = vertical
    work.share_ruled = ruled
    work.share_author = author
    work.share_font = font
    db.session.commit()
    return redirect(url_for("main.work_detail", work_id=work.id))


@bp.route("/works/<int:work_id>/unshare", methods=["POST"])
@login_required
def unshare(work_id):
    work = get_own(Work, work_id)
    work.share_id = None
    work.share_vertical = None
    work.share_ruled = None
    work.share_author = None
    work.share_font = None
    db.session.commit()
    return redirect(url_for("main.work_detail", work_id=work.id))


@bp.route("/works/<int:work_id>/delete", methods=["POST"])
@login_required
def delete_work(work_id):
    work = get_own(Work, work_id)
    db.session.delete(work)
    db.session.commit()
    return redirect(url_for("main.works"))


def render_export(error=None, status=200):
    items = db.session.execute(
        db.select(Work).filter_by(user_id=current_user.id).order_by(Work.saved_at.desc())
    ).scalars().all()
    return render_template("export.html", works=items, error=error), status


@bp.route("/works/export")
@login_required
def export_page():
    return render_export()


@bp.route("/works/export", methods=["POST"])
@login_required
def export_download():
    ids = request.form.getlist("work_id", type=int)
    items = db.session.execute(
        db.select(Work)
        .where(Work.user_id == current_user.id, Work.id.in_(ids))
        .order_by(Work.saved_at.desc())
    ).scalars().all()
    if not items:
        return render_export("書き出す作品を選んでください", 400)
    text = export_text([
        (
            heading_text(w.word1, w.word2, w.daily_date if w.is_daily else None),
            format_jst_date(w.saved_at),
            w.length_mode,
            w.char_count,
            w.body,
        )
        for w in items
    ])
    response = make_response(text.replace("\n", "\r\n").encode("utf-8-sig"))
    response.headers["Content-Type"] = "text/plain; charset=utf-8"
    response.headers["Content-Disposition"] = 'attachment; filename="daily-etude.txt"'
    return response


@bp.route("/s/<share_id>")
def shared(share_id):
    work = db.session.execute(
        db.select(Work).filter_by(share_id=share_id)
    ).scalar_one_or_none()
    if work is None:
        abort(404)
    pages = share_pngs(
        work, work.share_vertical, work.share_ruled, work.share_author, work.share_font
    )
    images = [base64.b64encode(page).decode("ascii") for page in pages]
    response = make_response(render_template("share.html", work=work, images=images))
    response.headers["X-Robots-Tag"] = "noindex"
    return response


@bp.route("/works/<int:work_id>/download", methods=["POST"])
@login_required
def download_options(work_id):
    work = get_own(Work, work_id)
    try:
        vertical, ruled, author, font = parse_share_options(request.form)
    except ValueError as e:
        return render_work_detail(work, status=400, download_error=str(e))
    pages = share_pngs(work, vertical, ruled, author, font)
    return render_template(
        "download.html",
        work=work,
        images=[base64.b64encode(page).decode("ascii") for page in pages],
        direction="vertical" if vertical else "horizontal",
        ruled="1" if ruled else "0",
        author=author,
        font=font,
    )


@bp.route("/works/<int:work_id>/download/<int:page_no>", methods=["POST"])
@login_required
def download_page(work_id, page_no):
    work = get_own(Work, work_id)
    try:
        vertical, ruled, author, font = parse_share_options(request.form)
    except ValueError:
        abort(400)
    pages = share_pngs(work, vertical, ruled, author, font)
    if not 1 <= page_no <= len(pages):
        abort(404)
    response = make_response(pages[page_no - 1])
    response.headers["Content-Type"] = "image/png"
    filename = f"daily-etude-{work.id}-{page_no}.png"
    response.headers["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response


def parse_month(args, today):
    year = args.get("year", type=int)
    month = args.get("month", type=int)
    if year is None or month is None or not 1 <= month <= 12 or not 2000 <= year <= 2100:
        return today.year, today.month
    return year, month


@bp.route("/records")
@login_required
def records():
    today = today_jst()
    year, month = parse_month(request.args, today)
    rows = db.session.execute(
        db.select(Work.saved_at, Work.length_mode, Work.elapsed_seconds)
        .where(Work.user_id == current_user.id)
    ).all()
    days = {jst_date(row.saved_at) for row in rows}
    pairs = [(row.length_mode, row.elapsed_seconds) for row in rows]
    return render_template(
        "records.html",
        year=year,
        month=month,
        weeks=month_weeks(year, month),
        days=days,
        today=today,
        current=current_streak(days, today),
        longest=longest_streak(days),
        previous=shift_month(year, month, -1),
        following=shift_month(year, month, 1),
        averages=list(zip(LENGTH_MODES, average_minutes(pairs, LENGTH_MODES))),
    )
