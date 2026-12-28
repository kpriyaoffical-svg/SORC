from app.database.connection import SessionLocal
from app.models.user import User

db = SessionLocal()

try:
    admin = db.query(User).filter(
        User.username == "kris_hna"
    ).first()

    if admin:
        admin.email = "admin@sogr.in"
        db.commit()
        print("Admin email updated successfully.")
        print("New email:", admin.email)
    else:
        print("Admin account not found.")

except Exception as e:
    db.rollback()
    print("Error:", e)

finally:
    db.close()