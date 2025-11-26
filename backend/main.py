from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File, Form, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from typing import Optional, List
import os
import shutil
from PIL import Image
from database import engine, get_db, Base
from models import User
from schemas import UserRegister, UserLogin, UserResponse, Token, UserUpdate
from auth import hash_password, verify_password, create_access_token, create_refresh_token, get_current_user, get_admin_user

Base.metadata.create_all(bind=engine)

app = FastAPI(title="User Management System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

def save_image(file: UploadFile) -> str:
    if file.content_type not in ["image/jpeg", "image/png"]:
        raise HTTPException(status_code=400, detail="Only JPG/PNG allowed")
    
    img = Image.open(file.file)
    if file.size > 2 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Image must be less than 2MB")
    
    filename = f"{os.urandom(16).hex()}.{file.filename.split('.')[-1]}"
    filepath = os.path.join("uploads", filename)
    
    with open(filepath, "wb") as buffer:
        file.file.seek(0)
        shutil.copyfileobj(file.file, buffer)
    
    return f"/uploads/{filename}"

@app.post("/api/auth/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    password: str = Form(...),
    state: str = Form(...),
    city: str = Form(...),
    country: str = Form(...),
    pincode: str = Form(...),
    address: Optional[str] = Form(None),
    profile_image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    user_data = UserRegister(
        name=name, email=email, phone=phone, password=password,
        state=state, city=city, country=country, pincode=pincode, address=address
    )
    
    if db.query(User).filter(User.email == user_data.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    
    if db.query(User).filter(User.phone == user_data.phone).first():
        raise HTTPException(status_code=400, detail="Phone already registered")
    
    image_path = save_image(profile_image) if profile_image else None
    
    user = User(
        name=user_data.name,
        email=user_data.email,
        phone=user_data.phone,
        password=hash_password(user_data.password),
        profile_image=image_path,
        address=user_data.address,
        state=user_data.state,
        city=user_data.city,
        country=user_data.country,
        pincode=user_data.pincode
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@app.post("/api/auth/login", response_model=Token)
def login(user_login: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(
        (User.email == user_login.identifier) | (User.phone == user_login.identifier)
    ).first()
    
    if not user or not verify_password(user_login.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    return {
        "access_token": create_access_token(user.id),
        "refresh_token": create_refresh_token(user.id),
        "token_type": "bearer"
    }

@app.get("/api/users", response_model=List[UserResponse])
def get_users(
    search: Optional[str] = Query(None),
    state: Optional[str] = Query(None),
    city: Optional[str] = Query(None),
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    query = db.query(User)
    
    if search:
        query = query.filter(
            (User.name.contains(search)) | (User.email.contains(search))
        )
    if state:
        query = query.filter(User.state == state)
    if city:
        query = query.filter(User.city == city)
    
    return query.all()

@app.get("/api/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, current_user: User = Depends(get_admin_user), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.put("/api/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    name: Optional[str] = Form(None),
    email: Optional[str] = Form(None),
    phone: Optional[str] = Form(None),
    state: Optional[str] = Form(None),
    city: Optional[str] = Form(None),
    country: Optional[str] = Form(None),
    pincode: Optional[str] = Form(None),
    address: Optional[str] = Form(None),
    profile_image: Optional[UploadFile] = File(None),
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if email and email != user.email:
        if db.query(User).filter(User.email == email).first():
            raise HTTPException(status_code=400, detail="Email already registered")
    
    if phone and phone != user.phone:
        if db.query(User).filter(User.phone == phone).first():
            raise HTTPException(status_code=400, detail="Phone already registered")
    
    if name: user.name = name
    if email: user.email = email
    if phone: user.phone = phone
    if state: user.state = state
    if city: user.city = city
    if country: user.country = country
    if pincode: user.pincode = pincode
    if address: user.address = address
    if profile_image:
        user.profile_image = save_image(profile_image)
    
    db.commit()
    db.refresh(user)
    return user

@app.delete("/api/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, current_user: User = Depends(get_admin_user), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    db.delete(user)
    db.commit()
    return None

@app.get("/api/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
