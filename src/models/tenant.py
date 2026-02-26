from sqlalchemy import Column, String, Boolean, DateTime
from datetime import datetime
from src.database import Base

class Tenant(Base):
    __tablename__ = "tenants"
    
    id = Column(String, primary_key=True)
    name = Column(String(255), nullable=False)
    slug = Column(String(255), unique=True, nullable=False)
    contact_email = Column(String(255))
    plan = Column(String(50), default='basic')
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
