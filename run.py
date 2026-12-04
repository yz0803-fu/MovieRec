# -*- coding: utf-8 -*-
"""启动入口：python run.py"""
from app import create_app

app = create_app()

if __name__ == "__main__":
    print("=" * 60)
    print("  MovieRec - 基于协同过滤的电影个性化推荐系统")
    print("  访问 http://127.0.0.1:5000")
    print("=" * 60)
    app.run(host="0.0.0.0", port=5000, debug=False)
