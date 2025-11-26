# User Management System

Full-stack user management system with JWT authentication, CRUD operations, and admin dashboard.

## Tech Stack
- **Backend**: FastAPI, SQLAlchemy, JWT, bcrypt
- **Frontend**: React, React Router, Axios
- **Database**: SQLite (easily switchable to PostgreSQL/MySQL)

## Features
✅ User Registration with validation
✅ JWT Authentication (access + refresh tokens)
✅ Admin Dashboard with search/filter
✅ CRUD Operations
✅ Image Upload (local storage)
✅ Password encryption (bcrypt)
✅ Input validation
✅ CORS & Security

## Setup Instructions

### Backend Setup
```bash
cd backend
pip install -r requirements.txt
python create_admin.py
python main.py
```

Backend runs on: http://localhost:8000

**Default Admin Credentials:**
- Email: admin@example.com
- Password: admin123

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

Frontend runs on: http://localhost:5173

## API Endpoints

| Method | Route | Description | Auth |
|--------|-------|-------------|------|
| POST | /api/auth/register | Register user | No |
| POST | /api/auth/login | Login user | No |
| GET | /api/users | List all users | Admin |
| GET | /api/users/:id | Get user by ID | Admin |
| PUT | /api/users/:id | Update user | Admin |
| DELETE | /api/users/:id | Delete user | Admin |
| GET | /api/me | Get current user | User |

## Validation Rules

**Name**: Min 3 chars, alphabets only
**Email**: Valid email format, unique
**Phone**: 10-15 digits, unique
**Password**: Min 6 chars with at least 1 number
**Address**: Max 150 chars (optional)
**Pincode**: 4-10 digits
**Image**: JPG/PNG, max 2MB

## Testing with Postman

1. **Register User**
   - POST http://localhost:8000/api/auth/register
   - Body: form-data with all fields + profile_image

2. **Login**
   - POST http://localhost:8000/api/auth/login
   - Body: {"identifier": "email/phone", "password": "password"}
   - Copy access_token from response

3. **Get Users (Admin)**
   - GET http://localhost:8000/api/users
   - Headers: Authorization: Bearer {access_token}

4. **Update User**
   - PUT http://localhost:8000/api/users/1
   - Headers: Authorization: Bearer {access_token}
   - Body: form-data with fields to update

5. **Delete User**
   - DELETE http://localhost:8000/api/users/1
   - Headers: Authorization: Bearer {access_token}

## Environment Variables

Edit `backend/.env`:
```
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7
DATABASE_URL=sqlite:///./users.db
```

## Security Features
- Password hashing with bcrypt
- JWT token authentication
- CORS protection
- Input validation (backend + frontend)
- File type & size validation
- SQL injection prevention (SQLAlchemy ORM)

## Project Structure
```
backend/
├── main.py              # FastAPI app & routes
├── models.py            # Database models
├── schemas.py           # Pydantic schemas
├── auth.py              # JWT & password utilities
├── database.py          # Database configuration
├── create_admin.py      # Admin user creation
├── requirements.txt     # Python dependencies
└── .env                 # Environment variables

frontend/
├── src/
│   ├── pages/
│   │   ├── Login.jsx
│   │   ├── Register.jsx
│   │   └── Dashboard.jsx
│   ├── App.jsx
│   ├── main.jsx
│   └── styles.css
└── package.json
```

## Notes
- Change SECRET_KEY in production
- For production, use PostgreSQL/MySQL instead of SQLite
- Consider using cloud storage (Cloudinary/S3) for images in production
- Add rate limiting for production
- Implement refresh token rotation for enhanced security
