from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional
from datetime import datetime
import re

class UserRegister(BaseModel):
    name: str
    email: EmailStr
    phone: str
    password: str
    address: Optional[str] = None
    state: str
    city: str
    country: str
    pincode: str

    @field_validator('name')
    def validate_name(cls, v):
        if len(v) < 3:
            raise ValueError('Name must be at least 3 characters')
        if not re.match(r'^[a-zA-Z\s]+$', v):
            raise ValueError('Name must contain only alphabets')
        return v

    @field_validator('phone')
    def validate_phone(cls, v):
        if not re.match(r'^\d{10,15}$', v):
            raise ValueError('Phone must be 10-15 digits')
        return v

    @field_validator('password')
    def validate_password(cls, v):
        if len(v) < 6:
            raise ValueError('Password must be at least 6 characters')
        if not re.search(r'\d', v):
            raise ValueError('Password must contain at least one number')
        return v

    @field_validator('address')
    def validate_address(cls, v):
        if v and len(v) > 150:
            raise ValueError('Address must not exceed 150 characters')
        return v

    @field_validator('pincode')
    def validate_pincode(cls, v):
        if not re.match(r'^\d{4,10}$', v):
            raise ValueError('Pincode must be 4-10 digits')
        return v

class UserLogin(BaseModel):
    identifier: str
    password: str

class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    state: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    pincode: Optional[str] = None

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    phone: str
    profile_image: Optional[str]
    address: Optional[str]
    state: str
    city: str
    country: str
    pincode: str
    role: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str
