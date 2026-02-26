# Amazon Seller API Mock - Database Integration Guide

## Overview

This mock API returns data optimized for E-commerce Intelligence systems with:
- Amazon SP-API compatible endpoints (nested JSON)
- Transformation endpoints (flattened for database integration)
- Pre-aggregated sales records
- Complete product catalog with pricing and categories

## Architecture

```
Amazon SP-API Format          Transformation Layer          Database Models
─────────────────────        ────────────────────         ─────────────────
Orders + Order Items    →    /transform/sales-records  →  SalesRecord
Inventory Summary       →    /transform/products       →  Product
Complete Dataset        →    /transform/complete       →  All Models
```

## Key Modifications

### 1. Complete Product Data (Fixed Missing Fields)
Now includes all required fields from design spec:

```javascript
{
  "sku": "SKU-ABC123",
  "normalizedSku": "NORM-SKU-ABC123",  // NEW: For cross-marketplace matching
  "name": "Sample Product B0ABC123",
  "category": "Electronics",            // NEW: Product category
  "price": 99.99,                       // NEW: Current price
  "currency": "USD",
  "marketplace": "Amazon",
  "inventoryLevel": 45,
  "metadata": {                         // NEW: Complete metadata
    "asin": "B0ABC123",
    "condition": "NewItem",
    "fnSku": "X00ABC123",
    "inboundDetails": {
      "working": 10,
      "shipped": 15,
      "receiving": 5
    }
  }
}
```

### 2. Aggregated Sales Records
Pre-aggregated by SKU and date for direct insertion:

```javascript
{
  "sku": "SKU-ABC123",
  "asin": "B0ABC123",
  "date": "2026-02-23",
  "quantity": 15,                       // Total quantity sold
  "revenue": "1499.85",                 // Total revenue
  "marketplace": "ATVPDKIKX0DER",
  "currency": "USD"
}
```

### 3. Data Consistency
- Order totals calculated from actual items
- Sales records aggregated from real orders
- Currency matches marketplace
- All dates in ISO 8601 format

## API Endpoints

### Amazon SP-API Compatible Endpoints

#### 1. Get Orders
```bash
GET /orders/v0/orders?MaxResultsPerPage=100
```

Returns orders with nested Amazon format + flattened fields.

#### 2. Get Order Items
```bash
GET /orders/v0/orders/:orderId/orderItems
```

Returns line items with pricing, tax, shipping details.

#### 3. Get Inventory
```bash
GET /fba/inventory/v1/summaries?marketplaceIds=ATVPDKIKX0DER
```

Returns inventory with price, category, stock levels.

### Transformation Endpoints (NEW)

#### 1. Get Sales Records (Aggregated)
```bash
POST /transform/sales-records
Content-Type: application/json

{
  "startDate": "2026-01-01",
  "endDate": "2026-02-23",
  "marketplaceId": "ATVPDKIKX0DER"
}
```

Returns pre-aggregated sales records ready for SalesRecord table.

#### 2. Get Products (Transformed)
```bash
POST /transform/products
Content-Type: application/json

{
  "marketplaceId": "ATVPDKIKX0DER"
}
```

Returns products in Product model format with all required fields.

#### 3. Get Complete Dataset
```bash
POST /transform/complete
Content-Type: application/json

{
  "marketplaceId": "ATVPDKIKX0DER",
  "orderCount": 50
}
```

Returns products + sales records + summary in one call.

### Orders Table
```sql
CREATE TABLE orders (
  amazon_order_id VARCHAR(50) PRIMARY KEY,
  order_status VARCHAR(20),
  purchase_date TIMESTAMP,
  last_update_date TIMESTAMP,
  marketplace_id VARCHAR(20),
  marketplace_name VARCHAR(50),
  marketplace_country VARCHAR(5),
  order_total_amount DECIMAL(10,2),
  order_total_currency VARCHAR(3),
  items_shipped INT,
  items_unshipped INT,
  fulfillment_channel VARCHAR(10)
);
```

### Order Items Table
```sql
CREATE TABLE order_items (
  order_item_id VARCHAR(50) PRIMARY KEY,
  amazon_order_id VARCHAR(50) REFERENCES orders(amazon_order_id),
  asin VARCHAR(20),
  seller_sku VARCHAR(50),
  title VARCHAR(255),
  quantity_ordered INT,
  quantity_shipped INT,
  item_price_amount DECIMAL(10,2),
  item_tax_amount DECIMAL(10,2),
  shipping_price_amount DECIMAL(10,2),
  promotion_discount_amount DECIMAL(10,2),
  total_item_revenue DECIMAL(10,2),
  currency VARCHAR(3)
);
```

### Products/Inventory Table
```sql
CREATE TABLE products (
  asin VARCHAR(20) PRIMARY KEY,
  seller_sku VARCHAR(50) UNIQUE,
  product_name VARCHAR(255),
  price_amount DECIMAL(10,2),
  currency VARCHAR(3),
  inventory_level INT,
  reserved_quantity INT,
  stock_status VARCHAR(20),
  days_of_inventory INT,
  condition VARCHAR(20),
  marketplace_id VARCHAR(20),
  last_updated TIMESTAMP
);
```

## API Response Examples

### Orders Endpoint
```json
{
  "payload": {
    "Orders": [{
      "AmazonOrderId": "902-ABC123",
      "OrderStatus": "Shipped",
      "PurchaseDate": "2024-01-15T10:30:00Z",
      "OrderTotal": {
        "CurrencyCode": "USD",
        "Amount": "125.50"
      },
      "OrderTotalAmount": "125.50",
      "OrderTotalCurrency": "USD",
      "MarketplaceName": "Amazon.com",
      "MarketplaceCountry": "US"
    }]
  }
}
```

### Order Items Endpoint
```json
{
  "payload": {
    "OrderItems": [{
      "ASIN": "B0ABC123",
      "SellerSKU": "SKU-XYZ789",
      "ItemPrice": {
        "CurrencyCode": "USD",
        "Amount": "99.99"
      },
      "ItemPriceAmount": "99.99",
      "TotalItemRevenue": "113.47",
      "Currency": "USD"
    }]
  }
}
```

### Inventory Endpoint
```json
{
  "payload": {
    "inventorySummaries": [{
      "asin": "B0ABC123",
      "sellerSku": "SKU-XYZ789",
      "inventoryLevel": 45,
      "priceAmount": "99.99",
      "currency": "USD",
      "stockStatus": "IN_STOCK",
      "daysOfInventory": 30
    }]
  }
}
```

## Business Intelligence Fields

### Inventory
- `stockStatus`: OUT_OF_STOCK, LOW_STOCK (<10), IN_STOCK
- `daysOfInventory`: Estimated days until stockout
- `reservedQuantity`: Total inbound inventory

### Order Items
- `TotalItemRevenue`: Complete revenue per item (price + tax + shipping - discounts)

## Usage Tips

1. Use flattened fields (`OrderTotalAmount`) for direct database inserts
2. Keep nested fields (`OrderTotal.Amount`) for Amazon API compatibility
3. Currency always matches marketplace region
4. All timestamps are ISO 8601 with timezone
5. Order totals are pre-calculated and consistent with items

## Testing Queries

```bash
# Get orders with flattened data
curl http://localhost:3000/orders/v0/orders

# Get inventory for specific marketplace
curl "http://localhost:3000/fba/inventory/v1/summaries?marketplaceIds=A1PA6795UKMFR9"

# Get order items
curl http://localhost:3000/orders/v0/orders/902-ABC123/orderItems
```


## Database Mapping

### Products Table
```sql
CREATE TABLE products (
  id UUID PRIMARY KEY,
  tenant_id UUID NOT NULL REFERENCES tenants(id),
  sku VARCHAR(255) NOT NULL,
  normalized_sku VARCHAR(255) NOT NULL,
  name TEXT NOT NULL,
  category VARCHAR(255),
  price DECIMAL(10, 2) NOT NULL,
  currency VARCHAR(3) NOT NULL,
  marketplace VARCHAR(100) NOT NULL,
  inventory_level INTEGER,
  created_at TIMESTAMP NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
  metadata JSONB,
  UNIQUE(tenant_id, sku, marketplace)
);
```

### Sales Records Table
```sql
CREATE TABLE sales_records (
  id UUID PRIMARY KEY,
  product_id UUID REFERENCES products(id),
  quantity INT NOT NULL,
  revenue DECIMAL(10, 2) NOT NULL,
  date DATE NOT NULL,
  marketplace VARCHAR(100) NOT NULL,
  metadata JSONB
);
```

## Response Examples

### Transformation Endpoint: Sales Records
```bash
POST /transform/sales-records
```

Response:
```json
{
  "payload": {
    "salesRecords": [
      {
        "sku": "SKU-ABC123",
        "asin": "B0ABC123",
        "date": "2026-02-23",
        "quantity": 15,
        "revenue": "1499.85",
        "marketplace": "ATVPDKIKX0DER",
        "currency": "USD"
      }
    ],
    "totalRecords": 150,
    "dateRange": {
      "start": "2026-01-01",
      "end": "2026-02-23"
    }
  }
}
```

### Transformation Endpoint: Products
```bash
POST /transform/products
```

Response:
```json
{
  "payload": {
    "products": [
      {
        "sku": "SKU-ABC123",
        "normalizedSku": "NORM-SKU-ABC123",
        "name": "Sample Product B0ABC123",
        "category": "Electronics",
        "price": 99.99,
        "currency": "USD",
        "marketplace": "Amazon",
        "inventoryLevel": 45,
        "metadata": {
          "asin": "B0ABC123",
          "condition": "NewItem",
          "fnSku": "X00ABC123"
        }
      }
    ],
    "totalProducts": 20
  }
}
```

### Transformation Endpoint: Complete Dataset
```bash
POST /transform/complete
```

Response:
```json
{
  "payload": {
    "products": [...],
    "salesRecords": [...],
    "rawOrders": 50,
    "summary": {
      "totalProducts": 20,
      "totalSalesRecords": 150,
      "totalOrders": 50
    }
  }
}
```

## Integration Workflow

### Option 1: Use Transformation Endpoints (Recommended)

```javascript
// 1. Fetch transformed products
const productsResponse = await fetch('http://localhost:3000/transform/products', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ marketplaceId: 'ATVPDKIKX0DER' })
});
const { products } = await productsResponse.json().payload;

// 2. Insert directly into database
await db.products.insertMany(products.map(p => ({
  ...p,
  tenant_id: currentTenantId,
  id: uuid(),
  created_at: new Date(),
  updated_at: new Date()
})));

// 3. Fetch aggregated sales records
const salesResponse = await fetch('http://localhost:3000/transform/sales-records', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    startDate: '2026-01-01',
    endDate: '2026-02-23'
  })
});
const { salesRecords } = await salesResponse.json().payload;

// 4. Insert sales records
await db.sales_records.insertMany(salesRecords.map(s => ({
  ...s,
  id: uuid(),
  product_id: findProductBySku(s.sku).id
})));
```

### Option 2: Use Amazon SP-API Endpoints + Transform

```javascript
// 1. Fetch raw Amazon data
const ordersResponse = await fetch('http://localhost:3000/orders/v0/orders');
const inventoryResponse = await fetch('http://localhost:3000/fba/inventory/v1/summaries');

// 2. Transform manually
const products = transformInventoryToProducts(inventoryResponse.data);
const salesRecords = aggregateOrdersToSales(ordersResponse.data);

// 3. Insert into database
// ... (same as above)
```

## Key Features for E-commerce Intelligence

### 1. SKU Normalization
Every product includes `normalizedSku` for cross-marketplace matching:
```javascript
{
  "sku": "SKU-ABC123",           // Original marketplace SKU
  "normalizedSku": "NORM-SKU-ABC123"  // Normalized for matching
}
```

### 2. Complete Metadata
All marketplace-specific data stored in `metadata` field:
```javascript
{
  "metadata": {
    "asin": "B0ABC123",
    "condition": "NewItem",
    "fnSku": "X00ABC123",
    "inboundDetails": {
      "working": 10,
      "shipped": 15,
      "receiving": 5
    }
  }
}
```

### 3. Business Intelligence Fields
- `stockStatus`: OUT_OF_STOCK, LOW_STOCK, IN_STOCK
- `daysOfInventory`: Estimated days until stockout
- `TotalItemRevenue`: Complete revenue per item

### 4. Multi-Tenancy Ready
All endpoints support tenant isolation (add tenant_id when inserting).

## Testing

```bash
# Install dependencies
npm install

# Start server
npm start

# Test transformation endpoints
curl -X POST http://localhost:3000/transform/complete \
  -H "Content-Type: application/json" \
  -d '{"marketplaceId": "ATVPDKIKX0DER", "orderCount": 50}'

# Test products endpoint
curl -X POST http://localhost:3000/transform/products \
  -H "Content-Type: application/json" \
  -d '{"marketplaceId": "ATVPDKIKX0DER"}'

# Test sales records endpoint
curl -X POST http://localhost:3000/transform/sales-records \
  -H "Content-Type: application/json" \
  -d '{"startDate": "2026-01-01", "endDate": "2026-02-23"}'
```

## Summary

The mock API now provides:

✅ All required Product fields (sku, name, category, price, inventory)
✅ Pre-aggregated SalesRecord data (quantity, revenue by SKU/date)
✅ Normalized SKUs for cross-marketplace matching
✅ Complete metadata for Amazon-specific fields
✅ Multi-currency support (5 marketplaces)
✅ Data consistency (totals match items)
✅ Transformation endpoints for direct database insertion

Use the `/transform/*` endpoints for the easiest integration with your E-commerce Intelligence system.
