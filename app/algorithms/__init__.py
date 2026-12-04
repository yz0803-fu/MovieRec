# -*- coding: utf-8 -*-
"""协同过滤算法包"""
from .similarity import build_rating_matrix, compute_similarity
from .user_cf import user_cf_predict
from .item_cf import build_item_similarity, item_cf_predict
from .hybrid import hybrid_predict, recommend, popular_items

__all__ = [
    "build_rating_matrix", "compute_similarity", "user_cf_predict",
    "build_item_similarity", "item_cf_predict", "hybrid_predict",
    "recommend", "popular_items",
]
