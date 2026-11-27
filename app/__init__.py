# -*- coding: utf-8 -*-
"""第一周 Flask 应用工厂：建表、注册接口规划、健康检查。"""
from flask import Flask, jsonify
from .extensions import db


def create_app(config_object="config.Config"):
    app = Flask(__name__)
    app.config.from_object(config_object)

    db.init_app(app)
    with app.app_context():
        db.create_all()

    from .api import register_routes
    register_routes(app)

    @app.get("/health")
    def health():
        return jsonify({
            "status": "ok",
            "stage": "week1-skeleton",
            "database": "ready",
            "tables": ["users", "movies", "ratings", "tags", "recommend_logs"],
        })

    @app.get("/")
    def index():
        return jsonify({
            "project": "基于协同过滤的电影个性化推荐系统",
            "stage": "第 1 周：需求与方案 / Flask 骨架 / 数据模型 / 接口设计",
            "note": "算法、前端与接口实现将在后续周提交。",
        })

    @app.errorhandler(404)
    def not_found(_e):
        return jsonify({"code": 404, "message": "资源不存在", "data": None}), 404

    return app
