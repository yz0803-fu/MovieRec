# -*- coding: utf-8 -*-
"""第一周数据模型：users / movies / ratings / tags / recommend_logs。

本周只完成表结构与实体关系设计，不写业务逻辑。
"""
from datetime import datetime
from .extensions import db


class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    ratings = db.relationship("Rating", backref="user", cascade="all, delete-orphan")

    def to_dict(self):
        return {"id": self.id, "username": self.username, "email": self.email}


class Movie(db.Model):
    __tablename__ = "movies"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False, index=True)
    genres = db.Column(db.String(200), default="")
    year = db.Column(db.Integer)
    popularity = db.Column(db.Float, default=0.0)
    avg_rating = db.Column(db.Float, default=0.0)
    rating_count = db.Column(db.Integer, default=0)
    ratings = db.relationship("Rating", backref="movie", cascade="all, delete-orphan")
    tags = db.relationship("Tag", backref="movie", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "genres": self.genres,
            "year": self.year,
            "avg_rating": round(self.avg_rating, 2),
            "rating_count": self.rating_count,
        }


class Rating(db.Model):
    __tablename__ = "ratings"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    movie_id = db.Column(db.Integer, db.ForeignKey("movies.id"), nullable=False)
    score = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    __table_args__ = (
        db.UniqueConstraint("user_id", "movie_id", name="uq_user_movie"),
    )


class Tag(db.Model):
    __tablename__ = "tags"
    id = db.Column(db.Integer, primary_key=True)
    movie_id = db.Column(db.Integer, db.ForeignKey("movies.id"), nullable=False)
    tag = db.Column(db.String(64), nullable=False)


class RecommendLog(db.Model):
    __tablename__ = "recommend_logs"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    algorithm = db.Column(db.String(32))
    movie_ids = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
