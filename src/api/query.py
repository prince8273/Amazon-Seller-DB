from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import os
from datetime import datetime
from sqlalchemy import text
from src.services.auth_service import get_current_user
from src.database import SessionLocal

router = APIRouter()

# OpenAI configuration (you'll need to set OPENAI_API_KEY env variable)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

class QueryRequest(BaseModel):
    query: str
    context: Optional[Dict[str, Any]] = None

class QueryResponse(BaseModel):
    query: str
    intent: str
    agents_used: List[str]
    results: Dict[str, Any]
    natural_language_response: str
    execution_time_ms: int
    timestamp: str

def get_db_connection():
    """Get database session (works with both SQLite and PostgreSQL)"""
    return SessionLocal()

def analyze_query_intent(query: str) -> Dict[str, Any]:
    """
    Analyze user query to determine intent and required agents
    For now, using simple keyword matching. In production, use OpenAI GPT-4
    """
    query_lower = query.lower()
    
    intent_map = {
        "PRODUCT_PERFORMANCE": ["selling", "top", "best", "popular", "most sold"],
        "REVENUE_ANALYSIS": ["revenue", "sales", "income", "earnings", "profit"],
        "INVENTORY_STATUS": ["inventory", "stock", "low stock", "out of stock"],
        "SENTIMENT_ANALYSIS": ["reviews", "sentiment", "feedback", "rating", "complaints"],
        "PRICING_OPTIMIZATION": ["price", "pricing", "expensive", "cheap", "cost"],
        "DEMAND_FORECAST": ["forecast", "predict", "future", "trend", "demand"]
    }
    
    detected_intent = "GENERAL_QUERY"
    agents_needed = []
    
    for intent, keywords in intent_map.items():
        if any(keyword in query_lower for keyword in keywords):
            detected_intent = intent
            break
    
    # Determine which agents to use based on intent
    if detected_intent == "PRODUCT_PERFORMANCE":
        agents_needed = ["sales_analysis", "sentiment_analysis"]
    elif detected_intent == "REVENUE_ANALYSIS":
        agents_needed = ["sales_analysis", "pricing_analysis"]
    elif detected_intent == "INVENTORY_STATUS":
        agents_needed = ["inventory_analysis"]
    elif detected_intent == "SENTIMENT_ANALYSIS":
        agents_needed = ["sentiment_analysis"]
    elif detected_intent == "PRICING_OPTIMIZATION":
        agents_needed = ["pricing_analysis", "competitor_analysis"]
    elif detected_intent == "DEMAND_FORECAST":
        agents_needed = ["forecast_analysis", "sales_analysis"]
    else:
        agents_needed = ["sales_analysis"]
    
    return {
        "intent": detected_intent,
        "agents": agents_needed
    }

def execute_sales_analysis(tenant_id: str, query: str) -> Dict[str, Any]:
    """Execute sales analysis agent"""
    db = get_db_connection()
    
    try:
        # Get top selling products
        result = db.execute(text("""
            SELECT 
                p.id,
                p.name,
                p.sku,
                p.category,
                p.price,
                SUM(sr.quantity) as total_sold,
                SUM(sr.revenue) as total_revenue,
                COUNT(DISTINCT sr.date) as days_sold
            FROM sales_records sr
            JOIN products p ON sr.product_id = p.id
            WHERE sr.tenant_id = :tenant_id
            GROUP BY sr.product_id, p.id, p.name, p.sku, p.category, p.price
            ORDER BY total_sold DESC
            LIMIT 10
        """), {"tenant_id": tenant_id})
        
        products = []
        for row in result:
            products.append({
                "id": row.id,
                "name": row.name,
                "sku": row.sku,
                "category": row.category,
                "price": float(row.price),
                "total_sold": int(row.total_sold),
                "total_revenue": float(row.total_revenue),
                "days_sold": int(row.days_sold),
                "avg_daily_sales": round(int(row.total_sold) / max(int(row.days_sold), 1), 2)
            })
        
        return {
            "top_products": products,
            "total_products_analyzed": len(products)
        }
    finally:
        db.close()

def execute_sentiment_analysis(tenant_id: str, product_ids: List[str]) -> Dict[str, Any]:
    """Execute sentiment analysis agent"""
    db = get_db_connection()
    
    try:
        if not product_ids:
            return {"sentiment_summary": {}, "reviews_analyzed": 0}
        
        placeholders = ",".join([f":pid{i}" for i in range(len(product_ids))])
        params = {"tenant_id": tenant_id}
        params.update({f"pid{i}": pid for i, pid in enumerate(product_ids)})
        
        result = db.execute(text(f"""
            SELECT 
                product_id,
                sentiment,
                AVG(rating) as avg_rating,
                COUNT(*) as review_count
            FROM reviews
            WHERE tenant_id = :tenant_id AND product_id IN ({placeholders})
            GROUP BY product_id, sentiment
        """), params)
        
        sentiment_data = {}
        for row in result:
            pid = row.product_id
            if pid not in sentiment_data:
                sentiment_data[pid] = {
                    "positive": 0,
                    "negative": 0,
                    "neutral": 0,
                    "avg_rating": 0,
                    "total_reviews": 0
                }
            
            sentiment_data[pid][row.sentiment] = int(row.review_count)
            sentiment_data[pid]["avg_rating"] = round(float(row.avg_rating), 2)
            sentiment_data[pid]["total_reviews"] += int(row.review_count)
        
        return {
            "sentiment_by_product": sentiment_data,
            "reviews_analyzed": sum(data["total_reviews"] for data in sentiment_data.values())
        }
    finally:
        db.close()

def execute_pricing_analysis(tenant_id: str, product_ids: List[str]) -> Dict[str, Any]:
    """Execute pricing analysis agent"""
    db = get_db_connection()
    
    try:
        if not product_ids:
            return {"pricing_recommendations": [], "total_analyzed": 0}
        
        placeholders = ",".join([f":pid{i}" for i in range(len(product_ids))])
        params = {"tenant_id": tenant_id}
        params.update({f"pid{i}": pid for i, pid in enumerate(product_ids)})
        
        result = db.execute(text(f"""
            SELECT 
                product_id,
                recommended_price,
                current_price,
                reason,
                confidence_score
            FROM pricing_recommendations
            WHERE tenant_id = :tenant_id AND product_id IN ({placeholders})
            ORDER BY confidence_score DESC
            LIMIT 10
        """), params)
        
        recommendations = []
        for row in result:
            recommendations.append({
                "product_id": row.product_id,
                "current_price": float(row.current_price),
                "recommended_price": float(row.recommended_price),
                "reason": row.reason,
                "confidence": float(row.confidence_score)
            })
        
        return {
            "pricing_recommendations": recommendations,
            "total_analyzed": len(recommendations)
        }
    finally:
        db.close()

def execute_inventory_analysis(tenant_id: str) -> Dict[str, Any]:
    """Execute inventory analysis agent"""
    db = get_db_connection()
    
    try:
        result = db.execute(text("""
            SELECT 
                p.id,
                p.name,
                p.sku,
                p.inventory_level,
                p.category
            FROM products p
            WHERE p.tenant_id = :tenant_id
            ORDER BY p.inventory_level ASC
            LIMIT 20
        """), {"tenant_id": tenant_id})
        
        inventory_status = []
        for row in result:
            status = "critical" if row.inventory_level < 10 else "low" if row.inventory_level < 50 else "normal"
            inventory_status.append({
                "id": row.id,
                "name": row.name,
                "sku": row.sku,
                "inventory_level": int(row.inventory_level),
                "category": row.category,
                "status": status
            })
        
        return {
            "inventory_status": inventory_status,
            "total_products": len(inventory_status)
        }
    finally:
        db.close()

def execute_forecast_analysis(tenant_id: str, product_ids: List[str]) -> Dict[str, Any]:
    """Execute demand forecast analysis agent"""
    db = get_db_connection()
    
    try:
        if not product_ids:
            return {"forecasts": [], "total_forecasted": 0}
        
        placeholders = ",".join([f":pid{i}" for i in range(len(product_ids))])
        params = {"tenant_id": tenant_id}
        params.update({f"pid{i}": pid for i, pid in enumerate(product_ids)})
        
        result = db.execute(text(f"""
            SELECT 
                product_id,
                forecast_date,
                predicted_quantity,
                confidence_interval_lower,
                confidence_interval_upper
            FROM forecast_data
            WHERE tenant_id = :tenant_id AND product_id IN ({placeholders})
            ORDER BY forecast_date DESC
            LIMIT 30
        """), params)
        
        forecasts = []
        for row in result:
            forecasts.append({
                "product_id": row.product_id,
                "forecast_date": str(row.forecast_date),
                "predicted_quantity": int(row.predicted_quantity),
                "confidence_lower": int(row.confidence_interval_lower),
                "confidence_upper": int(row.confidence_interval_upper)
            })
        
        return {
            "forecasts": forecasts,
            "total_forecasted": len(forecasts)
        }
    finally:
        db.close()

def generate_natural_language_response(query: str, intent: str, results: Dict[str, Any]) -> str:
    """
    Generate natural language response from query results
    In production, use OpenAI GPT-4 for better responses
    """
    if intent == "PRODUCT_PERFORMANCE":
        top_products = results.get("sales_analysis", {}).get("top_products", [])
        if top_products:
            top_product = top_products[0]
            response = f"Your best-selling product is '{top_product['name']}' with {top_product['total_sold']} units sold, "
            response += f"generating ${top_product['total_revenue']:.2f} in revenue. "
            
            sentiment = results.get("sentiment_analysis", {}).get("sentiment_by_product", {}).get(top_product['id'], {})
            if sentiment:
                response += f"It has an average rating of {sentiment.get('avg_rating', 0)}/5 with {sentiment.get('total_reviews', 0)} reviews."
            
            return response
        return "No sales data found for your products."
    
    elif intent == "INVENTORY_STATUS":
        inventory = results.get("inventory_analysis", {}).get("inventory_status", [])
        critical = [p for p in inventory if p["status"] == "critical"]
        if critical:
            return f"You have {len(critical)} products with critical inventory levels (below 10 units). Top concern: '{critical[0]['name']}' with only {critical[0]['inventory_level']} units left."
        return "Your inventory levels look healthy across all products."
    
    elif intent == "REVENUE_ANALYSIS":
        top_products = results.get("sales_analysis", {}).get("top_products", [])
        if top_products:
            total_revenue = sum(p["total_revenue"] for p in top_products)
            return f"Your top 10 products generated ${total_revenue:.2f} in total revenue. The highest earner is '{top_products[0]['name']}' at ${top_products[0]['total_revenue']:.2f}."
        return "No revenue data available."
    
    else:
        return f"Query processed successfully. Intent: {intent}. Check the detailed results for more information."

@router.post("/execute", response_model=QueryResponse)
async def execute_query(
    request: Request,
    query_request: QueryRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Execute natural language query against seller data
    """
    start_time = datetime.now()
    
    # Get tenant_id from authenticated user
    tenant_id = current_user.get("tenant_id")
    if not tenant_id:
        raise HTTPException(status_code=400, detail="Tenant ID not found in user session")
    
    # Analyze query intent
    analysis = analyze_query_intent(query_request.query)
    intent = analysis["intent"]
    agents = analysis["agents"]
    
    # Execute agents based on intent
    results = {}
    product_ids = []
    
    # Execute sales analysis first to get product IDs
    if "sales_analysis" in agents:
        sales_data = execute_sales_analysis(tenant_id, query_request.query)
        results["sales_analysis"] = sales_data
        product_ids = [p["id"] for p in sales_data.get("top_products", [])]
    
    # Execute other agents
    if "sentiment_analysis" in agents:
        results["sentiment_analysis"] = execute_sentiment_analysis(tenant_id, product_ids)
    
    if "pricing_analysis" in agents:
        results["pricing_analysis"] = execute_pricing_analysis(tenant_id, product_ids)
    
    if "inventory_analysis" in agents:
        results["inventory_analysis"] = execute_inventory_analysis(tenant_id)
    
    if "forecast_analysis" in agents:
        results["forecast_analysis"] = execute_forecast_analysis(tenant_id, product_ids)
    
    # Generate natural language response
    nl_response = generate_natural_language_response(query_request.query, intent, results)
    
    # Calculate execution time
    execution_time = int((datetime.now() - start_time).total_seconds() * 1000)
    
    # Save to query history
    try:
        db = get_db_connection()
        db.execute(text("""
            INSERT INTO query_history (id, tenant_id, query_text, intent, agents_used, execution_time_ms)
            VALUES (:id, :tenant_id, :query_text, :intent, :agents_used, :execution_time_ms)
        """), {
            "id": f"query-{datetime.now().timestamp()}",
            "tenant_id": tenant_id,
            "query_text": query_request.query,
            "intent": intent,
            "agents_used": ",".join(agents),
            "execution_time_ms": execution_time
        })
        db.commit()
        db.close()
    except Exception as e:
        print(f"Failed to save query history: {e}")
    
    return QueryResponse(
        query=query_request.query,
        intent=intent,
        agents_used=agents,
        results=results,
        natural_language_response=nl_response,
        execution_time_ms=execution_time,
        timestamp=datetime.now().isoformat()
    )

@router.get("/history")
async def get_query_history(
    limit: int = 10,
    current_user: dict = Depends(get_current_user)
):
    """Get query history for current tenant"""
    tenant_id = current_user.get("tenant_id")
    if not tenant_id:
        raise HTTPException(status_code=400, detail="Tenant ID not found")
    
    db = get_db_connection()
    
    try:
        result = db.execute(text("""
            SELECT query_text, intent, agents_used, execution_time_ms, created_at
            FROM query_history
            WHERE tenant_id = :tenant_id
            ORDER BY created_at DESC
            LIMIT :limit
        """), {"tenant_id": tenant_id, "limit": limit})
        
        history = []
        for row in result:
            history.append({
                "query": row.query_text,
                "intent": row.intent,
                "agents_used": row.agents_used.split(",") if row.agents_used else [],
                "execution_time_ms": int(row.execution_time_ms),
                "timestamp": str(row.created_at)
            })
        
        return {"history": history, "total": len(history)}
    finally:
        db.close()
