from app.auth import hash_password
from app.database import SessionLocal
from app.models import User


db = SessionLocal()
email = "admin@gmail.com"
password = "admin@123"
admin = db.query(User).filter(User.email == email).first()

if admin:
    admin.password = hash_password(password)
    admin.role = "admin"
    admin.name = "Admin"
    db.commit()
else:
    db.add(User(name="Admin", email=email, password=hash_password(password), role="admin"))
    db.commit()

db.close()
