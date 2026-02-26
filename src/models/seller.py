from sqlalchemy import Column, String, Float, Integer, Numeric, DateTime, ForeignKey
from datetime import datetime
from src.database import Base

class Seller(Base):
    __tablename__ = "sellers"
    
    id = Column(String, primary_key=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, unique=True)
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    store_name = Column(String(255), nullable=False)
    rating = Column(Float, default=0.0)
    total_sales = Column(Numeric(10, 2), default=0)
    total_products = Column(Integer, default=0)
    total_orders = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
