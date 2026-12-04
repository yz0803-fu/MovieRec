# -*- coding: utf-8 -*-
"""相似度计算：余弦 / 皮尔逊 + shrinkage 平滑 + 共同评分阈值"""
import numpy as np


def build_rating_matrix(ratings, n_users, n_movies):
    """构建稀疏评分矩阵（稠密数组，缺失填 0），返回 (matrix, mask)
    matrix[u, i] = 评分；mask[u, i] = 1 表示有评分
    """
    matrix = np.zeros((n_users, n_movies), dtype=np.float32)
    mask = np.zeros((n_users, n_movies), dtype=bool)
    for r in ratings:
        u, i, s = r["user_id"] - 1, r["movie_id"] - 1, float(r["score"])
        if 0 <= u < n_users and 0 <= i < n_movies:
            matrix[u, i] = s
            mask[u, i] = True
    return matrix, mask


def cosine_similarity(matrix, mask, min_co_rated=3, shrinkage=10.0):
    """基于共同评分项的余弦相似度，避免把缺失评分当 0 参与计算。
    sim = cos * (co / (co + shrinkage))，co 为共同评分数。
    """
    n = matrix.shape[0]
    # 只保留共同评分的部分：两个 mask 同时为 1 才参与
    a = np.where(mask, matrix, 0.0)
    dot = a @ a.T
    co = mask.astype(np.float32) @ mask.astype(np.float32).T
    norm = np.sqrt((a * a).sum(axis=1))
    denom = np.outer(norm, norm)
    with np.errstate(divide="ignore", invalid="ignore"):
        cos = np.where(denom > 0, dot / denom, 0.0)
    shrink = co / (co + shrinkage + 1e-9)
    sim = cos * shrink
    sim[co < min_co_rated] = 0.0
    np.fill_diagonal(sim, 0.0)
    return np.nan_to_num(sim, nan=0.0, posinf=0.0, neginf=0.0).astype(np.float32)


def pearson_similarity(matrix, mask, min_co_rated=3, shrinkage=10.0):
    """皮尔逊相关系数（仅用共同评分项），带 shrinkage 平滑。"""
    n = matrix.shape[0]
    sim = np.zeros((n, n), dtype=np.float32)
    for u in range(n):
        for v in range(u + 1, n):
            common = mask[u] & mask[v]
            c = int(common.sum())
            if c < min_co_rated:
                continue
            x, y = matrix[u, common], matrix[v, common]
            xc, yc = x - x.mean(), y - y.mean()
            denom = np.sqrt((xc * xc).sum() * (yc * yc).sum())
            if denom <= 0:
                continue
            r = float((xc * yc).sum() / denom)
            s = r * (c / (c + shrinkage))
            sim[u, v] = sim[v, u] = s
    return sim


def compute_similarity(matrix, mask, method="cosine", min_co_rated=3, shrinkage=10.0):
    if method == "pearson":
        return pearson_similarity(matrix, mask, min_co_rated, shrinkage)
    return cosine_similarity(matrix, mask, min_co_rated, shrinkage)
