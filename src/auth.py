from typing import Optional
import bcrypt

from . import db
from .security_utils import sanitize_input, is_valid_email


def hash_password(password: str) -> bytes:
    if not password or len(password) < 8:
        raise ValueError("Password must be at least 8 characters long")
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password.encode("utf-8"), salt)


def verify_password(password: str, hashed: bytes) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), hashed)
    except Exception:
        return False


def create_user(username: str, email: str, password: str, role: str = "user") -> int:
    username_s = sanitize_input(username)
    email_s = sanitize_input(email)
    if not username_s or not is_valid_email(email_s):
        raise ValueError("Invalid username or email")
    password_hash = hash_password(password)
    last_id = db.execute_write(
        "INSERT INTO users (username, email, password, role) VALUES (?, ?, ?, ?)",
        (username_s, email_s, password_hash.decode("utf-8"), role),
    )
    return last_id


def authenticate_user(username: str, password: str) -> bool:
    username_s = sanitize_input(username)
    user_row = db.fetchone("SELECT password FROM users WHERE username = ?", (username_s,))
    if not user_row:
        return False
    stored_hash = user_row["password"].encode("utf-8")
    return verify_password(password, stored_hash)


def authorize_user(username: str) -> Optional[str]:
    username_s = sanitize_input(username)
    role_row = db.fetchone("SELECT role FROM users WHERE username = ?", (username_s,))
    if not role_row:
        return None
    return role_row["role"]


