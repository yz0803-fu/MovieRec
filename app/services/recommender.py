# -*- coding: utf-8 -*-
"""推荐服务：加载评分矩阵、预计算相似度、缓存、对外推荐接口"""
from datetime import datetime
import numpy as np
from ..algorithms import (
    build_rating_matrix, compute_similarity, build_item_similarity, recommend
)
from ..models import Rating, Movie, RecommendLog
from .cache import create_cache

CACHE_KEY = "movierec:matrices:v1"


class RecommenderService:
    def __init__(self, app=None):
        self.app = app
        self.cache = None
        self._matrices = None
        self._version = 0

    def init_app(self, app):
        self.app = app
        self.cache = create_cache(app.config)
        self._matrices = self.cache.get(CACHE_KEY)
        if self._matrices is None:
            self.rebuild()

    def config_dict(self):
        c = self.app.config
        return {
            "top_k": c["TOP_K_NEIGHBORS"],
            "hybrid_weight": c["HYBRID_USER_WEIGHT"],
            "cold_start_threshold": c["COLD_START_RATING_THRESHOLD"],
        }

    def rebuild(self):
        """从数据库重建评分矩阵与相似度矩阵（离线预计算）。"""
        with self.app.app_context():
            from ..extensions import db
            ratings = db.session.query(
                Rating.user_id, Rating.movie_id, Rating.score
            ).all()
            n_users = db.session.query(db.func.max(Rating.user_id)).scalar() or 0
            n_movies = db.session.query(db.func.max(Movie.id)).scalar() or 0
            if n_users == 0 or n_movies == 0:
                self._matrices = None
                return
            rating_rows = [
                {"user_id": u, "movie_id": i, "score": float(s)} for u, i, s in ratings
            ]
            matrix, mask = build_rating_matrix(rating_rows, n_users, n_movies)
            c = self.app.config
            user_sim = compute_similarity(
                matrix, mask, method=c["SIMILARITY_METHOD"],
                min_co_rated=c["MIN_CO_RATED"], shrinkage=c["SHRINKAGE_LAMBDA"]
            )
            item_sim = build_item_similarity(
                matrix, mask, min_co_rated=c["MIN_CO_RATED"],
                shrinkage=c["SHRINKAGE_LAMBDA"]
            )
            self._matrices = {
                "rating_matrix": matrix,
                "mask": mask,
                "user_sim": user_sim,
                "item_sim": item_sim,
                "n_users": n_users,
                "n_movies": n_movies,
                "built_at": datetime.utcnow().isoformat(),
            }
            self._version += 1
            if self.cache:
                self.cache.set(CACHE_KEY, self._matrices, ttl=86400)
            print(f"[recommender] 相似度矩阵重建完成: {n_users} 用户 x {n_movies} 电影")

    def invalidate(self):
        if self.cache:
            self.cache.delete(CACHE_KEY)
        # 评分变化后延迟重建（演示项目直接同步重建）
        self.rebuild()

    def get_recommendations(self, user_id, n=10):
        with self.app.app_context():
            if self._matrices is None:
                self.rebuild()
            if self._matrices is None:
                return [], "empty", []
            m = self._matrices
            if user_id < 1 or user_id > m["n_users"]:
                items = np.argsort(-(m["rating_matrix"] > 0).sum(axis=0))[:n]
                return [int(i + 1) for i in items], "popular", [
                    {"type": "hot", "text": "热门电影"} for _ in items
                ]
            items, algo, explanations = recommend(
                user_id - 1, m, self.config_dict(), n
            )
            # 记录推荐日志
            log = RecommendLog(
                user_id=user_id, algorithm=algo,
                movie_ids=",".join(str(int(i + 1)) for i in items)
            )
            from ..extensions import db
            db.session.add(log)
            db.session.commit()
            return [int(i + 1) for i in items], algo, explanations

    def stats(self):
        if not self._matrices:
            return {"ready": False}
        m = self._matrices
        return {
            "ready": True,
            "n_users": int(m["n_users"]),
            "n_movies": int(m["n_movies"]),
            "built_at": m["built_at"],
            "version": self._version,
        }


recommender = RecommenderService()
