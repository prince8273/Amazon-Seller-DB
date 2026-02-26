from sqlalchemy import Column, String, Float, Integer, DateTime, ForeignKey
from datetime import datetime
from src.database import Base

class Product(Base):
    __tablename__ = "products"
    
    id = Column(String, primary_key=True)
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False)
    sku = Column(String(100), nullable=False)
    asin = Column(String(20))  # Amazon Standard Identification Number
    name = Column(String(255), nullable=False)
    category = Column(String(100))
    price = Column(Float, nullable=False)
    cost = Column(Float)
    inventory_level = Column(Integer, default=0)
    marketplace = Column(String(50), default="Amazon")
    created_at = Column(DateTime, default=datetime.utcnow)
