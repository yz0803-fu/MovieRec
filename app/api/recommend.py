# -*- coding: utf-8 -*-
"""推荐接口规划：personalized / popular / feedback。"""
from flask import Blueprint
from . import not_implemented

bp = Blueprint("recommend", __name__, url_prefix="/api/recommend")


@bp.get("/personalized")
def personalized():
    return not_implemented("GET /api/recommend/personalized?n=", "Top-N 协同过滤推荐，附可解释理由")


@bp.get("/popular")
def popular():
    return not_implemented("GET /api/recommend/popular?n=", "全局热门兜底推荐")


@bp.post("/feedback")
def feedback():
    return not_implemented("POST /api/recommend/feedback", "记录推荐反馈到 recommend_logs")
