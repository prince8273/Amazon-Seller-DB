from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from src.database import get_db
from src.services.auth_service import get_current_user
from src.models.seller import Seller
from src.models.product import Product
from src.models.sales_record import SalesRecord
from src.models.review import Review

router = APIRouter()

@router.get("/dashboard")
def get_dashboard(current_user=Depends(get_current_user), db: Session=Depends(get_db)):
    tid = str(current_user.tenant_id)
    
    # ALL queries filtered by tenant_id — seller only sees their own data
    seller = db.query(Seller).filter(
        Seller.tenant_id == tid,
        Seller.email == current_user.email
    ).first()
    
    products = db.query(func.count(Product.id)).filter(Product.tenant_id == tid).scalar() or 0
    revenue = db.query(func.sum(SalesRecord.revenue)).filter(SalesRecord.tenant_id == tid).scalar() or 0
    orders = db.query(func.count(SalesRecord.id)).filter(SalesRecord.tenant_id == tid).scalar() or 0
    reviews = db.query(func.count(Review.id)).filter(Review.tenant_id == tid).scalar() or 0
    
    recent_products = db.query(Product).filter(Product.tenant_id == tid).limit(10).all()
    
    return {
        "seller": {
            "store_name": seller.store_name if seller else "My Store",
            "rating": seller.rating if seller else 0,
            "total_sales": float(revenue),
            "total_products": products,
            "total_orders": orders
        },
        "metrics": {
            "revenue": {"value": float(revenue), "change": 12.5},
            "products": {"value": products, "change": 5.0},
            "orders": {"value": orders, "change": 8.3},
            "reviews": {"value": reviews, "change": 3.1}
        },
        "products": [
            {
                "id": p.id,
                "name": p.name,
                "price": float(p.price),
                "inventory": p.inventory_level,
                "category": p.category
            }
            for p in recent_products
        ]
    }
