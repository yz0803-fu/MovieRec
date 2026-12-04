# -*- coding: utf-8 -*-
"""电影接口：列表 / 详情 / 搜索"""
from flask import Blueprint, request
from ..models import Movie
from . import ok, fail

bp = Blueprint("movies", __name__, url_prefix="/api/movies")


@bp.get("")
def list_movies():
    page = max(1, int(request.args.get("page", 1)))
    per_page = min(50, int(request.args.get("per_page", 20)))
    genre = request.args.get("genre", "").strip()
    q = request.args.get("q", "").strip()
    query = Movie.query
    if genre:
        query = query.filter(Movie.genres.contains(genre))
    if q:
        query = query.filter(Movie.title.contains(q))
    pagination = query.order_by(Movie.popularity.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    return ok({
        "items": [m.to_dict() for m in pagination.items],
        "total": pagination.total,
        "page": page,
        "pages": pagination.pages,
    })


@bp.get("/<int:movie_id>")
def movie_detail(movie_id):
    movie = Movie.query.get(movie_id)
    if not movie:
        return fail("电影不存在", 404)
    data = movie.to_dict()
    data["tags"] = [t.tag for t in movie.tags]
    return ok(data)


@bp.get("/search")
def search_movies():
    q = request.args.get("q", "").strip()
    if not q:
        return fail("搜索关键词不能为空", 400)
    movies = Movie.query.filter(Movie.title.contains(q)).limit(20).all()
    return ok([m.to_dict() for m in movies])
