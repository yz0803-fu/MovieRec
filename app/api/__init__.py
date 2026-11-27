# -*- coding: utf-8 -*-
"""第一周 REST API 蓝图注册与统一响应格式。

本周只登记接口路径与规划，不实现业务逻辑；调用返回 501。
"""
from flask import Blueprint, jsonify

api = Blueprint("api", __name__)


def ok(data=None, message="ok", **extra):
    resp = {"code": 200, "message": message, "data": data}
    resp.update(extra)
    return jsonify(resp)


def fail(message, code=400, http_status=200):
    return jsonify({"code": code, "message": message, "data": None}), http_status


def not_implemented(endpoint, plan):
    """第一周占位响应：证明接口路径已设计，业务实现留到第二周。"""
    return jsonify({
        "code": 501,
        "message": "第一周仅完成接口设计，实现将在第二周提交",
        "data": {"endpoint": endpoint, "plan": plan},
    }), 501


def register_routes(app):
    from . import auth, movies, ratings, recommend
    app.register_blueprint(auth.bp)
    app.register_blueprint(movies.bp)
    app.register_blueprint(ratings.bp)
    app.register_blueprint(recommend.bp)
