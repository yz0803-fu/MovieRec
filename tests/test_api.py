# -*- coding: utf-8 -*-
"""API 集成测试"""
import pytest
from app import create_app
from app.extensions import db
from app.models import User, Movie, Rating
from config import TestConfig


@pytest.fixture
def client():
    app = create_app(TestConfig)
    with app.app_context():
        u = User(username="testuser", email="test@example.com")
        u.set_password("123456")
        db.session.add(u)
        db.session.flush()
        for i in range(1, 6):
            db.session.add(Movie(id=i, title=f"Movie {i}", genres="Drama", year=2000,
                                 popularity=i, avg_rating=4.0, rating_count=i))
        db.session.commit()
        # 用户评分
        for i in range(1, 6):
            db.session.add(Rating(user_id=u.id, movie_id=i, score=float(i)))
        db.session.commit()
    with app.test_client() as c:
        yield c


def login(client):
    r = client.post("/api/auth/login", json={"username": "testuser", "password": "123456"})
    assert r.get_json()["code"] == 200


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json()["status"] == "ok"


def test_register_login_logout(client):
    r = client.post("/api/auth/register", json={
        "username": "newuser", "email": "new@example.com", "password": "123456"
    })
    assert r.get_json()["code"] == 200
    r = client.post("/api/auth/register", json={
        "username": "newuser", "email": "new2@example.com", "password": "123456"
    })
    assert r.get_json()["code"] == 409
    r = client.post("/api/auth/login", json={"username": "testuser", "password": "wrong"})
    assert r.get_json()["code"] == 401
    login(client)
    r = client.post("/api/auth/logout")
    assert r.get_json()["code"] == 200


def test_movies_list_search_detail(client):
    r = client.get("/api/movies")
    assert r.get_json()["code"] == 200
    assert len(r.get_json()["data"]["items"]) == 5
    r = client.get("/api/movies?q=Movie 1")
    assert len(r.get_json()["data"]) >= 1
    r = client.get("/api/movies/1")
    assert r.get_json()["data"]["title"] == "Movie 1"
    r = client.get("/api/movies/999")
    assert r.get_json()["code"] == 404


def test_rating_requires_login(client):
    r = client.post("/api/ratings", json={"movie_id": 1, "score": 5})
    assert r.get_json()["code"] == 401


def test_rating_submit_and_update(client):
    login(client)
    r = client.post("/api/ratings", json={"movie_id": 1, "score": 5})
    assert r.get_json()["code"] == 200
    r = client.post("/api/ratings", json={"movie_id": 1, "score": 6})
    assert r.get_json()["code"] == 400
    r = client.put("/api/ratings/1", json={"score": 4})
    assert r.get_json()["code"] == 200
    r = client.get("/api/ratings/me")
    assert r.get_json()["code"] == 200
    assert len(r.get_json()["data"]) >= 1


def test_recommend_flow(client):
    login(client)
    r = client.get("/api/recommend?n=3")
    assert r.get_json()["code"] == 200
    assert len(r.get_json()["data"]["items"]) <= 3
    r = client.get("/api/recommend/popular?n=3")
    assert r.get_json()["code"] == 200
    r = client.post("/api/recommend/feedback", json={"movie_id": 1, "feedback": "like"})
    assert r.get_json()["code"] == 200
