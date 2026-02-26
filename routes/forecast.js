const express = require('express');
const router = express.Router();
const { generateInventory } = require('../data/inventoryData');

// GET /forecast/product/:id - Demand forecast for a product
router.get('/product/:id', (req, res) => {
  const { id } = req.params;
  const { horizon = 30 } = req.query;
  
  const inventory = generateInventory('ATVPDKIKX0DER');
  const product = inventory.find(p => p.asin === id) || inventory[0];
  
  // Generate forecast data
  const forecastHorizon = parseInt(horizon);
  const predictedDemand = [];
  const confidenceIntervals = [];
  const baseDemand = 10;
  
  for (let i = 0; i < forecastHorizon; i++) {
    const seasonality = Math.sin(i / 7 * Math.PI) * 3;
    const trend = i * 0.1;
    const noise = Math.random() * 2 - 1;
    const demand = Math.max(0, baseDemand + seasonality + trend + noise);
    
    predictedDemand.push(parseFloat(demand.toFixed(1)));
    confidenceIntervals.push([
      parseFloat((demand * 0.8).toFixed(1)),
      parseFloat((demand * 1.2).toFixed(1))
    ]);
  }
  
  // Calculate stockout risk
  const currentInventory = product.inventoryLevel;
  const avgDailyDemand = predictedDemand.reduce((a, b) => a + b, 0) / predictedDemand.length;
  const daysUntilStockout = Math.floor(currentInventory / avgDailyDemand);
  
  const alerts = [];
  if (daysUntilStockout < 7) {
    alerts.push({
      alert_type: 'stockout_risk',
      severity: 'critical',
      product_id: product.asin,
      current_inventory: currentInventory,
      recommended_action: `Reorder ${Math.ceil(avgDailyDemand * 30)} units immediately`,
      days_until_stockout: daysUntilStockout
    });
  } else if (daysUntilStockout < 14) {
    alerts.push({
      alert_type: 'reorder_point',
      severity: 'high',
      product_id: product.asin,
      current_inventory: currentInventory,
      recommended_action: `Plan reorder of ${Math.ceil(avgDailyDemand * 30)} units`,
      days_until_stockout: daysUntilStockout
    });
  }
  
  res.json({
    payload: {
      product_id: product.asin,
      product_name: product.productName,
      forecast_horizon_days: forecastHorizon,
      predicted_demand: predictedDemand,
      confidence_intervals: confidenceIntervals,
      seasonality_detected: true,
      seasonality_pattern: {
        detected: true,
        period: 7,
        strength: 0.65,
        peaks: [7, 14, 21, 28]
      },
      inventory_alerts: alerts,
      confidence_score: 0.82,
      model_version: 'v1.2.0',
      current_inventory: currentInventory,
      avg_daily_demand: parseFloat(avgDailyDemand.toFixed(1)),
      days_until_stockout: daysUntilStockout,
      created_at: new Date().toISOString()
    }
  });
});

// GET /forecast/alerts - All inventory alerts
router.get('/alerts', (req, res) => {
  const inventory = generateInventory('ATVPDKIKX0DER');
  const alerts = [];
  
  inventory.forEach(product => {
    const avgDailyDemand = 5 + Math.random() * 5;
    const daysUntilStockout = Math.floor(product.inventoryLevel / avgDailyDemand);
    
    if (daysUntilStockout < 7 && product.inventoryLevel > 0) {
      alerts.push({
        alert_type: 'stockout_risk',
        severity: daysUntilStockout < 3 ? 'critical' : 'high',
        product_id: product.asin,
        product_name: product.productName,
        sku: product.sellerSku,
        current_inventory: product.inventoryLevel,
        recommended_action: `Reorder ${Math.ceil(avgDailyDemand * 30)} units`,
        days_until_stockout: daysUntilStockout,
        created_at: new Date().toISOString()
      });
    } else if (product.inventoryLevel === 0) {
      alerts.push({
        alert_type: 'stockout_risk',
        severity: 'critical',
        product_id: product.asin,
        product_name: product.productName,
        sku: product.sellerSku,
        current_inventory: 0,
        recommended_action: 'Reorder immediately - currently out of stock',
        days_until_stockout: 0,
        created_at: new Date().toISOString()
      });
    }
  });
  
  res.json({
    payload: {
      alerts: alerts.sort((a, b) => a.days_until_stockout - b.days_until_stockout).slice(0, 20),
      total_alerts: alerts.length,
      critical_count: alerts.filter(a => a.severity === 'critical').length,
      high_count: alerts.filter(a => a.severity === 'high').length
    }
  });
});

module.exports = router;
