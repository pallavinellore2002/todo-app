# Todo App

A full-stack Todo application built with a FastAPI backend, MySQL database, and HTML/CSS/JavaScript frontend. Users create an account, sign in, and manage todos that are private to their account.

## Features

- Signup with name, email, and password
- Signin and signout using an HTTP-only session cookie
- Passwords stored as salted hashes, not plaintext
- Todo API routes require authentication
- Each account can see and change only its own todos
- Create, view, edit, complete, and delete todos
- Completed and pending counts
- MySQL persistence

## Technology

- Python 3.10+, FastAPI, Uvicorn, Pydantic
- MySQL 8 and `mysql-connector-python`
- HTML, CSS, and JavaScript
- pytest and FastAPI TestClient

## Setup

1. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Create the database and tables using [`schema.sql`](schema.sql), or follow the migration steps in [`database.md`](database.md) if the `todos` table already exists.

3. Configure the project-root `.env` file:

   ```dotenv
   DB_HOST=127.0.0.1
   DB_USER=your_mysql_user
   DB_PASSWORD=your_mysql_password
   DB_NAME=todo_dev
   SESSION_SECRET=replace-with-a-long-random-secret
   SESSION_COOKIE_SECURE=false
   ```

   Keep actual credentials private. `SESSION_COOKIE_SECURE=false` is for local HTTP only; set it to `true` behind HTTPS. If `SESSION_SECRET` is omitted, a temporary key is generated and sessions expire when the backend restarts.

4. Start the API from the project root:

   ```bash
   uvicorn backend.main:app --reload
   ```

5. In a second terminal, serve the frontend from the project root:

   ```bash
   python -m http.server 5501 --directory frontend
   ```

6. Open `http://127.0.0.1:5501/signup/`, create an account, then sign in at `/signin/`. Successful signin opens `/todo-app/`. Opening `/todo-app/` while signed out redirects to `/signin/`.

## API and database documentation

- [`API.md`](API.md): auth and Todo endpoints, responses, and session behavior.
- [`database.md`](database.md): schema, existing-database migration, credentials, and test-database guidance.
- [`ENTITY.md`](ENTITY.md): account and Todo data fields.
- Interactive FastAPI docs: `http://127.0.0.1:8000/docs`.

## Tests

The tests use the database configured in `.env` and create records. Configure a separate test database before running:

```bash
pytest
```
