# -*- coding: utf-8 -*-
"""评分接口规划：submit / update / me。"""
from flask import Blueprint
from . import not_implemented

bp = Blueprint("ratings", __name__, url_prefix="/api/ratings")


@bp.post("/submit")
def rating_submit():
    return not_implemented("POST /api/ratings/submit", "登录用户对电影提交 1—5 星评分")


@bp.post("/update")
def rating_update():
    return not_implemented("POST /api/ratings/update", "覆盖更新评分，唯一约束 uq_user_movie")


@bp.get("/me")
def rating_me():
    return not_implemented("GET /api/ratings/me", "查看当前用户全部评分")
