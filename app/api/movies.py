# -*- coding: utf-8 -*-
"""电影接口规划：list / detail / search。"""
from flask import Blueprint
from . import not_implemented

bp = Blueprint("movies", __name__, url_prefix="/api/movies")


@bp.get("/list")
def movie_list():
    return not_implemented("GET /api/movies/list", "分页列表，每页 20 条，支持类型筛选")


@bp.get("/detail/<int:movie_id>")
def movie_detail(movie_id):
    return not_implemented("GET /api/movies/detail/<id>", "返回电影详情与标签")


@bp.get("/search")
def movie_search():
    return not_implemented("GET /api/movies/search?q=", "按标题关键词搜索")
