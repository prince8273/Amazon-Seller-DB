from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from src.database import get_db
from src.services.auth_service import get_current_user
from src.models.product import Product
from src.models.sales_record import SalesRecord
from datetime import datetime, timedelta

router = APIRouter()

@router.get("/product/{product_id}")
def get_product_forecast(product_id: str, current_user=Depends(get_current_user), db: Session=Depends(get_db)):
    """Get sales forecast for a specific product"""
    tid = str(current_user.tenant_id)
    
    # Verify product belongs to tenant
    product = db.query(Product).filter(
        Product.id == product_id,
        Product.tenant_id == tid
    ).first()
    
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Get historical sales data
    sales = db.query(SalesRecord).filter(
        SalesRecord.product_id == product_id,
        SalesRecord.tenant_id == tid
    ).all()
    
    total_sales = len(sales)
    total_revenue = sum([float(s.revenue) for s in sales])
    
    # Simple forecast calculation (in production, use ML models)
    avg_daily_sales = total_sales / 30 if total_sales > 0 else 0
    forecast_30_days = int(avg_daily_sales * 30)
    forecast_revenue = total_revenue / 30 * 30 if total_revenue > 0 else 0
    
    return {
        "product_id": product_id,
        "product_name": product.name,
        "current_inventory": product.inventory_level,
        "forecast_period": "30_days",
        "forecast": {
            "units": forecast_30_days,
            "revenue": round(forecast_revenue, 2),
            "confidence": 0.78
        },
        "historical": {
            "total_sales": total_sales,
            "total_revenue": round(total_revenue, 2),
            "avg_daily_sales": round(avg_daily_sales, 2)
        },
        "recommendation": {
            "action": "reorder" if product.inventory_level < forecast_30_days else "maintain",
            "suggested_quantity": max(0, forecast_30_days - product.inventory_level),
            "urgency": "high" if product.inventory_level < (forecast_30_days * 0.5) else "medium"
        }
    }
