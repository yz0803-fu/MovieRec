# -*- coding: utf-8 -*-
"""认证接口：注册 / 登录 / 登出"""
from flask import Blueprint, request, session
from ..extensions import db
from ..models import User
from . import ok, fail

bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    email = (data.get("email") or "").strip()
    password = data.get("password") or ""
    if not username or not email or len(password) < 6:
        return fail("用户名、邮箱必填且密码至少6位", 400)
    if User.query.filter_by(username=username).first():
        return fail("用户名已存在", 409)
    if User.query.filter_by(email=email).first():
        return fail("邮箱已存在", 409)
    user = User(username=username, email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return ok({"id": user.id, "username": username}, "注册成功")


@bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""
    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        return fail("用户名或密码错误", 401)
    session["user_id"] = user.id
    session["username"] = user.username
    return ok(user.to_dict(), "登录成功")


@bp.post("/logout")
def logout():
    session.clear()
    return ok(message="已登出")


def current_user():
    uid = session.get("user_id")
    return User.query.get(uid) if uid else None
