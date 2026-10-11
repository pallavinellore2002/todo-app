# Application Entities

## User

A User is an account that can sign in and manage private todos.

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | `INT` | Yes | MySQL-generated account identifier. |
| `name` | `VARCHAR(100)` | Yes | Display name supplied at signup. |
| `email` | `VARCHAR(254)` | Yes | Normalized lowercase email; unique across accounts. |
| `password_hash` | `VARCHAR(255)` | Yes | Salted PBKDF2-SHA256 hash; plaintext passwords are never stored. |
| `created_at` | `DATETIME` | Yes | Account creation timestamp. |

Signup requires a nonblank name, a valid email address, and a password from 8 to 128 characters. Signin checks the entered password against the stored hash. The backend sends the browser a signed, HTTP-only session cookie after successful signin.

## Todo

A Todo represents a task belonging to one signed-in user.

| Field | Type | Required | Default / description |
|---|---|---|---|
| `id` | `INT` | Yes | MySQL-generated unique Todo identifier. |
| `user_id` | `INT` | New todos: yes | Owner's `users.id`. Nullable in the schema only to retain old unassigned rows during migration. |
| `title` | `VARCHAR(255)` | Yes | Task description. |
| `completed` | `TINYINT(1)` | Yes | Stored as `0` or `1` in MySQL; the API represents it as a JSON boolean. New todos default to `false`. |
| `created_at` | `DATETIME` | Yes | Generated when created; not changed by edits. |
| `updated_at` | `DATETIME` | Yes | Generated on creation and refreshed on update. |

New todos always receive the current user's ID. Every Todo API query is scoped to that owner. Legacy rows with `user_id = NULL` are kept in the database but are not returned to any account unless an administrator deliberately assigns them.

## Relationships

- A User can own multiple Todos.
- Each newly created Todo belongs to exactly one User.
- Deleting a user cascades to their owned Todos at the database level, although the current API does not provide an account-deletion endpoint.
