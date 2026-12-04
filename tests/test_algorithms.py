# -*- coding: utf-8 -*-
"""算法单元测试"""
import numpy as np
from app.algorithms.similarity import (
    build_rating_matrix, cosine_similarity, pearson_similarity, compute_similarity
)
from app.algorithms.user_cf import user_cf_predict
from app.algorithms.item_cf import item_cf_predict, build_item_similarity
from app.algorithms.hybrid import recommend, popular_items


def test_build_rating_matrix():
    ratings = [
        {"user_id": 1, "movie_id": 1, "score": 5},
        {"user_id": 1, "movie_id": 2, "score": 3},
        {"user_id": 2, "movie_id": 1, "score": 4},
    ]
    m, mask = build_rating_matrix(ratings, 3, 3)
    assert m[0, 0] == 5 and m[0, 1] == 3 and m[1, 0] == 4
    assert m[2, 2] == 0 and not mask[2, 2]
    assert mask[0, 0] and mask[1, 0]


def test_cosine_ignores_missing_ratings():
    # 用户0与用户1只有一个共同评分电影，低于 min_co_rated=2 时相似度应为0
    ratings = [
        {"user_id": 1, "movie_id": 1, "score": 5},
        {"user_id": 1, "movie_id": 2, "score": 4},
        {"user_id": 2, "movie_id": 1, "score": 5},
        {"user_id": 2, "movie_id": 3, "score": 2},
    ]
    m, mask = build_rating_matrix(ratings, 2, 3)
    sim = cosine_similarity(m, mask, min_co_rated=2, shrinkage=10)
    assert sim[0, 1] == 0  # 仅1个共同评分
    assert np.diag(sim).sum() == 0  # 对角线归零


def test_similarity_computes_with_enough_common():
    ratings = [
        {"user_id": 1, "movie_id": 1, "score": 5},
        {"user_id": 1, "movie_id": 2, "score": 4},
        {"user_id": 1, "movie_id": 3, "score": 3},
        {"user_id": 2, "movie_id": 1, "score": 5},
        {"user_id": 2, "movie_id": 2, "score": 4},
        {"user_id": 2, "movie_id": 3, "score": 3},
    ]
    m, mask = build_rating_matrix(ratings, 2, 3)
    # shrinkage=0 时验证纯相似度：评分完全一致应接近 1
    sim = compute_similarity(m, mask, min_co_rated=2, shrinkage=0)
    assert sim[0, 1] > 0.9  # 评分完全一致
    psim = pearson_similarity(m, mask, min_co_rated=2, shrinkage=0)
    assert psim[0, 1] > 0.9


def test_user_cf_predict_shape_and_range():
    ratings = [
        {"user_id": 1, "movie_id": 1, "score": 5},
        {"user_id": 1, "movie_id": 2, "score": 4},
        {"user_id": 2, "movie_id": 1, "score": 5},
        {"user_id": 2, "movie_id": 2, "score": 4},
        {"user_id": 3, "movie_id": 1, "score": 2},
        {"user_id": 3, "movie_id": 2, "score": 1},
    ]
    m, mask = build_rating_matrix(ratings, 3, 3)
    sim = compute_similarity(m, mask, min_co_rated=2)
    pred = user_cf_predict(0, sim, m, mask, top_k=2)
    assert pred.shape == (3,)
    assert np.isfinite(pred).all()
    assert pred.max() <= 6 and pred.min() >= -1


def test_item_cf_predict():
    ratings = [
        {"user_id": 1, "movie_id": 1, "score": 5},
        {"user_id": 1, "movie_id": 2, "score": 4},
        {"user_id": 2, "movie_id": 1, "score": 5},
        {"user_id": 2, "movie_id": 2, "score": 4},
    ]
    m, mask = build_rating_matrix(ratings, 2, 3)
    item_sim = build_item_similarity(m, mask, min_co_rated=2, shrinkage=1)
    pred = item_cf_predict(0, item_sim, m, top_k=2)
    assert pred.shape == (3,)
    assert np.isfinite(pred).all()


def test_cold_start_fallback():
    ratings = [
        {"user_id": 1, "movie_id": 1, "score": 5},
        {"user_id": 1, "movie_id": 2, "score": 4},
        {"user_id": 2, "movie_id": 1, "score": 5},
        {"user_id": 2, "movie_id": 2, "score": 4},
    ]
    m, mask = build_rating_matrix(ratings, 2, 3)
    sim = compute_similarity(m, mask, min_co_rated=2)
    item_sim = build_item_similarity(m, mask, min_co_rated=2)
    matrices = {"rating_matrix": m, "mask": mask, "user_sim": sim, "item_sim": item_sim}
    config = {"top_k": 2, "hybrid_weight": 0.5, "cold_start_threshold": 3}
    # 用户0评分2条 < 阈值3，走冷启动分支
    items, algo, _ = recommend(0, matrices, config, n=2)
    assert algo in ("item_cf+coldstart", "popular", "hybrid")
    assert len(items) == 2
    assert all(0 <= i < 3 for i in items)


def test_popular_items():
    m = np.array([[5, 0, 3], [4, 2, 0]], dtype=np.float32)
    items = popular_items(m, exclude_rated=False, n=2)
    assert len(items) == 2
    assert items[0] == 0  # 电影1评分人数最多
