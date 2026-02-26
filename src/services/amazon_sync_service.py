import httpx
from sqlalchemy.orm import Session
from src.models.product import Product
from src.models.sales_record import SalesRecord
from datetime import datetime
import uuid
import os

AMAZON_MOCK_API_URL = "http://localhost:3001"
INTERNAL_API_KEY = os.getenv("INTERNAL_API_KEY", "super-secret-internal-key-change-in-production")

class AmazonSyncService:
    """Service to sync data from Amazon Mock API to our database"""
    
    def __init__(self, db: Session, tenant_id: str):
        self.db = db
        self.tenant_id = tenant_id
        # Add internal API key to headers for service-to-service communication
        self.client = httpx.Client(
            timeout=30.0,
            headers={"X-Internal-Key": INTERNAL_API_KEY}
        )
    
    async def sync_inventory(self):
        """Sync inventory data from Amazon Mock API"""
        try:
            response = self.client.get(
                f"{AMAZON_MOCK_API_URL}/fba/inventory/v1/summaries",
                params={"tenantId": self.tenant_id}
            )
            response.raise_for_status()
            data = response.json()
            
            inventory_items = data.get("payload", {}).get("inventorySummaries", [])
            synced_count = 0
            
            for item in inventory_items:
                # Check if product exists
                product = self.db.query(Product).filter(
                    Product.tenant_id == self.tenant_id,
                    Product.asin == item.get("asin")
                ).first()
                
                if product:
                    # Update inventory level
                    product.inventory_level = item.get("totalQuantity", 0)
                    synced_count += 1
                else:
                    # Create new product
                    new_product = Product(
                        id=str(uuid.uuid4()),
                        tenant_id=self.tenant_id,
                        asin=item.get("asin"),
                        name=item.get("sellerSku", "Unknown Product"),
                        category="General",
                        price=0.0,  # Will be updated from pricing API
                        inventory_level=item.get("totalQuantity", 0)
                    )
                    self.db.add(new_product)
                    synced_count += 1
            
            self.db.commit()
            return {"success": True, "synced": synced_count}
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def sync_orders(self):
        """Sync orders from Amazon Mock API"""
        try:
            response = self.client.get(
                f"{AMAZON_MOCK_API_URL}/orders/v0/orders",
                params={"tenantId": self.tenant_id}
            )
            response.raise_for_status()
            data = response.json()
            
            orders = data.get("payload", {}).get("Orders", [])
            synced_count = 0
            
            for order in orders:
                amazon_order_id = order.get("AmazonOrderId")
                
                # Get order items
                items_response = self.client.get(
                    f"{AMAZON_MOCK_API_URL}/orders/v0/orders/{amazon_order_id}/orderItems",
                    params={"tenantId": self.tenant_id}
                )
                items_data = items_response.json()
                order_items = items_data.get("payload", {}).get("OrderItems", [])
                
                for item in order_items:
                    asin = item.get("ASIN")
                    
                    # Find product
                    product = self.db.query(Product).filter(
                        Product.tenant_id == self.tenant_id,
                        Product.asin == asin
                    ).first()
                    
                    if product:
                        # Create sales record
                        item_price = item.get("ItemPrice", {}).get("Amount", 0)
                        quantity = item.get("QuantityOrdered", 1)
                        
                        # Check if sales record already exists
                        existing = self.db.query(SalesRecord).filter(
                            SalesRecord.tenant_id == self.tenant_id,
                            SalesRecord.order_id == amazon_order_id
                        ).first()
                        
                        if not existing:
                            sales_record = SalesRecord(
                                id=str(uuid.uuid4()),
                                tenant_id=self.tenant_id,
                                product_id=product.id,
                                order_id=amazon_order_id,
                                quantity=quantity,
                                revenue=float(item_price) * quantity,
                                date=datetime.fromisoformat(order.get("PurchaseDate").replace("Z", "+00:00"))
                            )
                            self.db.add(sales_record)
                            synced_count += 1
            
            self.db.commit()
            return {"success": True, "synced": synced_count}
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def sync_all(self):
        """Sync all data from Amazon Mock API"""
        inventory_result = await self.sync_inventory()
        orders_result = await self.sync_orders()
        
        return {
            "inventory": inventory_result,
            "orders": orders_result,
            "timestamp": datetime.now().isoformat()
        }
    
    def close(self):
        """Close HTTP client"""
        self.client.close()
