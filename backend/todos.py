from fastapi import APIRouter, Depends, HTTPException

from backend.auth import get_current_user
from backend.database import get_connection
from backend.models import TodoCreate, TodoUpdate

router = APIRouter()


@router.get("/api/todos")
def get_todos(user: dict = Depends(get_current_user)):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT id, title, completed, created_at, updated_at
            FROM todos
            WHERE user_id = %s
            ORDER BY id ASC
            """,
            (user["id"],),
        )
        todos = cursor.fetchall()
        for todo in todos:
            todo["completed"] = bool(todo["completed"])
        return todos
    finally:
        cursor.close()
        connection.close()


@router.post("/api/todos")
def create_todo(todo: TodoCreate, user: dict = Depends(get_current_user)):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            "INSERT INTO todos (user_id, title) VALUES (%s, %s)",
            (user["id"], todo.title),
        )
        connection.commit()
        todo_id = cursor.lastrowid
        cursor.execute(
            """
            SELECT id, title, completed, created_at, updated_at
            FROM todos
            WHERE id = %s AND user_id = %s
            """,
            (todo_id, user["id"]),
        )
        created_todo = cursor.fetchone()
        created_todo["completed"] = bool(created_todo["completed"])
        return created_todo
    finally:
        cursor.close()
        connection.close()


@router.put("/api/todos/{todo_id}")
def update_todo(todo_id: int, todo: TodoUpdate, user: dict = Depends(get_current_user)):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT id, title, completed, created_at, updated_at
            FROM todos
            WHERE id = %s AND user_id = %s
            """,
            (todo_id, user["id"]),
        )
        existing_todo = cursor.fetchone()
        if existing_todo is None:
            raise HTTPException(status_code=404, detail="Todo not found")

        new_title = todo.title if todo.title is not None else existing_todo["title"]
        new_completed = todo.completed if todo.completed is not None else existing_todo["completed"]
        cursor.execute(
            """
            UPDATE todos
            SET title = %s,
                completed = %s,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = %s AND user_id = %s
            """,
            (new_title, new_completed, todo_id, user["id"]),
        )
        connection.commit()
        cursor.execute(
            """
            SELECT id, title, completed, created_at, updated_at
            FROM todos
            WHERE id = %s AND user_id = %s
            """,
            (todo_id, user["id"]),
        )
        updated_todo = cursor.fetchone()
        updated_todo["completed"] = bool(updated_todo["completed"])
        return updated_todo
    finally:
        cursor.close()
        connection.close()


@router.delete("/api/todos/{todo_id}")
def delete_todo(todo_id: int, user: dict = Depends(get_current_user)):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT id, title, completed, created_at, updated_at
            FROM todos
            WHERE id = %s AND user_id = %s
            """,
            (todo_id, user["id"]),
        )
        existing_todo = cursor.fetchone()
        if existing_todo is None:
            raise HTTPException(status_code=404, detail="Todo not found")

        cursor.execute(
            "DELETE FROM todos WHERE id = %s AND user_id = %s",
            (todo_id, user["id"]),
        )
        connection.commit()
        return {
            "message": "Todo deleted successfully",
            "deleted_todo": existing_todo,
        }
    finally:
        cursor.close()
        connection.close()
