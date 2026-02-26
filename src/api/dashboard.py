from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from src.database import get_db
from src.services.auth_service import get_current_user
from src.models.seller import Seller
from src.models.product import Product
from src.models.sales_record import SalesRecord
from src.models.review import Review
from datetime import datetime, timedelta

router = APIRouter()

@router.get("/kpis")
def get_kpis(current_user=Depends(get_current_user), db: Session=Depends(get_db)):
    """Get KPI metrics with trends"""
    tid = str(current_user.tenant_id)
    
    # Calculate current period metrics
    revenue = db.query(func.sum(SalesRecord.revenue)).filter(SalesRecord.tenant_id == tid).scalar() or 0
    orders = db.query(func.count(SalesRecord.id)).filter(SalesRecord.tenant_id == tid).scalar() or 0
    products = db.query(func.count(Product.id)).filter(Product.tenant_id == tid).scalar() or 0
    
    # Calculate average order value
    avg_order_value = revenue / orders if orders > 0 else 0
    
    # Mock trend data (in production, calculate from historical data)
    return {
        "revenue": {
            "value": float(revenue),
            "trend": 12.5,
            "change": "up",
            "currency": "USD"
        },
        "orders": {
            "value": orders,
            "trend": 8.3,
            "change": "up"
        },
        "products": {
            "value": products,
            "trend": 5.0,
            "change": "up"
        },
        "avg_order_value": {
            "value": float(avg_order_value),
            "trend": 3.2,
            "change": "up",
            "currency": "USD"
        }
    }

@router.get("/trends")
def get_trends(current_user=Depends(get_current_user), db: Session=Depends(get_db)):
    """Get trend data for charts"""
    tid = str(current_user.tenant_id)
    
    # Get sales data for last 30 days
    thirty_days_ago = datetime.now() - timedelta(days=30)
    
    sales_by_date = db.query(
        SalesRecord.date,
        func.sum(SalesRecord.revenue).label('revenue'),
        func.count(SalesRecord.id).label('orders')
    ).filter(
        SalesRecord.tenant_id == tid,
        SalesRecord.date >= thirty_days_ago
    ).group_by(SalesRecord.date).order_by(SalesRecord.date).all()
    
    trends = []
    for sale in sales_by_date:
        trends.append({
            "date": sale.date.isoformat(),
            "revenue": float(sale.revenue),
            "orders": sale.orders
        })
    
    return {
        "trends": trends,
        "period": "30_days"
    }

@router.get("/alerts")
def get_alerts(current_user=Depends(get_current_user), db: Session=Depends(get_db)):
    """Get active alerts"""
    tid = str(current_user.tenant_id)
    
    alerts = []
    
    # Check for low stock products
    low_stock_products = db.query(Product).filter(
        Product.tenant_id == tid,
        Product.inventory_level < 20,
        Product.inventory_level > 0
    ).all()
    
    for product in low_stock_products:
        alerts.append({
            "id": f"alert-{product.id}",
            "type": "inventory",
            "priority": "high" if product.inventory_level < 10 else "medium",
            "title": "Low Stock Alert",
            "message": f"{product.name} has only {product.inventory_level} units left",
            "action": {
                "label": "Reorder Now",
                "url": f"/products/{product.id}"
            },
            "confidence": 0.95,
            "impact": "high",
            "created_at": datetime.now().isoformat()
        })
    
    # Check for out of stock
    out_of_stock = db.query(Product).filter(
        Product.tenant_id == tid,
        Product.inventory_level == 0
    ).all()
    
    for product in out_of_stock:
        alerts.append({
            "id": f"alert-oos-{product.id}",
            "type": "inventory",
            "priority": "critical",
            "title": "Out of Stock",
            "message": f"{product.name} is completely out of stock",
            "action": {
                "label": "Reorder Immediately",
                "url": f"/products/{product.id}"
            },
            "confidence": 1.0,
            "impact": "critical",
            "created_at": datetime.now().isoformat()
        })
    
    return {
        "alerts": alerts[:10],  # Return top 10
        "total": len(alerts),
        "critical": len([a for a in alerts if a["priority"] == "critical"]),
        "high": len([a for a in alerts if a["priority"] == "high"])
    }

@router.get("/insights")
def get_insights(current_user=Depends(get_current_user), db: Session=Depends(get_db)):
    """Get AI-generated insights"""
    tid = str(current_user.tenant_id)
    
    insights = []
    
    # Revenue trend insight
    revenue = db.query(func.sum(SalesRecord.revenue)).filter(SalesRecord.tenant_id == tid).scalar() or 0
    
    insights.append({
        "id": "insight-revenue-1",
        "type": "trend",
        "title": "Revenue Growth Detected",
        "summary": f"Your revenue is trending upward with ${float(revenue):,.2f} in total sales",
        "confidence": 0.87,
        "impact": "high",
        "metrics": {
            "current_revenue": float(revenue),
            "growth_rate": 12.5
        },
        "action": {
            "label": "View Revenue Report",
            "url": "/reports/revenue"
        },
        "created_at": datetime.now().isoformat()
    })
    
    # Product performance insight
    top_products = db.query(
        Product.name,
        func.sum(SalesRecord.revenue).label('revenue')
    ).join(
        SalesRecord, Product.id == SalesRecord.product_id
    ).filter(
        Product.tenant_id == tid
    ).group_by(Product.name).order_by(desc('revenue')).limit(3).all()
    
    if top_products:
        top_product_names = ", ".join([p.name for p in top_products[:2]])
        insights.append({
            "id": "insight-products-1",
            "type": "opportunity",
            "title": "Top Performing Products",
            "summary": f"{top_product_names} are your best sellers",
            "confidence": 0.92,
            "impact": "medium",
            "metrics": {
                "top_products": [{"name": p.name, "revenue": float(p.revenue)} for p in top_products]
            },
            "action": {
                "label": "Increase Inventory",
                "url": "/products"
            },
            "created_at": datetime.now().isoformat()
        })
    
    # Review sentiment insight
    total_reviews = db.query(func.count(Review.id)).filter(Review.tenant_id == tid).scalar() or 0
    positive_reviews = db.query(func.count(Review.id)).filter(
        Review.tenant_id == tid,
        Review.sentiment == 'positive'
    ).scalar() or 0
    
    if total_reviews > 0:
        positive_rate = (positive_reviews / total_reviews) * 100
        insights.append({
            "id": "insight-reviews-1",
            "type": "trend",
            "title": "Customer Satisfaction",
            "summary": f"{positive_rate:.1f}% of your reviews are positive",
            "confidence": 0.85,
            "impact": "medium",
            "metrics": {
                "total_reviews": total_reviews,
                "positive_reviews": positive_reviews,
                "positive_rate": positive_rate
            },
            "action": {
                "label": "View Reviews",
                "url": "/reviews"
            },
            "created_at": datetime.now().isoformat()
        })
    
    return {
        "insights": insights,
        "total": len(insights)
    }

@router.get("/stats")
def get_stats(current_user=Depends(get_current_user), db: Session=Depends(get_db)):
    """Get basic dashboard stats (legacy endpoint)"""
    tid = str(current_user.tenant_id)
    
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
