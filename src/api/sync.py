from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from src.database import get_db
from src.services.auth_service import get_current_user
from src.services.amazon_sync_service import AmazonSyncService

router = APIRouter()

@router.post("/amazon")
async def sync_amazon_data(
    background_tasks: BackgroundTasks,
    current_user=Depends(get_current_user),
    db: Session=Depends(get_db)
):
    """Sync data from Amazon Mock API to our database"""
    tenant_id = str(current_user.tenant_id)
    
    sync_service = AmazonSyncService(db, tenant_id)
    
    try:
        result = await sync_service.sync_all()
        return {
            "message": "Sync completed",
            "results": result
        }
    finally:
        sync_service.close()

@router.post("/amazon/inventory")
async def sync_inventory(
    current_user=Depends(get_current_user),
    db: Session=Depends(get_db)
):
    """Sync only inventory data"""
    tenant_id = str(current_user.tenant_id)
    
    sync_service = AmazonSyncService(db, tenant_id)
    
    try:
        result = await sync_service.sync_inventory()
        return {
            "message": "Inventory sync completed",
            "result": result
        }
    finally:
        sync_service.close()

@router.post("/amazon/orders")
async def sync_orders(
    current_user=Depends(get_current_user),
    db: Session=Depends(get_db)
):
    """Sync only orders data"""
    tenant_id = str(current_user.tenant_id)
    
    sync_service = AmazonSyncService(db, tenant_id)
    
    try:
        result = await sync_service.sync_orders()
        return {
            "message": "Orders sync completed",
            "result": result
        }
    finally:
        sync_service.close()

@router.get("/status")
async def get_sync_status(
    current_user=Depends(get_current_user),
    db: Session=Depends(get_db)
):
    """Get sync status and last sync time"""
    return {
        "status": "ready",
        "amazon_api_url": "http://localhost:3001",
        "available_syncs": ["inventory", "orders", "all"]
    }
