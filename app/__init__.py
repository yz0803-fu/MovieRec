# -*- coding: utf-8 -*-
"""Flask 应用工厂"""
import os
from flask import Flask, send_from_directory, jsonify
from .extensions import db
from .services import recommender


def create_app(config_object="config.Config"):
    app = Flask(__name__, static_folder="static", static_url_path="")
    app.config.from_object(config_object)

    db.init_app(app)
    with app.app_context():
        db.create_all()

    from .api import register_routes
    register_routes(app)

    @app.get("/health")
    def health():
        return jsonify({"status": "ok", "recommender": recommender.stats()})

    @app.get("/")
    def index():
        return send_from_directory(app.static_folder, "index.html")

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"code": 404, "message": "资源不存在", "data": None})

    @app.errorhandler(500)
    def server_error(e):
        return jsonify({"code": 500, "message": "服务器内部错误", "data": None})

    recommender.init_app(app)
    return app
