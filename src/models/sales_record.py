from sqlalchemy import Column, String, Integer, Float, Date, DateTime, ForeignKey
from datetime import datetime
from src.database import Base

class SalesRecord(Base):
    __tablename__ = "sales_records"
    
    id = Column(String, primary_key=True)
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False)
    product_id = Column(String, ForeignKey("products.id"), nullable=False)
    order_id = Column(String)  # Amazon Order ID for tracking
    quantity = Column(Integer, nullable=False)
    revenue = Column(Float, nullable=False)
    date = Column(Date, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
