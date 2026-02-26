# Mock Amazon Seller API + E-commerce Intelligence Backend

Complete backend system matching Amazon SP-API format with normalized database-backed intelligence APIs.

## ✅ Matches Your Requirements

Your orders data includes all required Amazon SP-API fields:
- ✅ AmazonOrderId, OrderStatus, PurchaseDate
- ✅ MarketplaceId, OrderTotal with CurrencyCode
- ✅ NumberOfItemsShipped/Unshipped
- ✅ FulfillmentChannel (AFN/MFN)
- ✅ All date ranges and shipping info
- ✅ Multi-marketplace (US, JP, UK, DE, CA)
- ✅ Order items with ASIN, SKU, pricing, tax, shipping

## 🏗️ Architecture

```
Amazon SP-API Mock → Adapter Layer → SQLite (18 Tables) → Normalized APIs → Frontend
```

## 🚀 Quick Start

```bash
# Install
npm install

# Initialize database with 10 sellers
npm run seed

# Start server
npm run dev

# Sync Amazon data to database
curl -X POST http://localhost:3000/api/sync/amazon \
  -H "Content-Type: application/json" \
  -d '{"tenantId": "tenant-001"}'
```

## 📊 API Endpoints

### Amazon SP-API (Raw Format)
```bash
GET /orders/v0/orders                      # Orders list
GET /orders/v0/orders/:id/orderItems       # Order items
GET /fba/inventory/v1/summaries            # Inventory
```

### Normalized APIs (Database-backed)
```bash
GET /api/v1/dashboard/stats?tenantId=tenant-001    # KPIs
GET /api/v1/dashboard/alerts?tenantId=tenant-001   # Alerts
GET /api/v1/pricing/analysis?tenantId=tenant-001   # Pricing
GET /api/v1/forecast/alerts?tenantId=tenant-001    # Inventory
```

### Sync API
```bash
POST /api/sync/amazon          # Sync Amazon → Database
GET /api/sync/status/:tenantId # Check status
```

## 🗄️ Database Schema (18 Tables)

Complete multi-tenant schema with tenant_id isolation:
- Foundation: tenants, users, products, sales_records, reviews
- Intelligence: alerts, insights, competitor_prices, pricing_recommendations
- Forecasting: forecast_data, inventory_alerts
- Analytics: sentiment_themes, complaints, query_history

See `database/schema.sql` for complete schema.

## 🏢 10 Pre-configured Sellers

| Tenant | Store Name | Category |
|--------|------------|----------|
| tenant-001 | Prince Electronics | Electronics |
| tenant-002 | John Fashion Hub | Fashion |
| tenant-003 | Mary Home Decor | Home & Kitchen |
| ... | ... | ... |

## 🔄 Data Flow

1. **Amazon SP-API** returns raw fragmented data
2. **Adapter Layer** transforms to internal schemas
3. **Database** stores normalized records
4. **APIs** serve frontend-ready data

## 🚢 Deploy to Vercel

See [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md) for complete deployment instructions.

## 📝 Files

- `adapters/` - Amazon → Internal schema transformations
- `data/` - Mock data generators
- `database/` - Schema, connection, seed data
- `routes/` - API endpoints
- `server.js` - Express server

Server running on http://localhost:3000
