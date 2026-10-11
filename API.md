# Todo API Reference

This document describes the FastAPI application backed by MySQL.

- **Local API base URL:** `http://127.0.0.1:8000`
- **Frontend origin allowed by CORS:** `http://127.0.0.1:5500` and `http://127.0.0.1:5501`
- **Request/response format:** JSON
- **Authentication:** Signed, HTTP-only session cookie (`todo_session`); all Todo endpoints require sign-in.
- **FastAPI-generated documentation:** `GET /docs` (Swagger UI), `GET /redoc` (ReDoc), and `GET /openapi.json` (OpenAPI schema).

The browser must send credentials (`credentials: "include"`) for signin and authenticated requests. Do not store passwords or session tokens in local storage.

## Public endpoint

### API status

`GET /`

Returns `{"message":"Todo API is running"}` with `200 OK`. This endpoint does not require authentication.

FastAPI also serves the generated documentation endpoints listed above; they do not require authentication.

## Authentication endpoints

### Sign up

`POST /api/auth/signup`

Creates an account; it does **not** sign the user in. On success, the frontend redirects the user to the signin page.

```json
{
  "name": "Alex Morgan",
  "email": "alex@example.com",
  "password": "a-long-password"
}
```

Rules: name must contain 1–100 characters and cannot be blank after trimming; email receives basic format validation and is trimmed and normalized to lowercase. This check does not verify that a mailbox exists or can receive mail. Password must contain 8–128 characters. The backend stores a salted PBKDF2 hash, never the plaintext password.

**Success — `201 Created`**

```json
{
  "message": "Account created. Please sign in.",
  "user": {
    "id": 1,
    "name": "Alex Morgan",
    "email": "alex@example.com"
  }
}
```

A duplicate email returns `409 Conflict`. Invalid fields return `422 Unprocessable Entity`.

### Sign in

`POST /api/auth/signin`

```json
{
  "email": "alex@example.com",
  "password": "a-long-password"
}
```

On success, the server sets the `todo_session` cookie with `HttpOnly`, `SameSite=Lax`, and a 12-hour lifetime. The cookie is not readable by frontend JavaScript. A wrong email/password pair returns `401 Unauthorized` with a generic message.

**Success — `200 OK`**

```json
{
  "message": "Signed in successfully",
  "user": {
    "id": 1,
    "name": "Alex Morgan",
    "email": "alex@example.com"
  }
}
```

### Check current session

`GET /api/auth/me`

Returns the signed-in account. Returns `401 Unauthorized` when there is no valid session.

### Sign out

`POST /api/auth/logout`

Clears the browser's session cookie and returns `200 OK`.

## Todo endpoints (sign-in required)

Todos are private to their owner. Attempts to access another user's Todo return `404`, just like an ID that does not exist.

### List todos

`GET /api/todos`

Returns the signed-in user's todos, ordered by ID ascending. Empty list: `[]`.

**Success — `200 OK`**

```json
[
  {
    "id": 1,
    "title": "Learn FastAPI",
    "completed": false,
    "created_at": "2026-10-05T09:00:00",
    "updated_at": "2026-10-05T09:00:00"
  }
]
```

### Create a todo

`POST /api/todos`

```json
{
  "title": "Learn FastAPI"
}
```

The API rejects a title that is empty or whitespace only with `422 Unprocessable Entity`. The request model enforces a maximum title length of 255 characters. The signed-in user's ID is assigned by the backend; new todos default to `completed: false`.

**Success — `200 OK`**: returns the created Todo object.

### Update a todo

`PUT /api/todos/{todo_id}`

Accepts either or both fields; omitted or `null` fields retain their existing values. When `completed` is provided, it must be a JSON boolean; strict validation rejects values such as `"true"` or `1` rather than coercing them.

```json
{
  "title": "Read the FastAPI guide",
  "completed": true
}
```

**Success — `200 OK`**: returns the updated Todo object. `created_at` remains unchanged and `updated_at` is refreshed.

**Not found — `404 Not Found`**

```json
{"detail":"Todo not found"}
```

The create and update request models enforce a maximum title length of 255 characters. Empty or whitespace-only titles are also rejected with `422 Unprocessable Entity`. The database column is `VARCHAR(255)`, matching the API validation limit.

### Delete a todo

`DELETE /api/todos/{todo_id}`

**Success — `200 OK`**: returns a success message and the deleted Todo in `deleted_todo`.

## Todo object

| Field | Type | Description |
|---|---|---|
| `id` | integer | MySQL-generated identifier. |
| `title` | string | Todo text (database column limit: 255 characters). |
| `completed` | boolean | Completion state; defaults to `false`. |
| `created_at` | date-time string | Creation time. |
| `updated_at` | date-time string | Last update time. |

## Common status codes

| Status | Meaning |
|---|---|
| `200 OK` | Successful signin, session lookup, signout, or Todo operation. |
| `201 Created` | Account successfully created; the user must sign in separately. |
| `401 Unauthorized` | Signin required, session expired/invalid, or credentials incorrect. |
| `404 Not Found` | Todo ID does not exist for the signed-in user. |
| `409 Conflict` | An account already exists for the email address. |
| `422 Unprocessable Entity` | Invalid request body or path parameter. |
| `500 Internal Server Error` | Possible unexpected database/server failure; no custom database-error response is defined. |

## Session and browser notes

- Configure a stable, private `SESSION_SECRET` in the backend environment. If omitted, the backend generates a temporary key at process start, so existing sessions become invalid after a restart.
- For HTTPS deployment set `SESSION_COOKIE_SECURE=true`; keep it `false` only for local HTTP development.
- The Todo page at `/todo-app/` stays hidden while the frontend checks `/api/auth/me`, and redirects to `/signin/` when signed out. The backend independently protects every Todo API route, so hiding the page is not the only access control.
- CORS allows `http://127.0.0.1:5500` and `http://127.0.0.1:5501`; update the backend allowlist if the frontend uses a different origin.
