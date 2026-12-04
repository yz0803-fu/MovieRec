# -*- coding: utf-8 -*-
"""生成 MovieLens 风格样本数据：users / movies / ratings / tags
用户与电影按类型偏好生成评分，使协同过滤算法有真实可学的模式。
用法: python scripts/generate_data.py [--users 1000] [--movies 1000] [--ratings 100000]
"""
import argparse
import csv
import random
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"
DATA.mkdir(exist_ok=True)

GENRES = ["Action", "Adventure", "Animation", "Comedy", "Drama", "Horror",
          "Romance", "Sci-Fi", "Thriller", "Documentary", "Musical", "War"]

# 真实电影标题（标题 | 类型 | 年份），其余用生成器补足
SEED_MOVIES = [
    ("Toy Story (1995)", "Animation|Adventure|Comedy", 1995),
    ("Jumanji (1995)", "Adventure|Fantasy", 1995),
    ("Grumpier Old Men (1995)", "Comedy|Romance", 1995),
    ("Waiting to Exhale (1995)", "Comedy|Drama", 1995),
    ("Father of the Bride Part II (1995)", "Comedy", 1995),
    ("Heat (1995)", "Action|Crime|Thriller", 1995),
    ("Sabrina (1995)", "Comedy|Romance", 1995),
    ("Tom and Huck (1995)", "Adventure|Children", 1995),
    ("Sudden Death (1995)", "Action", 1995),
    ("GoldenEye (1995)", "Action|Adventure|Thriller", 1995),
    ("The Shawshank Redemption (1994)", "Drama", 1994),
    ("The Godfather (1972)", "Crime|Drama", 1972),
    ("Pulp Fiction (1994)", "Crime|Drama|Thriller", 1994),
    ("Forrest Gump (1994)", "Comedy|Drama|Romance", 1994),
    ("Inception (2010)", "Action|Sci-Fi|Thriller", 2010),
    ("The Dark Knight (2008)", "Action|Crime|Drama|Thriller", 2008),
    ("Interstellar (2014)", "Adventure|Drama|Sci-Fi", 2014),
    ("The Matrix (1999)", "Action|Sci-Fi", 1999),
    ("Fight Club (1999)", "Drama|Thriller", 1999),
    ("Goodfellas (1990)", "Crime|Drama", 1990),
    ("The Silence of the Lambs (1991)", "Drama|Thriller", 1991),
    ("Schindler's List (1993)", "Drama|War", 1993),
    ("Saving Private Ryan (1998)", "Drama|War", 1998),
    ("Titanic (1997)", "Drama|Romance", 1997),
    ("Avatar (2009)", "Action|Adventure|Sci-Fi", 2009),
    ("Star Wars: Episode IV (1977)", "Action|Adventure|Sci-Fi", 1977),
    ("Star Wars: Episode V (1980)", "Action|Adventure|Sci-Fi", 1980),
    ("The Lord of the Rings: The Fellowship (2001)", "Adventure|Drama|Fantasy", 2001),
    ("Harry Potter and the Sorcerer's Stone (2001)", "Adventure|Children|Fantasy", 2001),
    ("Jurassic Park (1993)", "Adventure|Sci-Fi|Thriller", 1993),
    ("Back to the Future (1985)", "Adventure|Comedy|Sci-Fi", 1985),
    ("Groundhog Day (1993)", "Comedy|Romance", 1993),
    ("When Harry Met Sally (1989)", "Comedy|Romance", 1989),
    ("Sleepless in Seattle (1993)", "Comedy|Drama|Romance", 1993),
    ("Notting Hill (1999)", "Comedy|Romance", 1999),
    ("Braveheart (1995)", "Action|Drama|War", 1995),
    ("Gladiator (2000)", "Action|Drama|War", 2000),
    ("The Lion King (1994)", "Animation|Adventure|Musical", 1994),
    ("Beauty and the Beast (1991)", "Animation|Musical|Romance", 1991),
    ("Aladdin (1992)", "Animation|Adventure|Comedy", 1992),
    ("The Shining (1980)", "Drama|Horror", 1980),
    ("Psycho (1960)", "Horror|Thriller", 1960),
    ("Halloween (1978)", "Horror|Thriller", 1978),
    ("The Exorcist (1973)", "Horror", 1973),
    ("Casablanca (1942)", "Drama|Romance|War", 1942),
    ("Citizen Kane (1941)", "Drama", 1941),
    ("Singin' in the Rain (1952)", "Comedy|Musical|Romance", 1952),
    ("West Side Story (1961)", "Drama|Musical|Romance", 1961),
    ("Amadeus (1984)", "Drama|Musical", 1984),
]

MOVIE_SUFFIXES = ["Chronicles", "Legacy", "Reborn", "Origins", "Forever", "Nights",
                  "Diaries", "Horizon", "Chapter II", "The Return", "Renaissance",
                  "Ultimate", "Protocol", "Paradox", "Echoes", "Frontier"]


def generate(n_users=1000, n_movies=1000, n_ratings=100000, seed=42):
    rnd = random.Random(seed)
    # 电影
    movies = []
    for idx in range(1, n_movies + 1):
        if idx <= len(SEED_MOVIES):
            title, genres, year = SEED_MOVIES[idx - 1]
        else:
            base = rnd.choice(SEED_MOVIES)[0].split(" (")[0]
            title = f"{base}: {rnd.choice(MOVIE_SUFFIXES)} ({rnd.randint(1985, 2020)})"
            genres = "|".join(rnd.sample(GENRES, rnd.randint(1, 3)))
            year = rnd.randint(1985, 2020)
        movies.append({"id": idx, "title": title, "genres": genres, "year": year})

    # 用户偏好向量：每个用户对若干类型有偏好强度
    user_prefs = []
    for u in range(1, n_users + 1):
        prefs = {g: rnd.uniform(0.2, 1.0) if rnd.random() < 0.35 else rnd.uniform(0, 0.3)
                 for g in GENRES}
        user_prefs.append(prefs)

    # 评分：每个用户按偏好概率挑选电影，评分与偏好正相关 + 噪声
    ratings = []
    seen = set()
    # 保证每个用户至少 5 条评分（避免过多冷启动）
    per_user = max(5, n_ratings // n_users)
    for u in range(1, n_users + 1):
        prefs = user_prefs[u - 1]
        candidates = rnd.sample(range(1, n_movies + 1), min(per_user + 20, n_movies))
        count = 0
        for mid in candidates:
            if count >= per_user:
                break
            movie = movies[mid - 1]
            gs = movie["genres"].split("|")
            affinity = sum(prefs.get(g, 0) for g in gs) / len(gs)
            # 偏好越高越可能评分
            if rnd.random() > 0.25 + affinity * 0.7:
                continue
            if (u, mid) in seen:
                continue
            seen.add((u, mid))
            score = 1.0 + 4.0 * min(1.0, max(0.0, affinity + rnd.gauss(0, 0.18)))
            score = round(min(5.0, max(1.0, score)) * 2) / 2  # 0.5 粒度
            ratings.append({"user_id": u, "movie_id": mid, "score": score})
            count += 1

    # 标签
    tags = []
    for mid, movie in enumerate(movies, start=1):
        for tag in rnd.sample(GENRES, rnd.randint(1, 3)):
            tags.append({"movie_id": mid, "tag": tag})
        if rnd.random() < 0.2:
            tags.append({"movie_id": mid, "tag": "Cult Classic"})

    return movies, ratings, tags


def write_csv(path, fields, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--users", type=int, default=1000)
    p.add_argument("--movies", type=int, default=1000)
    p.add_argument("--ratings", type=int, default=100000)
    args = p.parse_args()

    movies, ratings, tags = generate(args.users, args.movies, args.ratings)
    write_csv(DATA / "movies.csv", ["id", "title", "genres", "year"], movies)
    write_csv(DATA / "ratings.csv", ["user_id", "movie_id", "score"], ratings)
    write_csv(DATA / "tags.csv", ["movie_id", "tag"], tags)
    # 用户文件（无密码，演示账号在 init_db 中生成）
    users = [{"id": u, "username": f"user{u}", "email": f"user{u}@example.com"}
             for u in range(1, args.users + 1)]
    write_csv(DATA / "users.csv", ["id", "username", "email"], users)
    print(f"生成完成: {len(users)} 用户, {len(movies)} 电影, {len(ratings)} 评分, {len(tags)} 标签")
    print(f"数据目录: {DATA}")


if __name__ == "__main__":
    main()
