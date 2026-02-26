from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
import jwt
import os
from src.database import get_db
from src.models.user import User

SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-minimum-32-characters-long")
ALGORITHM = "HS256"

security = HTTPBearer()

def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    # Skip JWT check for internal service calls
    if hasattr(request.state, 'is_internal') and request.state.is_internal:
        # Return a service account user for internal calls
        # Create a mock user object with tenant_id from request state
        class ServiceUser:
            def __init__(self, tenant_id):
                self.id = "service-account"
                self.email = "service@internal.api"
                self.tenant_id = tenant_id
                self.is_active = True
                self.full_name = "Internal Service"
        
        return ServiceUser(request.state.tenant_id)
    
    # Normal JWT validation for external requests
    token = credentials.credentials
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("email")
        tenant_id = payload.get("tenant_id")
        
        if email is None or tenant_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials"
            )
        
        user = db.query(User).filter(User.email == email).first()
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )
        
        # Attach tenant_id to user object for easy access
        user.tenant_id = tenant_id
        return user
        
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired"
        )
    except jwt.JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )
