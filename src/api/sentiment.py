from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from src.database import get_db
from src.services.auth_service import get_current_user
from src.models.product import Product
from src.models.review import Review
from datetime import datetime, timedelta

router = APIRouter()

@router.get("/product/{product_id}")
def get_product_sentiment(product_id: str, current_user=Depends(get_current_user), db: Session=Depends(get_db)):
    """Get sentiment analysis for a specific product"""
    tid = str(current_user.tenant_id)
    
    # Verify product belongs to tenant
    product = db.query(Product).filter(
        Product.id == product_id,
        Product.tenant_id == tid
    ).first()
    
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Get reviews for this product
    reviews = db.query(Review).filter(
        Review.product_id == product_id,
        Review.tenant_id == tid
    ).all()
    
    total_reviews = len(reviews)
    if total_reviews == 0:
        return {
            "product_id": product_id,
            "product_name": product.name,
            "total_reviews": 0,
            "sentiment_score": 0,
            "sentiment_breakdown": {
                "positive": 0,
                "neutral": 0,
                "negative": 0
            },
            "trends": [],
            "key_themes": []
        }
    
    # Calculate sentiment breakdown
    positive = len([r for r in reviews if r.sentiment == 'positive'])
    neutral = len([r for r in reviews if r.sentiment == 'neutral'])
    negative = len([r for r in reviews if r.sentiment == 'negative'])
    
    sentiment_score = ((positive * 1.0) + (neutral * 0.5) + (negative * 0.0)) / total_reviews
    
    # Get recent trends (last 30 days)
    thirty_days_ago = datetime.now() - timedelta(days=30)
    recent_reviews = [r for r in reviews if r.created_at >= thirty_days_ago]
    
    return {
        "product_id": product_id,
        "product_name": product.name,
        "total_reviews": total_reviews,
        "sentiment_score": round(sentiment_score, 2),
        "sentiment_breakdown": {
            "positive": positive,
            "neutral": neutral,
            "negative": negative
        },
        "trends": {
            "recent_count": len(recent_reviews),
            "recent_positive_rate": round((len([r for r in recent_reviews if r.sentiment == 'positive']) / len(recent_reviews) * 100) if recent_reviews else 0, 1)
        },
        "key_themes": [
            {"theme": "Quality", "mentions": positive, "sentiment": "positive"},
            {"theme": "Value", "mentions": neutral, "sentiment": "neutral"},
            {"theme": "Shipping", "mentions": negative, "sentiment": "negative"}
        ]
    }
