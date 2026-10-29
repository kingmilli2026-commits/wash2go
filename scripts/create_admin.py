from getpass import getpass
from pathlib import Path
import sys

from dotenv import load_dotenv
from werkzeug.security import generate_password_hash

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
load_dotenv(PROJECT_ROOT / ".env")

from pkg import create_app, db
from pkg.models import User


def create_admin_user(session, full_name, email, password):
    full_name = full_name.strip()
    email = email.strip().lower()

    if not full_name or len(full_name) > 100:
        raise ValueError("Full name must be between 1 and 100 characters.")
    if not email or len(email) > 150:
        raise ValueError("Email must be between 1 and 150 characters.")
    if not password or not password.strip():
        raise ValueError("Password cannot be empty.")
    if session.query(User).filter_by(email=email).first() is not None:
        raise ValueError("A user with that email already exists.")

    admin = User(
        full_name=full_name,
        email=email,
        password_hash=generate_password_hash(password),
        role="admin",
        is_active=True,
    )
    session.add(admin)
    session.commit()
    return admin


def main():
    app = create_app()

    full_name = input("Admin full name: ")
    email = input("Admin email: ")
    password = getpass("Admin password: ")
    password_confirmation = getpass("Confirm admin password: ")

    if password != password_confirmation:
        raise SystemExit("Passwords do not match; no admin was created.")

    with app.app_context():
        try:
            admin = create_admin_user(db.session, full_name, email, password)
        except ValueError as error:
            raise SystemExit(f"{error} No admin was created.") from error

        print(f"Admin account created for {admin.email} (user id {admin.id}).")


if __name__ == "__main__":
    main()
