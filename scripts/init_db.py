# -*- coding: utf-8 -*-
"""从 CSV 初始化 SQLite 数据库
用法: PYTHONPATH=. python scripts/init_db.py

性能说明：演示账号密码统一，哈希只计算一次后复用；所有批量写入使用
bulk_save_objects 避免逐条 ORM add 的开销。
"""
import csv
from pathlib import Path
from werkzeug.security import generate_password_hash
from app import create_app
from app.extensions import db
from app.models import User, Movie, Rating, Tag

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"


def load_csv(name):
    with open(DATA / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    app = create_app()
    with app.app_context():
        db.drop_all()
        db.create_all()

        movies = [Movie(
            id=int(r["id"]), title=r["title"], genres=r["genres"],
            year=int(r["year"]), popularity=0.0,
        ) for r in load_csv("movies.csv")]
        db.session.bulk_save_objects(movies)
        db.session.commit()
        print(f"  电影已入库: {len(movies)}", flush=True)

        # 所有演示账号密码都是 123456，哈希只算一次
        pwd_hash = generate_password_hash("123456")
        users = [User(
            id=int(r["id"]), username=r["username"], email=r["email"],
            password_hash=pwd_hash,
        ) for r in load_csv("users.csv")]
        db.session.bulk_save_objects(users)
        db.session.commit()
        print(f"  用户已入库: {len(users)}", flush=True)

        ratings = [Rating(
            user_id=int(r["user_id"]), movie_id=int(r["movie_id"]),
            score=float(r["score"]),
        ) for r in load_csv("ratings.csv")]
        db.session.bulk_save_objects(ratings)
        db.session.commit()
        print(f"  评分已入库: {len(ratings)}", flush=True)

        tags = [Tag(movie_id=int(r["movie_id"]), tag=r["tag"])
                for r in load_csv("tags.csv")]
        db.session.bulk_save_objects(tags)
        db.session.commit()
        print(f"  标签已入库: {len(tags)}", flush=True)

        # 批量更新电影统计字段（用 SQL 聚合，避免逐条 get）
        from sqlalchemy import text
        db.session.execute(text("""
            UPDATE movies SET
              avg_rating   = COALESCE((SELECT AVG(score) FROM ratings WHERE ratings.movie_id = movies.id), 0),
              rating_count = (SELECT COUNT(*) FROM ratings WHERE ratings.movie_id = movies.id),
              popularity   = (SELECT COUNT(*) FROM ratings WHERE ratings.movie_id = movies.id)
        """))
        db.session.commit()

        print(f"数据库初始化完成: {User.query.count()} 用户, {Movie.query.count()} 电影, "
              f"{Rating.query.count()} 评分, {Tag.query.count()} 标签", flush=True)
        print("演示账号: user1 / 123456", flush=True)


if __name__ == "__main__":
    main()
