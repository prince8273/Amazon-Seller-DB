from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from src.database import get_db
from src.models.user import User
from src.models.seller import Seller
from src.services.auth_service import get_current_user
import hashlib
import jwt
import os
from datetime import datetime, timedelta

router = APIRouter()

SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-minimum-32-characters-long")
ALGORITHM = "HS256"

class LoginRequest(BaseModel):
    email: str
    password: str

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return hash_password(plain_password) == hashed_password

def create_jwt_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=7)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

@router.post("/login")
def login(credentials: LoginRequest, db: Session = Depends(get_db)):
    
    # Step 1 — Find user by email
    user = db.query(User).filter(User.email == credentials.email).first()
    if not user:
        raise HTTPException(status_code=404, detail="No account found with this email")
    
    # Step 2 — Verify password
    if not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect password")
    
    # Step 3 — Fetch seller data using email + tenant_id
    seller = db.query(Seller).filter(
        Seller.email == credentials.email,
        Seller.tenant_id == str(user.tenant_id)
    ).first()
    
    # Step 4 — Generate JWT with tenant_id inside
    token = create_jwt_token({
        "sub": str(user.id),  # Standard JWT claim
        "user_id": str(user.id),
        "email": user.email,
        "tenant_id": str(user.tenant_id),
        "role": "admin"
    })
    
    # Step 5 — Update last login
    user.last_login = datetime.utcnow()
    db.commit()
    
    # Step 6 — Return token in standard format
    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_in": 604800,  # 7 days in seconds
        "user_id": str(user.id),
        "tenant_id": str(user.tenant_id),
        "seller": {
            "store_name": seller.store_name if seller else "My Store",
            "email": user.email,
            "rating": seller.rating if seller else 0,
            "total_sales": float(seller.total_sales) if seller else 0,
            "total_products": seller.total_products if seller else 0,
            "total_orders": seller.total_orders if seller else 0,
        }
    }

@router.get("/me")
def get_current_user_profile(current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get current user profile from JWT token"""
    
    return {
        "id": str(current_user.id),
        "email": current_user.email,
        "full_name": current_user.full_name if hasattr(current_user, 'full_name') else current_user.email.split('@')[0],
        "tenant_id": str(current_user.tenant_id),
        "is_active": current_user.is_active if hasattr(current_user, 'is_active') else True,
        "is_superuser": False,
        "created_at": current_user.created_at.isoformat() if hasattr(current_user, 'created_at') else None,
        "last_login": current_user.last_login.isoformat() if hasattr(current_user, 'last_login') else None
    }
