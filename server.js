const express = require('express');
const cors = require('cors');
const db = require('./database/db');

// Amazon SP-API Mock Routes (raw data)
const ordersRouter = require('./routes/orders');
const inventoryRouter = require('./routes/inventory');
const pricingRouter = require('./routes/pricing');
const forecastRouter = require('./routes/forecast');

// Normalized Internal API Routes
const dashboardRouter = require('./routes/dashboard');
const transformationRouter = require('./routes/transformation');

const app = express();
const PORT = process.env.PORT || 3000;

app.use(cors());
app.use(express.json());

// Internal API Key for service-to-service communication
const INTERNAL_API_KEY = 'super-secret-internal-key-change-in-production';

// Middleware to bypass JWT auth for internal service calls
app.use((req, res, next) => {
  const internalKey = req.headers['x-internal-key'];
  
  if (internalKey === INTERNAL_API_KEY) {
    // Mark as internal request - skip JWT validation
    req.isInternal = true;
    return next();
  }
  
  // Regular request - continue to JWT auth
  req.isInternal = false;
  next();
});

// Initialize database connection
db.connect().catch(err => {
  console.error('Failed to connect to database:', err);
  process.exit(1);
});

// ===== Amazon SP-API Mock Endpoints (Raw) =====
app.use('/orders/v0', ordersRouter);
app.use('/fba/inventory/v1', inventoryRouter);

// ===== Normalized Internal API (Your System) =====
app.use('/api/v1/transform', transformationRouter);
app.use('/api/v1/pricing', pricingRouter);
app.use('/api/v1/forecast', forecastRouter);
app.use('/api/v1/dashboard', dashboardRouter);

app.get('/', (req, res) => {
  res.json({
    message: 'Multi-Tenant Amazon Seller Mock API',
    version: '2.0.0',
    tenants: [
      { id: 'tenant-001', name: 'TechGear Pro', type: 'Electronics' },
      { id: 'tenant-002', name: 'HomeStyle Living', type: 'Home & Kitchen' },
      { id: 'tenant-003', name: 'FitLife Sports', type: 'Sports & Outdoors' },
      { id: 'tenant-004', name: 'BookWorm Treasures', type: 'Books' }
    ],
    endpoints: {
      amazon_sp_api: {
        orders: 'GET /orders/v0/orders?tenantId=tenant-001',
        order_items: 'GET /orders/v0/orders/:orderId/orderItems?tenantId=tenant-001',
        inventory: 'GET /fba/inventory/v1/summaries?tenantId=tenant-001'
      },
      normalized_api: {
        dashboard: 'GET /api/v1/dashboard/stats?tenantId=tenant-001',
        pricing: 'GET /api/v1/pricing/analysis?tenantId=tenant-001',
        forecast: 'GET /api/v1/forecast/alerts?tenantId=tenant-001'
      }
    },
    setup: {
      seed_database: 'npm run seed'
    }
  });
});

app.listen(PORT, () => {
  console.log(`\n🚀 Multi-Tenant Amazon Seller Mock API`);
  console.log(`Server running on http://localhost:${PORT}`);
  console.log(`\n📊 Available Tenants:`);
  console.log(`  - tenant-001: TechGear Pro (Electronics)`);
  console.log(`  - tenant-002: HomeStyle Living (Home & Kitchen)`);
  console.log(`  - tenant-003: FitLife Sports (Sports & Outdoors)`);
  console.log(`  - tenant-004: BookWorm Treasures (Books)`);
  console.log(`\n💡 First time? Run: npm run seed`);
});


// Sync route
const syncRouter = require('./routes/sync');
app.use('/api/sync', syncRouter);

// Database viewer route
const dbViewerRouter = require('./routes/db-viewer');
app.use('/api/db', dbViewerRouter);
