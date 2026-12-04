# -*- coding: utf-8 -*-
"""推荐接口：个性化推荐 / 热门推荐 / 反馈"""
from flask import Blueprint, request
from ..models import Movie
from ..services import recommender
from . import ok, fail
from .auth import current_user

bp = Blueprint("recommend", __name__, url_prefix="/api/recommend")


@bp.get("")
def personalized():
    user = current_user()
    if not user:
        return fail("请先登录", 401)
    try:
        n = min(30, max(1, int(request.args.get("n", 10))))
    except ValueError:
        return fail("n 必须是整数", 400)
    ids, algo, explanations = recommender.get_recommendations(user.id, n)
    movies = Movie.query.filter(Movie.id.in_(ids)).all() if ids else []
    movie_map = {m.id: m for m in movies}
    items = []
    for mid, explain in zip(ids, explanations):
        m = movie_map.get(mid)
        if m:
            d = m.to_dict()
            d["reason"] = explain
            items.append(d)
    return ok({"items": items, "algorithm": algo, "count": len(items)})


@bp.get("/popular")
def popular():
    try:
        n = min(30, max(1, int(request.args.get("n", 10))))
    except ValueError:
        return fail("n 必须是整数", 400)
    m = recommender._matrices
    if not m:
        movies = Movie.query.order_by(Movie.popularity.desc()).limit(n).all()
        return ok([x.to_dict() for x in movies])
    from ..algorithms import popular_items
    ids = popular_items(m["rating_matrix"], exclude_rated=False, n=n)
    movies = Movie.query.filter(Movie.id.in_([int(i + 1) for i in ids])).all()
    movie_map = {x.id: x for x in movies}
    return ok([movie_map[int(i + 1)].to_dict() for i in ids if int(i + 1) in movie_map])


@bp.post("/feedback")
def feedback():
    user = current_user()
    if not user:
        return fail("请先登录", 401)
    data = request.get_json(silent=True) or {}
    if not data.get("movie_id") or not data.get("feedback"):
        return fail("movie_id 与 feedback 必填", 400)
    # 演示项目记录反馈到日志（生产环境应单独建反馈表并用于在线学习）
    print(f"[feedback] user={user.id} movie={data['movie_id']} feedback={data['feedback']}")
    return ok(message="反馈已收到")
