from getpass import getpass

from app.database.connection import SessionLocal
from app.models.user import User
from app.core.security import get_password_hash

db = SessionLocal()

try:
    print("\n--- SOGR Admin Account Creation ---")

    full_name = input("Enter admin full name: ").strip()
    username = input("Enter admin username: ").strip()
    email = input("Enter admin email: ").strip()

    password = getpass("Enter admin password: ")
    confirm_password = getpass("Confirm admin password: ")

    if not all([full_name, username, email, password]):
        print("Error: All fields are required.")
    elif password != confirm_password:
        print("Error: Passwords do not match.")
    elif db.query(User).filter(
        (User.username == username) | (User.email == email)
    ).first():
        print("Error: Username or email already exists.")
    else:
        admin = User(
            full_name=full_name,
            username=username,
            email=email,
            hashed_password=get_password_hash(password),
            role="admin",
            region_id=None,
            is_active=True
        )

        db.add(admin)
        db.commit()

        print("\nAdmin account created successfully!")
        print("Username:", username)
        print("Role: admin")

except Exception as e:
    db.rollback()
    print("Error:", e)

finally:
    db.close()