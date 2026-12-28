from getpass import getpass
from werkzeug.security import generate_password_hash
from database import init_db, query_one, execute, now_iso


def main():
    init_db()
    print("Create initial administrator account")
    name = input("Admin name: ").strip()
    email = input("Admin email: ").strip().lower()
    password = getpass("Admin password (minimum 8 characters): ")
    confirm = getpass("Confirm password: ")
    if len(name) < 2 or "@" not in email or "." not in email.split("@")[-1]:
        raise SystemExit("Invalid name or email.")
    if len(password) < 8 or password != confirm:
        raise SystemExit("Passwords must match and contain at least 8 characters.")
    if query_one("SELECT id FROM users WHERE email = ?", (email,)):
        raise SystemExit("A user with that email already exists.")
    execute("INSERT INTO users(name,email,password_hash,role,created_at) VALUES(?,?,?,?,?)",
            (name, email, generate_password_hash(password), "admin", now_iso()))
    print("Admin account created successfully.")

if __name__ == "__main__":
    main()
