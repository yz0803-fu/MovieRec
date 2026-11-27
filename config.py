# -*- coding: utf-8 -*-
"""第一周配置：只启用 Flask + SQLAlchemy，算法参数仅作方案记录，不参与运行。"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{DATA_DIR / 'movierec.db'}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JSON_SORT_KEYS = False

    # 第一周已决策、尚未编码的参数（仅作技术选型留痕）
    SIMILARITY_METHOD = "cosine"
    SHRINKAGE_LAMBDA = 10
    MIN_CO_RATED = 3
    TOP_K_NEIGHBORS = 40
    HYBRID_USER_WEIGHT = 0.5
    COLD_START_RATING_THRESHOLD = 3
    TOP_N = 10


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
