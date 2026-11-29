"""Reset a local super-admin password and clear login lockout state."""
import argparse
from getpass import getpass
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import select

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models import AdminUser


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--email", required=True, help="Super-admin email address")
    args = parser.parse_args()

    password = getpass("New password (12+ characters): ")
    confirmation = getpass("Confirm new password: ")
    if len(password) < 12:
        raise SystemExit("Password must have at least 12 characters")
    if password != confirmation:
        raise SystemExit("Passwords do not match")

    with SessionLocal.begin() as db:
        user = db.scalar(
            select(AdminUser).where(
                AdminUser.email == args.email.strip().lower(),
                AdminUser.role == "super_admin",
            )
        )
        if user is None:
            raise SystemExit("No super-admin account exists for that email")
        user.password_hash = hash_password(password)
        user.failed_login_attempts = 0
        user.locked_until = None

    print(f"Password reset and lockout cleared for {args.email.strip().lower()}.")


if __name__ == "__main__":
    main()
