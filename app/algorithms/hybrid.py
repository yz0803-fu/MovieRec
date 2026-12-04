# -*- coding: utf-8 -*-
"""混合推荐 + 冷启动三级兜底"""
import numpy as np
from .user_cf import user_cf_predict
from .item_cf import item_cf_predict


def hybrid_predict(user_idx, user_sim, item_sim, rating_matrix, mask,
                   top_k=40, user_weight=0.5):
    u_pred = user_cf_predict(user_idx, user_sim, rating_matrix, mask, top_k)
    i_pred = item_cf_predict(user_idx, item_sim, rating_matrix, top_k)
    return (user_weight * u_pred + (1 - user_weight) * i_pred).astype(np.float32)


def popular_items(rating_matrix, exclude_rated=True, user_idx=None, n=10):
    """全局热门：按（评分人数, 平均分）排序。"""
    counts = (rating_matrix > 0).sum(axis=0)
    sums = rating_matrix.sum(axis=0)
    with np.errstate(divide="ignore", invalid="ignore"):
        avg = np.where(counts > 0, sums / counts, 0.0)
    score = counts * 1.0 + avg * 0.5  # 兼顾热度与口碑
    if exclude_rated and user_idx is not None:
        score[rating_matrix[user_idx] > 0] = -1
    return np.argsort(-score)[:n]


def recommend(user_idx, matrices, config, n=10):
    """返回 (item_indices, algorithm, explanations)
    三级兜底：
      1) 评分充足 -> UserCF+ItemCF 混合
      2) 评分不足阈值 -> ItemCF + 热门融合
      3) 零评分 -> 全局热门
    """
    rating_matrix = matrices["rating_matrix"]
    mask = matrices["mask"]
    user_rated = int(mask[user_idx].sum()) if user_idx is not None else 0
    threshold = config["cold_start_threshold"]

    if user_rated == 0 or user_idx is None:
        items = popular_items(rating_matrix, exclude_rated=False, n=n)
        return items, "popular", [{"type": "hot", "text": "热门电影"} for _ in items]

    if user_rated < threshold:
        i_pred = item_cf_predict(user_idx, matrices["item_sim"], rating_matrix,
                                 config["top_k"])
        hot = popular_items(rating_matrix, exclude_rated=True, user_idx=user_idx, n=n)
        i_pred[hot] += i_pred.max() * 0.5  # 热门加权
        i_pred[np.where(rating_matrix[user_idx] > 0)[0]] = -1
        items = np.argsort(-i_pred)[:n]
        return items, "item_cf+coldstart", [
            {"type": "similar", "text": "与你评分过的电影相似"} for _ in items
        ]

    pred = hybrid_predict(user_idx, matrices["user_sim"], matrices["item_sim"],
                          rating_matrix, mask, config["top_k"],
                          config["hybrid_weight"])
    pred[np.where(rating_matrix[user_idx] > 0)[0]] = -1
    items = np.argsort(-pred)[:n]
    explanations = []
    for i in items:
        # 可解释性：找出对该电影影响最大的已评分电影
        sims = matrices["item_sim"][i].copy()
        sims[rating_matrix[user_idx] == 0] = 0
        top_sim = np.argsort(-sims)[:1]
        if len(top_sim) and sims[top_sim[0]] > 0:
            explanations.append({"type": "item", "text": f"与你喜欢的电影 #{int(top_sim[0])+1} 相似"})
        else:
            explanations.append({"type": "user", "text": "相似用户的共同偏好"})
    return items, "hybrid", explanations
