# -*- coding: utf-8 -*-
"""离线评估：留一法 Precision@K / Recall@K / RMSE / MAE
用法: PYTHONPATH=. python scripts/evaluate.py [--sample 200] [--k 10]

优化说明：相似度矩阵基于全量数据只计算一次；每位用户的留一验证只在
预测阶段临时屏蔽测试评分，避免重复计算 O(n^2) 相似度矩阵。
"""
import argparse
from pathlib import Path
import numpy as np
from app import create_app
from app.extensions import db
from app.models import Rating, Movie
from app.algorithms import (
    build_rating_matrix, compute_similarity, build_item_similarity,
    hybrid_predict,
)


def evaluate(sample_users=200, k=10):
    app = create_app()
    with app.app_context():
        rows = db.session.query(Rating.user_id, Rating.movie_id, Rating.score).all()
        n_users = db.session.query(db.func.max(Rating.user_id)).scalar() or 0
        n_movies = db.session.query(db.func.max(Movie.id)).scalar() or 0
        rows = [{"user_id": u, "movie_id": i, "score": float(s)} for u, i, s in rows]

        c = app.config
        # 全量矩阵与相似度只算一次
        matrix, mask = build_rating_matrix(rows, n_users, n_movies)
        user_sim = compute_similarity(matrix, mask, c["MIN_CO_RATED"],
                                      c["SHRINKAGE_LAMBDA"])
        item_sim = build_item_similarity(matrix, mask, c["MIN_CO_RATED"],
                                         c["SHRINKAGE_LAMBDA"])

        precisions, recalls, errors, maes = [], [], [], []
        rng = np.random.default_rng(42)
        by_user = {}
        for r in rows:
            by_user.setdefault(r["user_id"], []).append(r)
        candidates = [u for u, rs in by_user.items() if len(rs) >= 6]
        users = rng.choice(candidates, size=min(sample_users, len(candidates)),
                           replace=False)

        for uid in users:
            user_ratings = by_user[uid]
            test = user_ratings[rng.integers(len(user_ratings))]
            u, i = uid - 1, test["movie_id"] - 1

            # 临时屏蔽测试评分，模拟训练集
            saved_score, saved_mask = matrix[u, i], mask[u, i]
            matrix[u, i], mask[u, i] = 0.0, False
            pred = hybrid_predict(u, user_sim, item_sim, matrix, mask,
                                  c["TOP_K_NEIGHBORS"], c["HYBRID_USER_WEIGHT"])
            matrix[u, i], mask[u, i] = saved_score, saved_mask

            for r in user_ratings:
                if r is not test:
                    pred[r["movie_id"] - 1] = -1
            top = np.argsort(-pred)[:k]
            hit = int(i in top)
            precisions.append(hit / k)
            recalls.append(float(hit))
            err = abs(float(pred[i]) - test["score"])
            errors.append(err ** 2)
            maes.append(err)

        result = {
            "sample_users": len(precisions),
            "k": k,
            "precision@k": round(float(np.mean(precisions)), 4) if precisions else 0,
            "recall@k": round(float(np.mean(recalls)), 4) if recalls else 0,
            "rmse": round(float(np.sqrt(np.mean(errors))), 4) if errors else 0,
            "mae": round(float(np.mean(maes)), 4) if maes else 0,
        }
        return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--sample", type=int, default=200)
    p.add_argument("--k", type=int, default=10)
    args = p.parse_args()
    result = evaluate(args.sample, args.k)
    print("=" * 50)
    print("离线评估结果（留一法）")
    print("=" * 50)
    for key, value in result.items():
        print(f"  {key:14s}: {value}")
    out = Path(__file__).resolve().parent.parent / "data" / "evaluation_result.txt"
    with open(out, "w", encoding="utf-8") as f:
        for key, value in result.items():
            f.write(f"{key}: {value}\n")
    print(f"\n结果已保存: {out}")


if __name__ == "__main__":
    main()
