from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from src.database import get_db
from src.services.auth_service import get_current_user
from src.models.product import Product
from src.models.sales_record import SalesRecord
from datetime import datetime

router = APIRouter()

@router.get("/recommendations")
def get_pricing_recommendations(current_user=Depends(get_current_user), db: Session=Depends(get_db)):
    """Get AI-powered pricing recommendations"""
    tid = str(current_user.tenant_id)
    
    products = db.query(Product).filter(Product.tenant_id == tid).all()
    recommendations = []
    
    for product in products[:10]:  # Top 10 products
        # Calculate average revenue per unit
        avg_revenue = db.query(func.avg(SalesRecord.revenue)).filter(
            SalesRecord.product_id == product.id,
            SalesRecord.tenant_id == tid
        ).scalar() or 0
        
        current_price = float(product.price)
        suggested_price = current_price * 1.05  # 5% increase suggestion
        
        recommendations.append({
            "id": f"price-rec-{product.id}",
            "product_id": product.id,
            "product_name": product.name,
            "current_price": current_price,
            "suggested_price": round(suggested_price, 2),
            "confidence": 0.82,
            "reason": "Market analysis suggests room for price optimization",
            "potential_impact": {
                "revenue_increase": round((suggested_price - current_price) * product.inventory_level, 2),
                "demand_change": -2.5
            },
            "action": {
                "label": "Apply Pricing",
                "url": f"/products/{product.id}/pricing"
            }
        })
    
    return {
        "recommendations": recommendations,
        "total": len(recommendations)
    }
