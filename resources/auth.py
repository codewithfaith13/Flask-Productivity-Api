from functools import wraps
from flask import request, session
from flask_restful import Resource

from config import db
from models import User


def login_required(func):
    """Block the route with a 401 if nobody is logged in."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            return {"errors": ["Unauthorized. Please log in."]}, 401
        return func(*args, **kwargs)
    return wrapper


class Signup(Resource):
    def post(self):
        data = request.get_json() or {}
        username = (data.get("username") or "").strip()
        password = data.get("password") or ""
        confirmation = data.get("password_confirmation")

        errors = []
        if not username:
            errors.append("Username is required.")
        if len(password) < 6:
            errors.append("Password must be at least 6 characters.")
        if confirmation is not None and confirmation != password:
            errors.append("Password confirmation does not match.")
        if username and User.query.filter_by(username=username).first():
            errors.append("Username is already taken.")
        if errors:
            return {"errors": errors}, 422

        user = User(username=username)
        user.password_hash = password
        db.session.add(user)
        db.session.commit()

        session["user_id"] = user.id
        return user.to_dict(), 201


class Login(Resource):
    def post(self):
        data = request.get_json() or {}
        username = data.get("username") or ""
        password = data.get("password") or ""

        user = User.query.filter_by(username=username).first()
        if user and user.authenticate(password):
            session["user_id"] = user.id
            return user.to_dict(), 200

        return {"errors": ["Invalid username or password."]}, 401


class Logout(Resource):
    def delete(self):
        session.pop("user_id", None)
        return "", 204


class CheckSession(Resource):
    def get(self):
        user = User.query.get(session.get("user_id"))
        if user:
            return user.to_dict(), 200
        return {"errors": ["Unauthorized. Please log in."]}, 401
