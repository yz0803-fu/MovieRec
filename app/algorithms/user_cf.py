# -*- coding: utf-8 -*-
"""UserCF：基于相似用户的 Top-N 推荐"""
import numpy as np


def user_cf_predict(user_idx, sim_matrix, rating_matrix, mask, top_k=40):
    """预测用户对所有电影的评分。
    pred(i) = mean(u) + Σ_v sim(u,v)*(r_vi - mean_v) / Σ_v |sim(u,v)|
    """
    n_users, n_movies = rating_matrix.shape
    if user_idx < 0 or user_idx >= n_users:
        return np.zeros(n_movies, dtype=np.float32)

    neighbors = np.argsort(-sim_matrix[user_idx])[:top_k]
    neighbors = neighbors[sim_matrix[user_idx, neighbors] > 0]
    if neighbors.size == 0:
        return np.zeros(n_movies, dtype=np.float32)

    user_mean = rating_matrix[user_idx][mask[user_idx]].mean() if mask[user_idx].any() else 0.0
    sims = sim_matrix[user_idx, neighbors]
    # 邻居中心化评分
    means = np.array([
        rating_matrix[v][mask[v]].mean() if mask[v].any() else 0.0 for v in neighbors
    ])
    centered = rating_matrix[neighbors] - means[:, None]
    weighted = sims[:, None] * centered * mask[neighbors]
    denom = np.abs(sims).sum()
    if denom <= 0:
        return np.zeros(n_movies, dtype=np.float32)
    return (user_mean + weighted.sum(axis=0) / denom).astype(np.float32)
