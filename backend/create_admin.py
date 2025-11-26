from database import SessionLocal, engine, Base
from models import User
from auth import hash_password

Base.metadata.create_all(bind=engine)

db = SessionLocal()

admin = db.query(User).filter(User.email == "admin@example.com").first()
if not admin:
    admin = User(
        name="Admin User",
        email="admin@example.com",
        phone="1234567890",
        password=hash_password("admin123"),
        state="Admin State",
        city="Admin City",
        country="Admin Country",
        pincode="123456",
        role="admin"
    )
    db.add(admin)
    db.commit()
    print("Admin user created: admin@example.com / admin123")
else:
    print("Admin user already exists")

db.close()
