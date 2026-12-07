import hashlib
import hmac
import re
import secrets
from typing import Any, Optional

import streamlit as st

import database as db


def hash_password(password: str, salt: Optional[str] = None) -> str:
    if salt is None:
        salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 200_000)
    return f"{salt}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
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
    return db.create_user(username, email, hash_password(password), full_name)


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
        "theme_pref": user.get("theme_pref") or "dark",
    }
    st.session_state["theme_mode"] = user.get("theme_pref") or "dark"


def refresh_current_user() -> Optional[dict[str, Any]]:
    sess_user = st.session_state.get("current_user")
    if not st.session_state.get("authenticated") or not sess_user:
        return None
    fresh = db.get_user_by_id(sess_user["id"])
    if not fresh or not fresh["is_active"]:
        logout_session()
        return None
    st.session_state["current_user"] = {
        "id": fresh["id"],
        "username": fresh["username"],
        "email": fresh["email"],
        "full_name": fresh["full_name"],
        "role": fresh["role"],
        "avatar_url": fresh["avatar_url"],
        "bio": fresh["bio"],
        "theme_pref": fresh.get("theme_pref") or "dark",
    }
    return st.session_state["current_user"]


def logout_session() -> None:
    st.session_state["authenticated"] = False
    st.session_state["current_user"] = None
    st.session_state["active_quiz"] = None
    st.session_state["last_result"] = None


def current_user() -> Optional[dict[str, Any]]:
    return refresh_current_user()


def is_admin() -> bool:
    u = current_user()
    return bool(u and u.get("role") == "admin")


def initiate_password_reset(email: str) -> tuple[bool, str]:
    token = secrets.token_hex(4).upper()
    if db.set_reset_token(email, token):
        return True, token
    return False, "No account found with that email address."


def complete_password_reset(email: str, token: str, new_password: str) -> tuple[bool, str]:
    if len(new_password) < 6:
        return False, "New password must be at least 6 characters long."
    if db.reset_password_with_token(email, token, hash_password(new_password)):
        return True, "Password updated! You can now sign in."
    return False, "Invalid email or recovery token."
