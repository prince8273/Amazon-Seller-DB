const express = require('express');
const router = express.Router();
const db = require('../database/db');
const { generateOrders, getOrderItems } = require('../data/ordersData');
const { generateInventory } = require('../data/inventoryData');
const { generatePricing } = require('../data/pricingData');
const AmazonToDbAdapter = require('../adapters/amazonToDbAdapter');

// POST /api/sync/amazon - Sync Amazon SP-API data to database
router.post('/amazon', async (req, res) => {
  const { tenantId = 'tenant-001' } = req.body;
  
  try {
    // Step 1: Fetch from Amazon SP-API (simulated)
    console.log('Fetching data from Amazon SP-API...');
    const orders = generateOrders(100);
    const orderItemsMap = new Map();
    orders.forEach(order => {
      orderItemsMap.set(order.AmazonOrderId, getOrderItems(order.AmazonOrderId));
    });
    const amazonInventory = generateInventory();
    const amazonPricing = generatePricing();
    
    // Step 2: Transform to database format
    console.log('Transforming data...');
    const { products, salesRecords } = AmazonToDbAdapter.transformOrdersToDatabase(
      orders, 
      orderItemsMap, 
      tenantId
    );
    
    // Step 3: Insert products (upsert)
    console.log(`Inserting ${products.length} products...`);
    const insertProductStmt = db.prepare(`
      INSERT OR REPLACE INTO products 
      (id, tenant_id, sku, normalized_sku, name, category, price, cost, currency, marketplace, inventory_level, created_at, updated_at)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    `);
    
    products.forEach(p => {
      insertProductStmt.run(
        p.id, p.tenant_id, p.sku, p.normalized_sku, p.name, p.category, 
        p.price, p.cost, p.currency, p.marketplace, p.inventory_level, 
        p.created_at, p.updated_at
      );
    });
    
    // Step 4: Insert sales records
    console.log(`Inserting ${salesRecords.length} sales records...`);
    const insertSalesStmt = db.prepare(`
      INSERT OR IGNORE INTO sales_records 
      (id, tenant_id, product_id, quantity, revenue, date, marketplace, created_at)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    `);
    
    salesRecords.forEach(s => {
      insertSalesStmt.run(
        s.id, s.tenant_id, s.product_id, s.quantity, s.revenue, s.date, s.marketplace, s.created_at
      );
    });
    
    // Step 5: Update inventory levels
    console.log('Updating inventory levels...');
    const inventoryUpdates = AmazonToDbAdapter.transformInventoryToDatabase(
      amazonInventory, 
      products, 
      tenantId
    );
    
    const updateInventoryStmt = db.prepare(`
      UPDATE products SET inventory_level = ?, updated_at = ? WHERE id = ?
    `);
    
    inventoryUpdates.forEach(inv => {
      updateInventoryStmt.run(inv.inventory_level, inv.updated_at, inv.product_id);
    });
    
    // Step 6: Insert competitor prices and recommendations
    console.log('Processing pricing data...');
    const { competitorPrices, pricingRecommendations } = AmazonToDbAdapter.transformPricingToDatabase(
      amazonPricing, 
      products, 
      tenantId
    );
    
    const insertCompPriceStmt = db.prepare(`
      INSERT OR REPLACE INTO competitor_prices 
      (id, tenant_id, product_id, competitor_name, competitor_id, price, timestamp, source)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    `);
    
    competitorPrices.forEach(cp => {
      insertCompPriceStmt.run(
        cp.id, cp.tenant_id, cp.product_id, cp.competitor_name, 
        cp.competitor_id, cp.price, cp.timestamp, cp.source
      );
    });
    
    const insertPriceRecStmt = db.prepare(`
      INSERT OR REPLACE INTO pricing_recommendations 
      (id, tenant_id, product_id, current_price, recommended_price, confidence, expected_revenue, expected_margin, reasoning, status, created_at)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    `);
    
    pricingRecommendations.forEach(pr => {
      insertPriceRecStmt.run(
        pr.id, pr.tenant_id, pr.product_id, pr.current_price, pr.recommended_price,
        pr.confidence, pr.expected_revenue, pr.expected_margin, pr.reasoning, pr.status, pr.created_at
      );
    });
    
    // Step 7: Generate inventory alerts
    console.log('Generating inventory alerts...');
    const alerts = AmazonToDbAdapter.generateInventoryAlerts(products, salesRecords, tenantId);
    
    const insertAlertStmt = db.prepare(`
      INSERT OR REPLACE INTO inventory_alerts 
      (id, tenant_id, product_id, product_name, priority, title, message, recommendation, impact, actionable, is_dismissed, created_at)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    `);
    
    alerts.forEach(a => {
      insertAlertStmt.run(
        a.id, a.tenant_id, a.product_id, a.product_name, a.priority, a.title,
        a.message, a.recommendation, a.impact, a.actionable, a.is_dismissed, a.created_at
      );
    });
    
    // Step 8: Generate insights
    console.log('Generating insights...');
    const insights = AmazonToDbAdapter.generateInsights(products, salesRecords, competitorPrices, tenantId);
    
    const insertInsightStmt = db.prepare(`
      INSERT OR REPLACE INTO insights 
      (id, tenant_id, type, title, summary, details, recommendation, created_at)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    `);
    
    insights.forEach(i => {
      insertInsightStmt.run(
        i.id, i.tenant_id, i.type, i.title, i.summary, i.details, i.recommendation, i.created_at
      );
    });
    
    res.json({
      success: true,
      message: 'Amazon data synced successfully',
      stats: {
        products: products.length,
        salesRecords: salesRecords.length,
        inventoryUpdates: inventoryUpdates.length,
        competitorPrices: competitorPrices.length,
        pricingRecommendations: pricingRecommendations.length,
        alerts: alerts.length,
        insights: insights.length
      }
    });
    
  } catch (error) {
    console.error('Sync error:', error);
    res.status(500).json({
      success: false,
      error: error.message
    });
  }
});

// GET /api/sync/status - Check sync status
router.get('/status/:tenantId', (req, res) => {
  const { tenantId } = req.params;
  
  try {
    const stats = {
      products: db.prepare('SELECT COUNT(*) as count FROM products WHERE tenant_id = ?').get(tenantId).count,
      salesRecords: db.prepare('SELECT COUNT(*) as count FROM sales_records WHERE tenant_id = ?').get(tenantId).count,
      alerts: db.prepare('SELECT COUNT(*) as count FROM inventory_alerts WHERE tenant_id = ? AND is_dismissed = 0').get(tenantId).count,
      insights: db.prepare('SELECT COUNT(*) as count FROM insights WHERE tenant_id = ?').get(tenantId).count,
      lastSync: new Date().toISOString()
    };
    
    res.json({
      tenantId,
      stats,
      isHealthy: stats.products > 0
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

module.exports = router;
