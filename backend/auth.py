import base64
import binascii
import hashlib
import hmac
import os
import secrets
import time

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from mysql.connector.errors import IntegrityError

from backend.database import get_connection
from backend.models import SigninRequest, SignupRequest

router = APIRouter()

SESSION_COOKIE_NAME = "todo_session"
SESSION_TTL_SECONDS = 60 * 60 * 12
# Configure SESSION_SECRET in .env for sessions to survive backend restarts.
# A random fallback keeps local development usable but invalidates sessions on restart.
SESSION_SECRET = os.getenv("SESSION_SECRET") or secrets.token_urlsafe(32)
SESSION_COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", "false").lower() == "true"
PASSWORD_HASH_ITERATIONS = 310_000


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PASSWORD_HASH_ITERATIONS,
    )
    return f"pbkdf2_sha256${PASSWORD_HASH_ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        algorithm, iterations_text, salt_hex, digest_hex = stored_hash.split("$", 3)
        if algorithm != "pbkdf2_sha256":
            return False
        iterations = int(iterations_text)
        salt = bytes.fromhex(salt_hex)
        expected_digest = bytes.fromhex(digest_hex)
        candidate_digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            iterations,
        )
        return hmac.compare_digest(candidate_digest, expected_digest)
    except (ValueError, TypeError):
        return False


def _encode_urlsafe(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")


def _decode_urlsafe(value: str) -> bytes:
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))


def create_session_token(user_id: int) -> str:
    expires_at = int(time.time()) + SESSION_TTL_SECONDS
    payload = f"{user_id}:{expires_at}".encode("ascii")
    signature = hmac.new(SESSION_SECRET.encode("utf-8"), payload, hashlib.sha256).digest()
    return f"{_encode_urlsafe(payload)}.{_encode_urlsafe(signature)}"


def get_session_user_id(token: str | None) -> int | None:
    if not token:
        return None

    try:
        payload_part, signature_part = token.split(".", 1)
        payload = _decode_urlsafe(payload_part)
        provided_signature = _decode_urlsafe(signature_part)
        expected_signature = hmac.new(
            SESSION_SECRET.encode("utf-8"),
            payload,
            hashlib.sha256,
        ).digest()
        if not hmac.compare_digest(provided_signature, expected_signature):
            return None

        user_id_text, expires_at_text = payload.decode("ascii").split(":", 1)
        user_id = int(user_id_text)
        expires_at = int(expires_at_text)
        if user_id <= 0 or expires_at <= int(time.time()):
            return None
        return user_id
    except (ValueError, UnicodeDecodeError, binascii.Error):
        return None


def public_user(user: dict) -> dict:
    return {
        "id": user["id"],
        "name": user["name"],
        "email": user["email"],
    }


def get_current_user(request: Request) -> dict:
    user_id = get_session_user_id(request.cookies.get(SESSION_COOKIE_NAME))
    if user_id is None:
        raise HTTPException(status_code=401, detail="Sign in is required")

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT id, name, email FROM users WHERE id = %s",
            (user_id,),
        )
        user = cursor.fetchone()
    finally:
        cursor.close()
        connection.close()

    if user is None:
        raise HTTPException(status_code=401, detail="Sign in is required")
    return user


def set_session_cookie(response: Response, user_id: int) -> None:
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=create_session_token(user_id),
        max_age=SESSION_TTL_SECONDS,
        httponly=True,
        secure=SESSION_COOKIE_SECURE,
        samesite="lax",
        path="/",
    )


@router.post("/api/auth/signup", status_code=201)
def signup(payload: SignupRequest):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id FROM users WHERE email = %s", (payload.email,))
        if cursor.fetchone() is not None:
            raise HTTPException(status_code=409, detail="An account with this email already exists")

        cursor.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)",
            (payload.name, payload.email, hash_password(payload.password)),
        )
        connection.commit()
        user_id = cursor.lastrowid
        cursor.execute(
            "SELECT id, name, email FROM users WHERE id = %s",
            (user_id,),
        )
        user = cursor.fetchone()
        return {"message": "Account created. Please sign in.", "user": public_user(user)}
    except IntegrityError:
        connection.rollback()
        raise HTTPException(status_code=409, detail="An account with this email already exists")
    finally:
        cursor.close()
        connection.close()


@router.post("/api/auth/signin")
def signin(payload: SigninRequest, response: Response):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT id, name, email, password_hash FROM users WHERE email = %s",
            (payload.email,),
        )
        user = cursor.fetchone()
    finally:
        cursor.close()
        connection.close()

    if user is None or not verify_password(payload.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    set_session_cookie(response, user["id"])
    return {"message": "Signed in successfully", "user": public_user(user)}


@router.post("/api/auth/logout")
def logout(response: Response):
    response.delete_cookie(
        key=SESSION_COOKIE_NAME,
        httponly=True,
        secure=SESSION_COOKIE_SECURE,
        samesite="lax",
        path="/",
    )
    return {"message": "Signed out successfully"}


@router.get("/api/auth/me")
def current_user(user: dict = Depends(get_current_user)):
    return {"user": public_user(user)}
