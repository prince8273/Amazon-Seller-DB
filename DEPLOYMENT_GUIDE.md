# Deployment Guide - Amazon Seller Mock API to Vercel

## Architecture Overview

```
Amazon SP-API Mock (Raw Data)
         ↓
Amazon Adapter Layer
         ↓
SQLite Database (18 Tables)
         ↓
Normalized API Endpoints
         ↓
Frontend (React/Next.js)
```

## Database Schema

The system uses SQLite with 18 tables for multi-tenant data isolation:

### Foundation Tables
- `tenants` - Seller accounts
- `users` - Authentication
- `products` - Product catalog
- `sales_records` - Historical sales
- `reviews` - Customer reviews
- `price_history` - Price tracking
- `sellers` - Seller profiles

### Intelligence Tables
- `alerts` - Dashboard notifications
- `insights` - AI-generated insights
- `competitor_prices` - Competitor pricing
- `pricing_recommendations` - AI pricing suggestions
- `promotions` - Promotion tracking
- `forecast_data` - Demand predictions
- `inventory_alerts` - Stock warnings
- `query_history` - LLM query logs
- `sentiment_themes` - Review themes
- `complaints` - Complaint patterns
- `user_preferences` - User settings

## Deployment Steps

### 1. Install Dependencies

```bash
npm install
```

### 2. Initialize Database

```bash
npm run seed
```

This creates the SQLite database with:
- 10 mock sellers
- Sample products
- Sales history
- Reviews, alerts, insights

### 3. Sync Amazon Data

```bash
curl -X POST http://localhost:3000/api/sync/amazon \
  -H "Content-Type: application/json" \
  -d '{"tenantId": "tenant-001"}'
```

This:
- Fetches from Amazon SP-API (mocked)
- Transforms to internal schema
- Populates database tables
- Generates alerts and insights

### 4. Verify Data

```bash
curl http://localhost:3000/api/sync/status/tenant-001
```

### 5. Deploy to Vercel

#### Option A: Vercel CLI

```bash
npm i -g vercel
vercel
```

#### Option B: GitHub Integration

1. Push to GitHub
2. Connect repository in Vercel dashboard
3. Deploy automatically

### 6. Configure Vercel

Create `vercel.json`:

```json
{
  "version": 2,
  "builds": [
    {
      "src": "server.js",
      "use": "@vercel/node"
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "server.js"
    }
  ]
}
```

## API Endpoints

### Amazon SP-API (Raw)
- `GET /orders/v0/orders` - Get orders
- `GET /orders/v0/orders/:id/orderItems` - Get order items
- `GET /fba/inventory/v1/summaries` - Get inventory

### Normalized API (Database-backed)
- `GET /api/v1/dashboard/stats?tenantId=tenant-001` - Dashboard KPIs
- `GET /api/v1/dashboard/alerts?tenantId=tenant-001` - Alerts
- `GET /api/v1/dashboard/insights?tenantId=tenant-001` - Insights
- `GET /api/v1/pricing/analysis?tenantId=tenant-001` - Pricing analysis
- `GET /api/v1/forecast/alerts?tenantId=tenant-001` - Inventory alerts

### Sync API
- `POST /api/sync/amazon` - Sync Amazon data to database
- `GET /api/sync/status/:tenantId` - Check sync status

## Environment Variables

Create `.env`:

```
PORT=3000
DATABASE_PATH=./database/seller.db
NODE_ENV=production
```

## Database Persistence on Vercel

⚠️ **Important**: Vercel serverless functions are stateless. SQLite data won't persist between deployments.

### Solutions:

#### Option 1: Vercel Postgres (Recommended)
```bash
npm install @vercel/postgres
```

Update `database/db.js` to use Vercel Postgres instead of SQLite.

#### Option 2: External Database
- Use Railway, Supabase, or PlanetScale
- Update connection string in `.env`

#### Option 3: Vercel Blob Storage
- Store SQLite file in Vercel Blob
- Load on cold start

## Testing

```bash
# Test Amazon SP-API
curl http://localhost:3000/orders/v0/orders

# Test Dashboard
curl http://localhost:3000/api/v1/dashboard/stats?tenantId=tenant-001

# Test Sync
curl -X POST http://localhost:3000/api/sync/amazon \
  -H "Content-Type: application/json" \
  -d '{"tenantId": "tenant-001"}'
```

## Multi-Tenant Usage

Each tenant is isolated by `tenant_id`:

```bash
# Tenant 1 (Prince Electronics)
curl http://localhost:3000/api/v1/dashboard/stats?tenantId=tenant-001

# Tenant 2 (John Fashion)
curl http://localhost:3000/api/v1/dashboard/stats?tenantId=tenant-002
```

## Performance Optimization

1. **Indexes**: All `tenant_id` columns are indexed
2. **Caching**: Add Redis for query results
3. **Pagination**: Limit results to 100 per page
4. **Connection Pooling**: Use `better-sqlite3` for performance

## Monitoring

Add logging:

```javascript
app.use((req, res, next) => {
  console.log(`${req.method} ${req.path} - Tenant: ${req.query.tenantId}`);
  next();
});
```

## Security

1. **Authentication**: Add JWT middleware
2. **Tenant Isolation**: Always filter by `tenant_id`
3. **Rate Limiting**: Use `express-rate-limit`
4. **Input Validation**: Validate all inputs

## Next Steps

1. Replace SQLite with Vercel Postgres
2. Add authentication (JWT)
3. Implement caching (Redis)
4. Add rate limiting
5. Set up monitoring (Sentry)
6. Configure CORS for your frontend domain
