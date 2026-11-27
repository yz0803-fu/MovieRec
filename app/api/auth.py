# -*- coding: utf-8 -*-
"""认证接口规划：register / login / logout。"""
from flask import Blueprint
from . import not_implemented

bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@bp.post("/register")
def register():
    return not_implemented("POST /api/auth/register", "账号密码注册，密码使用 werkzeug 哈希存储")


@bp.post("/login")
def login():
    return not_implemented("POST /api/auth/login", "校验密码并写入 Session，错误密码返回 401")


@bp.post("/logout")
def logout():
    return not_implemented("POST /api/auth/logout", "清除 Session，退出登录")
