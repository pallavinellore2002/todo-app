# Todo App Database and Authentication Guide

The application stores accounts and todos in MySQL. The backend reads connection values from the project-root `.env` file through `backend/database.py`.

## Database schema

The current schema is in [`schema.sql`](schema.sql). It creates:

- `users`: account name, unique email, salted password hash, and creation time.
- `todos`: task fields plus `user_id`, which associates each new todo with its owner.

Passwords are stored as salted PBKDF2 hashes in `password_hash`; the application never stores the entered password in plaintext. Todo API queries always filter by the signed-in user's ID.

## New database setup

Run `schema.sql` against MySQL 8. The script creates the example database `todo_dev` and explicitly runs `USE todo_dev;` before creating the tables. Because of that statement, changing `DB_NAME` in `.env` alone does not make the complete script create or use a different database. If you want a different database name, either update the database creation and `USE` statements in `schema.sql`, or select the desired database and execute only the appropriate table statements. Make sure `DB_NAME` in `.env` matches the database where the tables are created.

The `todos.user_id` column is nullable in the schema to support existing installations. The application always supplies a user ID for newly created todos; rows with `user_id IS NULL` are legacy/unassigned rows and are not visible through any signed-in account.

## Upgrade an existing database

`CREATE TABLE IF NOT EXISTS` does not add columns to an existing table. Back up the database first, then apply the following once to the database selected by `DB_NAME` (skip the `ALTER TABLE` statements if the corresponding column, index, or constraint already exists):

```sql
CREATE TABLE IF NOT EXISTS users (
    id INT NOT NULL AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(254) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_users_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

ALTER TABLE todos ADD COLUMN user_id INT NULL AFTER id;
ALTER TABLE todos ADD INDEX idx_todos_user_id (user_id);
ALTER TABLE todos
    ADD CONSTRAINT fk_todos_user
    FOREIGN KEY (user_id) REFERENCES users (id)
    ON DELETE CASCADE;
```

Existing Todo rows remain in the database with `user_id = NULL`; they are intentionally not exposed to new users by default. If you want to keep those tasks in a particular account, first create/sign in to that account, find its `users.id`, back up the database, and then deliberately assign the legacy rows, for example:

```sql
UPDATE todos SET user_id = <account_id> WHERE user_id IS NULL;
```

Replace `<account_id>` with the chosen account's numeric ID. Do not assign legacy tasks to an account unless that is the ownership you intend.

## Connection and session configuration

The backend reads these database variables:

```dotenv
DB_HOST=127.0.0.1
DB_USER=your_mysql_user
DB_PASSWORD=your_mysql_password
DB_NAME=todo_dev
```

Authentication also uses:

```dotenv
SESSION_SECRET=replace-with-a-long-random-secret
SESSION_COOKIE_SECURE=false
```

Generate a private random `SESSION_SECRET` and keep it out of source control. If it is omitted, the backend creates a temporary random key at startup; sessions will be invalidated when the process restarts. Set `SESSION_COOKIE_SECURE=true` when serving the app over HTTPS. Use `false` only for local HTTP development.

The current database connector does not read a `DB_PORT` variable and uses the MySQL connector's default port.

## Table reference

### `users`

| Column | Type | Purpose |
|---|---|---|
| `id` | `INT AUTO_INCREMENT` | Account primary key. |
| `name` | `VARCHAR(100)` | Name entered at signup. |
| `email` | `VARCHAR(254)` | Normalized lowercase email; unique. |
| `password_hash` | `VARCHAR(255)` | Salted PBKDF2-SHA256 hash, never the original password. |
| `created_at` | `DATETIME` | Account creation time. |

### `todos`

| Column | Type | Purpose |
|---|---|---|
| `id` | `INT AUTO_INCREMENT` | Todo primary key. |
| `user_id` | `INT NULL` | Owner account ID; `NULL` only for legacy/unassigned rows. |
| `title` | `VARCHAR(255)` | Task text. |
| `completed` | `TINYINT(1)` | Completion state; defaults to `0`. |
| `created_at` | `DATETIME` | Creation time. |
| `updated_at` | `DATETIME` | Last update time; refreshed by the API during updates. |

## Verify the database connection

With the project's Python environment active and `.env` configured, run this from the project root:

```bash
python -m backend.database
```

A successful connection prints `MySQL connection successful!`. This checks connectivity but does not confirm that both tables and all columns exist.

## Testing and safety

The API integration tests create account and Todo records in the configured database and do not remove all test data. Use a dedicated test database, not a database containing important or production data. Keep `.env` credentials private, and back up the database before migrations or bulk ownership changes.
