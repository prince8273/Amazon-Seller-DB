from sqlalchemy import Column, String, Integer, Float, Boolean, Text, DateTime, ForeignKey
from datetime import datetime
from src.database import Base

class Review(Base):
    __tablename__ = "reviews"
    
    id = Column(String, primary_key=True)
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False)
    product_id = Column(String, ForeignKey("products.id"), nullable=False)
    rating = Column(Integer)
    text = Column(Text)
    sentiment = Column(String(50))
    sentiment_score = Column(Float)
    is_spam = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
