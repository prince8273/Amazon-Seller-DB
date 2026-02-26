const express = require('express');
const router = express.Router();
const { generateOrders, getOrderItems } = require('../data/ordersData');
const { generateInventory } = require('../data/inventoryData');

// POST /transform/sales-records - Aggregate orders to sales records
router.post('/sales-records', (req, res) => {
  const { startDate, endDate, marketplaceId } = req.body;
  
  // Generate sample orders
  const orders = generateOrders(50);
  const salesRecords = [];
  const salesBySkuDate = new Map();
  
  // Aggregate order items by SKU and date
  orders.forEach(order => {
    const orderDate = order.PurchaseDate.split('T')[0]; // Extract date
    const items = getOrderItems(order.AmazonOrderId);
    
    items.forEach(item => {
      const key = `${item.SellerSKU}_${orderDate}`;
      
      if (!salesBySkuDate.has(key)) {
        salesBySkuDate.set(key, {
          sku: item.SellerSKU,
          asin: item.ASIN,
          date: orderDate,
          quantity: 0,
          revenue: 0,
          marketplace: order.MarketplaceId,
          currency: item.Currency
        });
      }
      
      const record = salesBySkuDate.get(key);
      record.quantity += item.QuantityOrdered;
      record.revenue += parseFloat(item.TotalItemRevenue);
    });
  });
  
  // Convert to array
  salesBySkuDate.forEach(record => {
    salesRecords.push({
      ...record,
      revenue: record.revenue.toFixed(2)
    });
  });
  
  res.json({
    payload: {
      salesRecords: salesRecords,
      totalRecords: salesRecords.length,
      dateRange: {
        start: startDate || 'auto',
        end: endDate || 'auto'
      }
    }
  });
});

// POST /transform/products - Transform inventory to product catalog
router.post('/products', (req, res) => {
  const { marketplaceId } = req.body;
  
  const inventory = generateInventory(marketplaceId || 'ATVPDKIKX0DER');
  
  // Transform to Product model format
  const products = inventory.map(item => ({
    sku: item.sellerSku,
    normalizedSku: item.normalizedSku,
    name: item.productName,
    category: item.category,
    price: parseFloat(item.priceAmount),
    currency: item.currency,
    marketplace: 'Amazon',
    inventoryLevel: item.inventoryLevel,
    metadata: item.metadata
  }));
  
  res.json({
    payload: {
      products: products,
      totalProducts: products.length
    }
  });
});

// POST /transform/complete - Complete transformation (all data types)
router.post('/complete', (req, res) => {
  const { marketplaceId, orderCount } = req.body;
  
  // Generate all data
  const orders = generateOrders(orderCount || 50);
  const inventory = generateInventory(marketplaceId || 'ATVPDKIKX0DER');
  
  // Transform to database models
  const products = inventory.map(item => ({
    sku: item.sellerSku,
    normalizedSku: item.normalizedSku,
    name: item.productName,
    category: item.category,
    price: parseFloat(item.priceAmount),
    currency: item.currency,
    marketplace: 'Amazon',
    inventoryLevel: item.inventoryLevel,
    metadata: item.metadata
  }));
  
  // Aggregate sales records
  const salesBySkuDate = new Map();
  orders.forEach(order => {
    const orderDate = order.PurchaseDate.split('T')[0];
    const items = getOrderItems(order.AmazonOrderId);
    
    items.forEach(item => {
      const key = `${item.SellerSKU}_${orderDate}`;
      
      if (!salesBySkuDate.has(key)) {
        salesBySkuDate.set(key, {
          sku: item.SellerSKU,
          quantity: 0,
          revenue: 0,
          date: orderDate,
          marketplace: order.MarketplaceId
        });
      }
      
      const record = salesBySkuDate.get(key);
      record.quantity += item.QuantityOrdered;
      record.revenue += parseFloat(item.TotalItemRevenue);
    });
  });
  
  const salesRecords = [];
  salesBySkuDate.forEach(record => {
    salesRecords.push({
      ...record,
      revenue: record.revenue.toFixed(2)
    });
  });
  
  res.json({
    payload: {
      products: products,
      salesRecords: salesRecords,
      rawOrders: orders.length,
      summary: {
        totalProducts: products.length,
        totalSalesRecords: salesRecords.length,
        totalOrders: orders.length
      }
    }
  });
});

module.exports = router;
