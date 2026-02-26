const express = require('express');
const router = express.Router();
const { generateOrders, getOrderItems } = require('../data/ordersData');
const { generateInventory } = require('../data/inventoryData');

// GET /dashboard/stats - KPI metrics for dashboard
router.get('/stats', (req, res) => {
  const { date_range } = req.query;
  
  // Generate sample data
  const orders = generateOrders(100);
  const inventory = generateInventory('ATVPDKIKX0DER');
  
  // Calculate KPIs
  let totalRevenue = 0;
  let totalOrders = orders.length;
  let totalQuantity = 0;
  
  orders.forEach(order => {
    totalRevenue += parseFloat(order.OrderTotalAmount);
    const items = getOrderItems(order.AmazonOrderId);
    items.forEach(item => {
      totalQuantity += item.QuantityOrdered;
    });
  });
  
  // Calculate inventory health
  const lowStockProducts = inventory.filter(p => p.inventoryLevel < 10).length;
  const outOfStockProducts = inventory.filter(p => p.inventoryLevel === 0).length;
  const inventoryHealthScore = ((inventory.length - outOfStockProducts - lowStockProducts) / inventory.length * 100).toFixed(1);
  
  // Mock trends (would be calculated from historical data)
  const previousRevenue = totalRevenue * 0.92;
  const previousOrders = totalOrders * 0.95;
  const previousInventoryHealth = parseFloat(inventoryHealthScore) - 5;
  
  res.json({
    payload: {
      gmv: {
        value: totalRevenue.toFixed(2),
        change: ((totalRevenue - previousRevenue) / previousRevenue * 100).toFixed(1),
        trend: totalRevenue > previousRevenue ? 'up' : 'down',
        currency: 'USD'
      },
      margin: {
        value: 28.5,
        change: 2.3,
        trend: 'up'
      },
      conversion: {
        value: 3.2,
        change: -0.5,
        trend: 'down'
      },
      inventory_health: {
        value: parseFloat(inventoryHealthScore),
        at_risk_products: lowStockProducts + outOfStockProducts,
        out_of_stock: outOfStockProducts,
        low_stock: lowStockProducts,
        change: (parseFloat(inventoryHealthScore) - previousInventoryHealth).toFixed(1),
        trend: parseFloat(inventoryHealthScore) > previousInventoryHealth ? 'up' : 'down'
      },
      total_orders: totalOrders,
      total_products: inventory.length,
      average_order_value: (totalRevenue / totalOrders).toFixed(2)
    }
  });
});

// GET /dashboard/trends - Trend data for charts
router.get('/trends', (req, res) => {
  const { days = 30 } = req.query;
  
  const trends = [];
  const today = new Date();
  
  for (let i = parseInt(days) - 1; i >= 0; i--) {
    const date = new Date(today);
    date.setDate(date.getDate() - i);
    
    trends.push({
      date: date.toISOString().split('T')[0],
      sales: Math.floor(Math.random() * 50 + 20),
      revenue: (Math.random() * 5000 + 2000).toFixed(2),
      orders: Math.floor(Math.random() * 30 + 10)
    });
  }
  
  res.json({
    payload: {
      trends: trends,
      period: `${days} days`
    }
  });
});

// GET /dashboard/alerts - Active alerts
router.get('/alerts', (req, res) => {
  const inventory = generateInventory('ATVPDKIKX0DER');
  const alerts = [];
  
  // Generate inventory alerts
  inventory.forEach(item => {
    if (item.inventoryLevel === 0) {
      alerts.push({
        id: `alert-${item.asin}`,
        type: 'inventory',
        severity: 'critical',
        title: 'Out of Stock',
        description: `${item.productName} is out of stock`,
        product_id: item.asin,
        product_sku: item.sellerSku,
        created_at: new Date().toISOString(),
        action_required: true,
        recommended_action: 'Reorder immediately'
      });
    } else if (item.inventoryLevel < 10) {
      alerts.push({
        id: `alert-${item.asin}`,
        type: 'inventory',
        severity: 'high',
        title: 'Low Stock Warning',
        description: `${item.productName} has only ${item.inventoryLevel} units remaining`,
        product_id: item.asin,
        product_sku: item.sellerSku,
        created_at: new Date().toISOString(),
        action_required: true,
        recommended_action: `Reorder ${Math.max(50 - item.inventoryLevel, 20)} units`
      });
    }
  });
  
  // Add some mock pricing alerts
  if (Math.random() > 0.5) {
    alerts.push({
      id: 'alert-pricing-1',
      type: 'pricing',
      severity: 'medium',
      title: 'Price Optimization Opportunity',
      description: 'Competitor prices dropped 15% on Electronics category',
      created_at: new Date().toISOString(),
      action_required: false,
      recommended_action: 'Review pricing strategy'
    });
  }
  
  res.json({
    payload: {
      alerts: alerts.slice(0, 10),
      total_alerts: alerts.length,
      critical_count: alerts.filter(a => a.severity === 'critical').length,
      high_count: alerts.filter(a => a.severity === 'high').length
    }
  });
});

// GET /dashboard/insights - Quick insights
router.get('/insights', (req, res) => {
  const insights = [
    {
      id: 'insight-1',
      type: 'opportunity',
      title: 'Pricing Opportunity Detected',
      description: 'Electronics category shows 12% price gap vs competitors',
      confidence: 0.85,
      impact: 'high',
      related_products: ['B0ABC123', 'B0DEF456'],
      created_at: new Date().toISOString()
    },
    {
      id: 'insight-2',
      type: 'risk',
      title: 'Stockout Risk',
      description: '5 products at risk of stockout within 7 days',
      confidence: 0.92,
      impact: 'high',
      related_products: ['B0GHI789', 'B0JKL012'],
      created_at: new Date().toISOString()
    },
    {
      id: 'insight-3',
      type: 'trend',
      title: 'Demand Surge Detected',
      description: 'Sports & Outdoors category showing 25% increase in demand',
      confidence: 0.78,
      impact: 'medium',
      related_products: ['B0MNO345'],
      created_at: new Date().toISOString()
    }
  ];
  
  res.json({
    payload: {
      insights: insights
    }
  });
});

module.exports = router;
