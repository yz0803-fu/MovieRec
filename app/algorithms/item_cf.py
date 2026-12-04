# -*- coding: utf-8 -*-
"""ItemCF：基于相似电影的 Top-N 推荐"""
import numpy as np


def build_item_similarity(rating_matrix, mask, min_co_rated=3, shrinkage=10.0):
    """物品相似度：把评分矩阵转置后复用余弦相似度逻辑。"""
    from .similarity import cosine_similarity
    return cosine_similarity(rating_matrix.T.copy(), mask.T.copy(), min_co_rated, shrinkage)


def item_cf_predict(user_idx, item_sim, rating_matrix, top_k=40):
    """预测用户对所有电影的评分：对已评分电影的相似物品加权求和。"""
    rated = np.where(rating_matrix[user_idx] > 0)[0]
    if rated.size == 0:
        return np.zeros(rating_matrix.shape[1], dtype=np.float32)
    scores = np.zeros(rating_matrix.shape[1], dtype=np.float32)
    weights = np.zeros(rating_matrix.shape[1], dtype=np.float32)
    for i in rated:
        sims = item_sim[i]
        top = np.argsort(-sims)[:top_k]
        top = top[sims[top] > 0]
        if top.size == 0:
            continue
        scores[top] += sims[top] * rating_matrix[user_idx, i]
        weights[top] += np.abs(sims[top])
    with np.errstate(divide="ignore", invalid="ignore"):
        pred = np.where(weights > 0, scores / weights, 0.0)
    return np.nan_to_num(pred).astype(np.float32)
