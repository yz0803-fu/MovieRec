# -*- coding: utf-8 -*-
"""项目配置：开发/测试/生产环境"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{DATA_DIR / 'movierec.db'}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
    CACHE_ENABLED = os.environ.get("CACHE_ENABLED", "1") == "1"
    # 协同过滤参数
    SIMILARITY_METHOD = os.environ.get("SIMILARITY_METHOD", "cosine")  # cosine / pearson
    SHRINKAGE_LAMBDA = float(os.environ.get("SHRINKAGE_LAMBDA", "10"))
    MIN_CO_RATED = int(os.environ.get("MIN_CO_RATED", "3"))
    TOP_K_NEIGHBORS = int(os.environ.get("TOP_K_NEIGHBORS", "40"))
    HYBRID_USER_WEIGHT = float(os.environ.get("HYBRID_USER_WEIGHT", "0.5"))
    COLD_START_RATING_THRESHOLD = int(os.environ.get("COLD_START_RATING_THRESHOLD", "3"))
    TOP_N = int(os.environ.get("TOP_N", "10"))
    JSON_SORT_KEYS = False


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    CACHE_ENABLED = False
    WTF_CSRF_ENABLED = False
