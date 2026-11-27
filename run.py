# -*- coding: utf-8 -*-
"""第一周启动入口：python run.py"""
from app import create_app

app = create_app()

if __name__ == "__main__":
    print("=" * 60)
    print("  MovieRec 第一周快照 - Flask 骨架与数据模型")
    print("  访问 http://127.0.0.1:5000/health")
    print("=" * 60)
    app.run(host="0.0.0.0", port=5000, debug=False)
