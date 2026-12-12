from getpass import getpass

from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from app.database import build_engine, create_tables
from app.models import Role, User
from app.security import hash_password


def main() -> None:
    engine = build_engine()
    create_tables(engine)
    with sessionmaker(bind=engine)() as db:
        full_name = input("Manager full name: ").strip()
        organization_name = input("Government organization: ").strip()
        email = input("Manager email: ").strip().lower()
        wilaya_input = input("Wilaya code (optional, 1-58): ").strip()
        wilaya_code = int(wilaya_input) if wilaya_input else None
        password = getpass("Password (at least 8 characters): ")

        if not full_name or not organization_name:
            raise ValueError("Name and organization are required.")
        if wilaya_code is not None and not 1 <= wilaya_code <= 58:
            raise ValueError("Wilaya code must be between 1 and 58.")
        if len(password) < 8:
            raise ValueError("Password must contain at least 8 characters.")
        if db.scalar(select(User).where(User.email == email)) is not None:
            raise ValueError("An account with this email already exists.")

        db.add(
            User(
                full_name=full_name,
                organization_name=organization_name,
                wilaya_code=wilaya_code,
                email=email,
                password_hash=hash_password(password),
                role=Role.MANAGER,
            )
        )
        db.commit()
        print(f"Manager account created for {email}.")


if __name__ == "__main__":
    main()
