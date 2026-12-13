# Productivity App Backend

A Flask REST API with session-based authentication. Users can sign up, log in, and manage their own entries (title and content). Each entry belongs to one user, and users cannot view, edit, or delete each other's entries.

## Installation

```bash
git clone https://github.com/malukivictor/Flask-Backend-Productivity-App.git
cd Flask-Backend-Productivity-App
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export FLASK_APP=app.py
flask db upgrade
python seed.py
```

flask db upgrade creates the SQLite database from the migrations. python seed.py is optional. It adds three users (user1, user2, user3, password password123) with five entries each.

## Running

```bash
flask run -p 5555
```

The API runs at http://localhost:5555

## Endpoints

Authentication

- POST /signup: create an account and log in. Body: username (3+ characters), password (8+ characters), optional password_confirmation. Returns the user with 201, or 422 for invalid or duplicate input.
- POST /login: body is username and password. Returns the user with 200, or 401 for wrong credentials.
- DELETE /logout: ends the session. Returns 204.
- GET /check_session: returns the logged-in user with 200, or 401 if not logged in.

Entries (login required, 401 otherwise)

- GET /entries: list your entries, newest first.
- POST /entries: create an entry. Body: title (max 120 characters) and content. Returns 201.
- GET /entries/<id>: get one of your entries.
- PATCH /entries/<id>: update the title and/or content of one of your entries.
- DELETE /entries/<id>: delete one of your entries. Returns 204.

Requesting, editing, or deleting another user's entry returns 404, the same as an entry that does not exist.

Error responses use the format {"errors": ["message"]}.