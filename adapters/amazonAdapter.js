// Amazon SP-API → Internal Schema Adapter
const { generateOrders, getOrderItems } = require('../data/ordersData');
const { generateInventory } = require('../data/inventoryData');
const { generatePricing } = require('../data/pricingData');

class AmazonAdapter {
  
  // Normalize Orders → SalesSnapshot
  static normalizeOrdersToSales(orders, orderItems) {
    const salesByProduct = new Map();
    
    orders.forEach(order => {
      const items = orderItems.get(order.AmazonOrderId) || [];
      
      items.forEach(item => {
        const key = item.SellerSKU;
        
        if (!salesByProduct.has(key)) {
          salesByProduct.set(key, {
            productId: item.ASIN,
            sku: item.SellerSKU,
            asin: item.ASIN,
            title: item.Title,
            unitsSold: 0,
            revenue: 0,
            orders: 0
          });
        }
        
        const product = salesByProduct.get(key);
        product.unitsSold += item.QuantityOrdered;
        product.revenue += parseFloat(item.ItemPrice.Amount);
        product.orders += 1;
      });
    });
    
    return Array.from(salesByProduct.values());
  }
  
  // Normalize Inventory → InventorySnapshot
  static normalizeInventory(amazonInventory) {
    return amazonInventory.map(item => ({
      productId: item.asin,
      sku: item.sellerSku,
      asin: item.asin,
      fulfillableQuantity: item.inventoryDetails.fulfillableQuantity,
      inboundQuantity: item.inventoryDetails.inboundShippedQuantity,
      reservedQuantity: 0,
      totalQuantity: item.totalQuantity,
      lastUpdated: item.lastUpdatedTime
    }));
  }
  
  // Normalize Pricing → PricingSnapshot
  static normalizePricing(amazonPricing) {
    return amazonPricing.map(item => ({
      productId: item.ASIN,
      asin: item.ASIN,
      sku: item.SellerSKU,
      yourPrice: item.Price.ListingPrice.Amount,
      buyBoxPrice: item.BuyBoxPrices?.[0]?.ListingPrice?.Amount || item.Price.ListingPrice.Amount,
      competitorOffers: item.CompetitiveOffers || [],
      priceGap: 0,
      lastUpdated: new Date().toISOString()
    }));
  }
  
  // Calculate Days of Supply
  static calculateDaysOfSupply(inventory, salesData) {
    const salesMap = new Map(salesData.map(s => [s.sku, s.unitsSold / 30])); // daily velocity
    
    return inventory.map(inv => {
      const dailyVelocity = salesMap.get(inv.sku) || 0;
      const daysOfSupply = dailyVelocity > 0 ? Math.floor(inv.fulfillableQuantity / dailyVelocity) : 999;
      
      return {
        ...inv,
        dailySalesVelocity: dailyVelocity,
        daysOfSupply
      };
    });
  }
}

module.exports = AmazonAdapter;
