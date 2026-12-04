# -*- coding: utf-8 -*-
"""评分接口：提交 / 修改 / 我的评分"""
from datetime import datetime
from flask import Blueprint, request
from ..extensions import db
from ..models import Rating, Movie
from ..services import recommender
from . import ok, fail
from .auth import current_user

bp = Blueprint("ratings", __name__, url_prefix="/api/ratings")


def _validate_score(value):
    try:
        score = float(value)
    except (TypeError, ValueError):
        return None
    return score if 0 < score <= 5 else None


@bp.post("")
def submit_rating():
    user = current_user()
    if not user:
        return fail("请先登录", 401)
    data = request.get_json(silent=True) or {}
    movie_id = data.get("movie_id")
    score = _validate_score(data.get("score"))
    if score is None:
        return fail("评分须为 1—5 之间的数值", 400)
    movie = Movie.query.get(movie_id)
    if not movie:
        return fail("电影不存在", 404)
    rating = Rating.query.filter_by(user_id=user.id, movie_id=movie_id).first()
    if rating:
        rating.score = score
        rating.updated_at = datetime.utcnow()
    else:
        rating = Rating(user_id=user.id, movie_id=movie_id, score=score)
        db.session.add(rating)
    # 更新电影均分与评分人数
    stats = db.session.query(
        db.func.avg(Rating.score), db.func.count(Rating.id)
    ).filter_by(movie_id=movie_id).first()
    movie.avg_rating = float(stats[0] or 0)
    movie.rating_count = int(stats[1] or 0)
    db.session.commit()
    # 评分变化使相似度缓存失效
    recommender.invalidate()
    return ok({"movie_id": movie_id, "score": score}, "评分已保存")


@bp.put("/<int:movie_id>")
def update_rating(movie_id):
    user = current_user()
    if not user:
        return fail("请先登录", 401)
    data = request.get_json(silent=True) or {}
    score = _validate_score(data.get("score"))
    if score is None:
        return fail("评分须为 1—5 之间的数值", 400)
    rating = Rating.query.filter_by(user_id=user.id, movie_id=movie_id).first()
    if not rating:
        return fail("尚未评分该电影", 404)
    rating.score = score
    rating.updated_at = datetime.utcnow()
    movie = Movie.query.get(movie_id)
    stats = db.session.query(db.func.avg(Rating.score)).filter_by(movie_id=movie_id).first()
    movie.avg_rating = float(stats[0] or 0)
    db.session.commit()
    recommender.invalidate()
    return ok({"movie_id": movie_id, "score": score}, "评分已更新")


@bp.get("/me")
def my_ratings():
    user = current_user()
    if not user:
        return fail("请先登录", 401)
    items = db.session.query(
        Rating.movie_id, Rating.score, Movie.title, Rating.updated_at
    ).join(Movie, Rating.movie_id == Movie.id).filter(
        Rating.user_id == user.id
    ).order_by(Rating.updated_at.desc()).all()
    return ok([
        {"movie_id": i, "title": t, "score": s, "updated_at": u.isoformat()}
        for i, s, t, u in items
    ])
