from flask import request, session
from flask_restful import Resource
from sqlalchemy.exc import IntegrityError

from config import api, app, db
from models import User


def user_to_dict(user):
    return {"id": user.id, "username": user.username}


class Signup(Resource):
    def post(self):
        data = request.get_json() or {}
        username = (data.get("username") or "").strip()
        password = data.get("password") or ""
        confirmation = data.get("password_confirmation")

        errors = []
        if len(username) < 3:
            errors.append("Username must be at least 3 characters.")
        if len(password) < 8:
            errors.append("Password must be at least 8 characters.")
        if confirmation is not None and confirmation != password:
            errors.append("Password confirmation does not match.")
        if errors:
            return {"errors": errors}, 422

        user = User(username=username)
        user.password_hash = password
        db.session.add(user)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return {"errors": ["Username already taken."]}, 422

        session["user_id"] = user.id
        return user_to_dict(user), 201


class Login(Resource):
    def post(self):
        data = request.get_json() or {}
        user = User.query.filter_by(username=data.get("username")).first()

        if user is None or not user.authenticate(data.get("password") or ""):
            return {"errors": ["Invalid username or password."]}, 401

        session["user_id"] = user.id
        return user_to_dict(user), 200


class Logout(Resource):
    def delete(self):
        session.pop("user_id", None)
        return {}, 204


class CheckSession(Resource):
    def get(self):
        user_id = session.get("user_id")
        user = db.session.get(User, user_id) if user_id else None

        if user is None:
            return {"errors": ["Unauthorized."]}, 401
        return user_to_dict(user), 200


api.add_resource(Signup, "/signup")
api.add_resource(Login, "/login")
api.add_resource(Logout, "/logout")
api.add_resource(CheckSession, "/check_session")


if __name__ == "__main__":
    app.run(port=5555, debug=True)