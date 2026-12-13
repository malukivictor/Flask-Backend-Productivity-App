from flask import request, session
from flask_restful import Resource
from sqlalchemy.exc import IntegrityError
from config import api, app, db
from models import Entry, User

def user_to_dict(user):
    return {"id": user.id, "username": user.username}

def entry_to_dict(entry):
    return {
        "id": entry.id,
        "title": entry.title,
        "content": entry.content,
        "created_at": entry.created_at.isoformat(),
        "user_id": entry.user_id,
    }

def login_required(fn):
    def wrapper(*args, **kwargs):
        user_id = session.get("user_id")
        user = db.session.get(User, user_id) if user_id else None
        if user is None:
            return {"errors": ["Unauthorized."]}, 401
        return fn(*args, user=user, **kwargs)
    return wrapper

def validate_entry(data, partial=False):
    errors = []
    for field in ("title", "content"):
        if field not in data:
            if not partial:
                errors.append(f"{field.capitalize()} is required.")
            continue
        value = data[field]
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{field.capitalize()} cannot be blank.")
    title = data.get("title")
    if isinstance(title, str) and len(title) > 120:
        errors.append("Title must be 120 characters or fewer.")
    return errors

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

class EntryList(Resource):
    method_decorators = [login_required]

    def get(self, user):
        entries = Entry.query.filter_by(user_id=user.id).order_by(Entry.created_at.desc()).all()
        return [entry_to_dict(e) for e in entries], 200

    def post(self, user):
        data = request.get_json() or {}
        errors = validate_entry(data)
        if errors:
            return {"errors": errors}, 422
        entry = Entry(title=data["title"].strip(), content=data["content"].strip(), user_id=user.id)
        db.session.add(entry)
        db.session.commit()
        return entry_to_dict(entry), 201

class EntryDetail(Resource):
    method_decorators = [login_required]

    def get(self, entry_id, user):
        entry = Entry.query.filter_by(id=entry_id, user_id=user.id).first()
        if entry is None:
            return {"errors": ["Entry not found."]}, 404
        return entry_to_dict(entry), 200

    def patch(self, entry_id, user):
        entry = Entry.query.filter_by(id=entry_id, user_id=user.id).first()
        if entry is None:
            return {"errors": ["Entry not found."]}, 404
        data = request.get_json() or {}
        errors = validate_entry(data, partial=True)
        if errors:
            return {"errors": errors}, 422
        if "title" in data:
            entry.title = data["title"].strip()
        if "content" in data:
            entry.content = data["content"].strip()
        db.session.commit()
        return entry_to_dict(entry), 200

    def delete(self, entry_id, user):
        entry = Entry.query.filter_by(id=entry_id, user_id=user.id).first()
        if entry is None:
            return {"errors": ["Entry not found."]}, 404
        db.session.delete(entry)
        db.session.commit()
        return {}, 204

api.add_resource(Signup, "/signup")
api.add_resource(Login, "/login")
api.add_resource(Logout, "/logout")
api.add_resource(CheckSession, "/check_session")
api.add_resource(EntryList, "/entries")
api.add_resource(EntryDetail, "/entries/<int:entry_id>")

if __name__ == "__main__":
    app.run(port=5555, debug=True)