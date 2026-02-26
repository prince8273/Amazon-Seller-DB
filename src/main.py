from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from src.api.auth import router as auth_router
from src.api.seller import router as seller_router
from src.api.dashboard import router as dashboard_router
from src.api.pricing import router as pricing_router
from src.api.sentiment import router as sentiment_router
from src.api.forecast import router as forecast_router
from src.api.sync import router as sync_router
from src.api.query import router as query_router
import os

app = FastAPI(title="Amazon Seller Intelligence API", version="1.0.0")

# Internal API key for service-to-service communication
INTERNAL_API_KEY = os.getenv("INTERNAL_API_KEY", "super-secret-internal-key-change-in-production")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Internal API key middleware for service-to-service communication
@app.middleware("http")
async def verify_internal_key(request: Request, call_next):
    """
    Middleware to allow internal backend calls using X-Internal-Key header
    Bypasses JWT authentication for service-to-service communication
    """
    # Check if request has internal API key
    internal_key = request.headers.get("X-Internal-Key")
    
    if internal_key == INTERNAL_API_KEY:
        # Internal service call - allow without JWT
        request.state.is_internal = True
        request.state.tenant_id = request.headers.get("X-Tenant-Id", "tenant-001")  # Default or from header
    else:
        # Regular request - continue with normal JWT auth
        request.state.is_internal = False
    
    response = await call_next(request)
    return response

# Register routers
app.include_router(auth_router, prefix="/api/auth", tags=["auth"])
app.include_router(seller_router, prefix="/api/seller", tags=["seller"])
app.include_router(dashboard_router, prefix="/api/v1/dashboard", tags=["dashboard"])
app.include_router(pricing_router, prefix="/api/v1/pricing", tags=["pricing"])
app.include_router(sentiment_router, prefix="/api/v1/sentiment", tags=["sentiment"])
app.include_router(forecast_router, prefix="/api/v1/forecast", tags=["forecast"])
app.include_router(sync_router, prefix="/api/v1/sync", tags=["sync"])
app.include_router(query_router, prefix="/api/v1/query", tags=["query"])

@app.get("/")
def root():
    return {
        "message": "Amazon Seller Intelligence API",
        "version": "1.0.0",
        "endpoints": {
            "auth_login": "/api/auth/login",
            "auth_me": "/api/auth/me",
            "seller_dashboard": "/api/seller/dashboard",
            "dashboard_kpis": "/api/v1/dashboard/kpis",
            "dashboard_trends": "/api/v1/dashboard/trends",
            "dashboard_alerts": "/api/v1/dashboard/alerts",
            "dashboard_insights": "/api/v1/dashboard/insights",
            "dashboard_stats": "/api/v1/dashboard/stats",
            "pricing_recommendations": "/api/v1/pricing/recommendations",
            "sentiment_analysis": "/api/v1/sentiment/product/{product_id}",
            "forecast": "/api/v1/forecast/product/{product_id}",
            "sync_amazon": "/api/v1/sync/amazon",
            "sync_status": "/api/v1/sync/status",
            "query_execute": "/api/v1/query/execute",
            "query_history": "/api/v1/query/history"
        }
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}
