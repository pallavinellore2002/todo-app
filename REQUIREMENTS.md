# Todo App Requirements

## 1. Sign Up

### User Story
As a new user, I want to create an account so that I can sign in to my Todo app.

### Expected Behavior
- Signup asks for name, email, and password.
- Name must not be blank; email must be valid and unique.
- Password must contain at least 8 and at most 128 characters.
- The password is stored as a salted hash, never as plaintext.
- A successful signup displays the signin page; signup alone does not open the Todo page.

### Failure Cases
- Missing or invalid signup fields.
- Email already registered.
- Database unavailable.

## 2. Sign In and Sign Out

### User Story
As a registered user, I want to sign in with my email and password so only my authenticated session can access my todos.

### Expected Behavior
- Signin asks for email and password.
- Signin succeeds only when the password matches the account's stored password hash.
- Successful signin creates a secure HTTP-only session cookie and opens the Todo page.
- Incorrect credentials do not grant access.
- Signout clears the browser's session cookie.

### Failure Cases
- Incorrect email/password pair.
- Expired, missing, or invalid session.
- Database unavailable.

## 3. Protect the Todo App and Data

### Expected Behavior
- The Todo page remains hidden while the frontend checks the session.
- If no valid session exists, the user is redirected to signin.
- Todo API endpoints independently require a valid session; frontend hiding is not the security boundary.
- Each account can access only its own todos. A different account cannot read, edit, or delete another user's todo.

## 4. Create a Todo

### User Story
As a signed-in user, I want to create a todo so that I can keep track of a task I need to complete.

### Expected Behavior
- The user enters a todo title.
- The system creates the todo for the signed-in user.
- The system assigns a unique ID.
- The system sets `completed` to `false` by default.
- The system generates `created_at` and `updated_at`.
- The newly created todo is stored in MySQL.

### Failure Cases
- The title is missing, empty, whitespace-only, or not a string.
- The database is unavailable.

## 5. View Todos

### User Story
As a signed-in user, I want to see my todos so that I can know which tasks I need to complete.

### Expected Behavior
- The system returns only todos owned by the signed-in user.
- Each todo contains `id`, `title`, `completed`, `created_at`, and `updated_at`.
- Todos are returned in ascending ID order.

### Failure Cases
- Missing/invalid session.
- The database is unavailable or a query fails.

## 6. Edit a Todo

### User Story
As a signed-in user, I want to edit a todo so that I can correct or update a task I own.

### Expected Behavior
- The user can update the title and/or completed status.
- Updating either field alone preserves the other field.
- `updated_at` changes; `created_at` remains unchanged.
- Todos owned by another account are not editable.

### Failure Cases
- The todo does not exist for the signed-in user.
- The title or completed value is invalid.
- The database is unavailable.

## 7. Mark a Todo as Done

### User Story
As a signed-in user, I want to mark a todo as completed or pending.

### Expected Behavior
- The user can change `completed` from `false` to `true` and back.
- The title remains unchanged when only completion status changes.
- `updated_at` changes when the status changes.

### Failure Cases
- The todo does not exist for the signed-in user.
- The completed value is not a boolean.
- The database is unavailable.

## 8. Delete a Todo

### User Story
As a signed-in user, I want to delete a todo I own when I no longer need it.

### Expected Behavior
- The selected todo is removed from the database.
- It no longer appears when the user's todos are retrieved.
- The user receives confirmation that the todo was deleted.

### Failure Cases
- The todo does not exist for the signed-in user.
- The database is unavailable.
