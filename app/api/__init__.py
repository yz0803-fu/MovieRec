# -*- coding: utf-8 -*-
"""REST API 蓝图注册"""
from flask import Blueprint, jsonify

api = Blueprint("api", __name__)


def ok(data=None, message="ok", **extra):
    resp = {"code": 200, "message": message, "data": data}
    resp.update(extra)
    return jsonify(resp)


def fail(message, code=400, http_status=200):
    return jsonify({"code": code, "message": message, "data": None}), http_status


def register_routes(app):
    from . import auth, movies, ratings, recommend
    app.register_blueprint(auth.bp)
    app.register_blueprint(movies.bp)
    app.register_blueprint(ratings.bp)
    app.register_blueprint(recommend.bp)
