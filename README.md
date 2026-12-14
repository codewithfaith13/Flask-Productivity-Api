# Flask Productivity API

A secure RESTful backend for a personal notes app, built with Flask. Users can sign up, log in, and create, read, update and delete their own notes. Authentication is session-based, passwords are hashed with Bcrypt, and every notes route is protected so users can only access their own data.

It is designed to work with the `client-with-sessions` React frontend from the [lab starter repo](https://github.com/learn-co-curriculum/flask-c10-summative-lab-sessions-and-jwt-clients).

## Features

- Sign up, log in, log out and session check
- Passwords hashed with Flask-Bcrypt (never stored or returned in plain text)
- Full CRUD for notes, owned by the logged-in user
- Paginated notes list
- Ownership checks: other users' notes return `403 Forbidden`
- Database migrations with Flask-Migrate
- Seed script and pytest test suite

## Tech Stack

Python 3.8+, Flask, Flask-RESTful, Flask-SQLAlchemy, Flask-Migrate, Flask-Bcrypt, SQLite, Faker, pytest

## Installation

```bash
git clone https://github.com/codewithfaith13/Flask-Productivity-Api.git
cd Flask-Productivity-Api
pipenv install
pipenv shell
export FLASK_APP=app.py
flask db upgrade      # create the database tables
python seed.py        # add example users and notes
```

Seeded users: `faith`, `rose` and `amina`, all with the password `password123`.

## Running the App

```bash
flask run -p 5555
```

The API runs at `http://localhost:5555`, which is the port the frontend proxy expects.

Optional: set a real session key with `export SECRET_KEY="your-secret"`.

## Running the Tests

```bash
pytest
```

## Project Structure

```
├── app.py              # registers the routes and starts the app
├── config.py           # app, database, bcrypt, migrate and api setup
├── models.py           # User and Note models
├── seed.py             # example data
├── resources/
│   ├── auth.py         # signup, login, logout, check_session
│   └── notes.py        # notes CRUD routes
├── migrations/         # Flask-Migrate files
├── tests/              # pytest tests
└── Pipfile
```

## Data Models

**User**: `id`, `username` (unique), `password_hash` (hashed, never returned)

**Note**: `id`, `title`, `content`, `category`, `created_at`, `user_id` (foreign key to User)

A user has many notes, and each note belongs to one user.

## API Endpoints

### Authentication

| Method | Endpoint | Description | Success | Errors |
|--------|----------|-------------|---------|--------|
| POST | `/signup` | Create an account and log in. Body: `username`, `password`, optional `password_confirmation` | 201 | 422 |
| POST | `/login` | Log in. Body: `username`, `password` | 200 | 401 |
| DELETE | `/logout` | Log out and clear the session | 204 | none |
| GET | `/check_session` | Get the currently logged-in user | 200 | 401 |

### Notes (login required)

| Method | Endpoint | Description | Success | Errors |
|--------|----------|-------------|---------|--------|
| GET | `/notes?page=1&per_page=5` | Paginated list of your notes, newest first | 200 | 401 |
| POST | `/notes` | Create a note. Body: `title`, `content`, optional `category` | 201 | 401, 422 |
| GET | `/notes/<id>` | Get one of your notes | 200 | 401, 403, 404 |
| PATCH | `/notes/<id>` | Update `title`, `content` and/or `category` | 200 | 401, 403, 404, 422 |
| DELETE | `/notes/<id>` | Delete a note | 204 | 401, 403, 404 |

### Pagination response

```json
{
  "notes": [ { "id": 1, "title": "...", "content": "...", "category": "Work", "created_at": "...", "user_id": 1 } ],
  "page": 1,
  "per_page": 5,
  "total": 12,
  "total_pages": 3
}
```

### Status codes

| Code | Meaning |
|------|---------|
| 200 / 201 / 204 | Success / created / deleted |
| 401 | Not logged in or wrong credentials |
| 403 | The note belongs to another user |
| 404 | Note not found |
| 422 | Invalid or missing data |

Errors are returned as `{"errors": ["message"]}`.

## Example Usage

```bash
# log in and save the session cookie
curl -c cookies.txt -X POST http://localhost:5555/login \
  -H "Content-Type: application/json" \
  -d '{"username": "faith", "password": "password123"}'

# get the first page of notes
curl -b cookies.txt "http://localhost:5555/notes?page=1&per_page=5"

# create a note
curl -b cookies.txt -X POST http://localhost:5555/notes \
  -H "Content-Type: application/json" \
  -d '{"title": "Study", "content": "Review Flask auth", "category": "Study"}'
```

## Author

Faith ([@codewithfaith13](https://github.com/codewithfaith13))
