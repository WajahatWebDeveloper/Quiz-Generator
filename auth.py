import hashlib
import hmac
import re
import secrets
from typing import Any, Optional

import streamlit as st

import database as db


def hash_password(password: str, salt: Optional[str] = None) -> str:
    """Hash a password using PBKDF2-HMAC-SHA256 with a 16-byte random salt."""
    if salt is None:
        salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 200_000)
    return f"{salt}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Constant-time verification of a password against a stored PBKDF2 hash."""
    try:
        salt, hex_digest = stored_hash.split("$", 1)
        candidate = hash_password(password, salt).split("$", 1)[1]
        return hmac.compare_digest(candidate, hex_digest)
    except ValueError:
        return False


def validate_registration_inputs(username: str, email: str, password: str) -> tuple[bool, str]:
    if not re.match(r"^[a-zA-Z0-9_]{3,24}$", username.strip()):
        return False, "Username must be 3–24 characters (letters, numbers, underscores only)."
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email.strip()):
        return False, "Please enter a valid email address."
    if len(password) < 6:
        return False, "Password must be at least 6 characters long."
    return True, ""


def register_user(username: str, email: str, password: str, full_name: str = "") -> tuple[bool, str]:
    if db.get_setting("allow_public_registration", "1") != "1":
        return False, "New user registrations are currently disabled by the administrator."
    ok, msg = validate_registration_inputs(username, email, password)
    if not ok:
        return False, msg
    pw_hash = hash_password(password)
    return db.create_user(username, email, pw_hash, full_name)


def authenticate_user(identifier: str, password: str) -> tuple[bool, str, Optional[dict[str, Any]]]:
    if not identifier.strip() or not password:
        return False, "Please enter both username/email and password.", None
    user = db.get_user_by_identifier(identifier)
    if not user or not verify_password(password, user["password_hash"]):
        return False, "Invalid username/email or password.", None
    if not user["is_active"]:
        return False, "This account has been deactivated. Contact an administrator.", None
    return True, f"Welcome back, {user['username']}!", user


def login_session(user: dict[str, Any]) -> None:
    st.session_state["authenticated"] = True
    st.session_state["current_user"] = {
        "id": user["id"],
        "username": user["username"],
        "email": user["email"],
        "full_name": user["full_name"],
        "role": user["role"],
        "avatar_url": user["avatar_url"],
        "bio": user["bio"],
    }


def refresh_current_user() -> Optional[dict[str, Any]]:
    user = st.session_state.get("current_user")
    if not user:
        return None
    fresh = db.get_user_by_id(user["id"])
    if not fresh or not fresh["is_active"]:
        logout_session()
        return None
    login_session(fresh)
    return st.session_state["current_user"]


def logout_session() -> None:
    st.session_state["authenticated"] = False
    st.session_state["current_user"] = None


def current_user() -> Optional[dict[str, Any]]:
    if st.session_state.get("authenticated") and st.session_state.get("current_user"):
        return st.session_state["current_user"]
    return None


def is_admin() -> bool:
    user = current_user()
    return bool(user and user.get("role") == "admin")


def initiate_password_reset(email: str) -> tuple[bool, str]:
    token = secrets.token_hex(4).upper()
    updated = db.set_reset_token(email, token)
    if not updated:
        return False, "No account found with that email address."
    return True, token


def complete_password_reset(email: str, token: str, new_password: str) -> tuple[bool, str]:
    if len(new_password) < 6:
        return False, "New password must be at least 6 characters long."
    new_hash = hash_password(new_password)
    if db.reset_password_with_token(email, token, new_hash):
        return True, "Password updated! You can now log in with your new password."
    return False, "Invalid email or recovery token."