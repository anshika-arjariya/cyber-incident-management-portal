import re
import streamlit as st
from werkzeug.security import generate_password_hash, check_password_hash
from database import query_one, execute, now_iso

EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def register_user(name, email, password):
    name, email = name.strip(), email.strip().lower()
    if len(name) < 2:
        return False, "Name must contain at least 2 characters."
    if not EMAIL_RE.match(email):
        return False, "Enter a valid email address."
    if len(password) < 8:
        return False, "Password must be at least 8 characters long."
    if query_one("SELECT id FROM users WHERE email = ?", (email,)):
        return False, "An account with this email already exists."
    execute("INSERT INTO users(name,email,password_hash,role,created_at) VALUES(?,?,?,?,?)",
            (name, email, generate_password_hash(password), "user", now_iso()))
    return True, "Registration successful. You can now log in."


def authenticate(email, password):
    user = query_one("SELECT * FROM users WHERE email = ?", (email.strip().lower(),))
    if user and check_password_hash(user["password_hash"], password):
        return user
    return None


def login_user(user):
    st.session_state.user = {k: user[k] for k in ("id", "name", "email", "role")}


def logout_user():
    st.session_state.pop("user", None)


def current_user():
    return st.session_state.get("user")
