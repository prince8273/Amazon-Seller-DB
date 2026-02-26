// Amazon SP-API → Database Adapter
// Transforms Amazon raw data into database-ready records

const { v4: uuidv4 } = require('uuid');

class AmazonToDbAdapter {
  
  /**
   * Transform Amazon Orders + OrderItems → products + sales_records
   */
  static transformOrdersToDatabase(orders, orderItemsMap, tenantId) {
    const products = new Map();
    const salesRecords = [];
    
    orders.forEach(order => {
      const items = orderItemsMap.get(order.AmazonOrderId) || [];
      const orderDate = new Date(order.PurchaseDate).toISOString().split('T')[0];
      
      items.forEach(item => {
        const productKey = item.SellerSKU;
        
        // Build product record
        if (!products.has(productKey)) {
          products.set(productKey, {
            id: uuidv4(),
            tenant_id: tenantId,
            sku: item.SellerSKU,
            normalized_sku: item.SellerSKU.toLowerCase(),
            name: item.Title,
            category: 'General',
            price: parseFloat(item.ItemPrice.Amount),
            cost: parseFloat(item.ItemPrice.Amount) * 0.6, // Assume 40% margin
            currency: item.ItemPrice.CurrencyCode,
            marketplace: order.MarketplaceName || 'Amazon',
            inventory_level: 0, // Will be updated from inventory API
            created_at: new Date().toISOString(),
            updated_at: new Date().toISOString()
          });
        }
        
        // Build sales record
        const product = products.get(productKey);
        const revenue = parseFloat(item.ItemPrice.Amount) + 
                       parseFloat(item.ItemTax.Amount) + 
                       parseFloat(item.ShippingPrice.Amount) - 
                       parseFloat(item.PromotionDiscount.Amount);
        
        salesRecords.push({
          id: uuidv4(),
          tenant_id: tenantId,
          product_id: product.id,
          quantity: item.QuantityOrdered,
          revenue: revenue,
          date: orderDate,
          marketplace: order.MarketplaceName || 'Amazon',
          created_at: new Date().toISOString()
        });
      });
    });
    
    return {
      products: Array.from(products.values()),
      salesRecords
    };
  }
  
  /**
   * Transform Amazon Inventory → Update products.inventory_level
   */
  static transformInventoryToDatabase(amazonInventory, existingProducts, tenantId) {
    const inventoryUpdates = [];
    
    amazonInventory.forEach(item => {
      const product = existingProducts.find(p => p.sku === item.sellerSku);
      
      if (product) {
        inventoryUpdates.push({
          product_id: product.id,
          inventory_level: item.inventoryDetails.fulfillableQuantity,
          updated_at: new Date().toISOString()
        });
      }
    });
    
    return inventoryUpdates;
  }
  
  /**
   * Transform Amazon Pricing → competitor_prices + pricing_recommendations
   */
  static transformPricingToDatabase(amazonPricing, existingProducts, tenantId) {
    const competitorPrices = [];
    const pricingRecommendations = [];
    
    amazonPricing.forEach(item => {
      const product = existingProducts.find(p => p.sku === item.SellerSKU);
      
      if (!product) return;
      
      const yourPrice = parseFloat(item.Price.ListingPrice.Amount);
      const buyBoxPrice = item.BuyBoxPrices?.[0]?.ListingPrice?.Amount 
        ? parseFloat(item.BuyBoxPrices[0].ListingPrice.Amount) 
        : yourPrice;
      
      // Add competitor prices
      if (item.CompetitiveOffers) {
        item.CompetitiveOffers.forEach((offer, idx) => {
          competitorPrices.push({
            id: uuidv4(),
            tenant_id: tenantId,
            product_id: product.id,
            competitor_name: `Competitor ${String.fromCharCode(65 + idx)}`,
            competitor_id: offer.SellerId || null,
            price: parseFloat(offer.ListingPrice.Amount),
            timestamp: new Date().toISOString(),
            source: 'amazon-sp-api'
          });
        });
      }
      
      // Generate pricing recommendation
      const priceGap = yourPrice - buyBoxPrice;
      if (Math.abs(priceGap) > 1) {
        const recommendedPrice = buyBoxPrice - 0.50; // Undercut by $0.50
        
        pricingRecommendations.push({
          id: uuidv4(),
          tenant_id: tenantId,
          product_id: product.id,
          current_price: yourPrice,
          recommended_price: recommendedPrice,
          confidence: 0.85,
          expected_revenue: recommendedPrice * 1.15, // Assume 15% sales lift
          expected_margin: (recommendedPrice - product.cost) / recommendedPrice,
          reasoning: priceGap > 0 
            ? `Your price is $${priceGap.toFixed(2)} above Buy Box. Lower to win more sales.`
            : `Your price is competitive. Consider small increase for margin.`,
          status: 'pending',
          created_at: new Date().toISOString()
        });
      }
    });
    
    return { competitorPrices, pricingRecommendations };
  }
  
  /**
   * Calculate inventory alerts from sales velocity
   */
  static generateInventoryAlerts(products, salesRecords, tenantId) {
    const alerts = [];
    
    products.forEach(product => {
      // Calculate daily sales velocity (last 30 days)
      const productSales = salesRecords.filter(s => s.product_id === product.id);
      const totalQuantity = productSales.reduce((sum, s) => sum + s.quantity, 0);
      const dailyVelocity = totalQuantity / 30;
      const daysOfSupply = dailyVelocity > 0 ? product.inventory_level / dailyVelocity : 999;
      
      if (product.inventory_level === 0) {
        alerts.push({
          id: uuidv4(),
          tenant_id: tenantId,
          product_id: product.id,
          product_name: product.name,
          priority: 'critical',
          title: 'Out of Stock',
          message: `${product.name} is completely out of stock`,
          recommendation: 'Order immediately to resume sales',
          impact: `Losing $${(dailyVelocity * product.price * 7).toFixed(2)} per week`,
          actionable: true,
          is_dismissed: false,
          created_at: new Date().toISOString()
        });
      } else if (daysOfSupply < 7) {
        alerts.push({
          id: uuidv4(),
          tenant_id: tenantId,
          product_id: product.id,
          product_name: product.name,
          priority: 'critical',
          title: 'Stock Out Risk',
          message: `${product.name} will run out in ${Math.floor(daysOfSupply)} days`,
          recommendation: `Order minimum ${Math.ceil(dailyVelocity * 30)} units`,
          impact: `Risk of stockout affecting ${Math.ceil(dailyVelocity * 7)} weekly sales`,
          actionable: true,
          is_dismissed: false,
          created_at: new Date().toISOString()
        });
      } else if (daysOfSupply < 14) {
        alerts.push({
          id: uuidv4(),
          tenant_id: tenantId,
          product_id: product.id,
          product_name: product.name,
          priority: 'warning',
          title: 'Low Stock Warning',
          message: `${product.name} has ${product.inventory_level} units (${Math.floor(daysOfSupply)} days supply)`,
          recommendation: `Plan reorder for ${Math.ceil(dailyVelocity * 30)} units`,
          impact: 'Moderate risk',
          actionable: true,
          is_dismissed: false,
          created_at: new Date().toISOString()
        });
      }
    });
    
    return alerts;
  }
  
  /**
   * Generate dashboard insights from data
   */
  static generateInsights(products, salesRecords, competitorPrices, tenantId) {
    const insights = [];
    
    // Revenue trend insight
    const totalRevenue = salesRecords.reduce((sum, s) => sum + s.revenue, 0);
    insights.push({
      id: uuidv4(),
      tenant_id: tenantId,
      type: 'trend',
      title: 'Revenue Performance',
      summary: `Generated $${totalRevenue.toFixed(2)} in recent period`,
      details: `Based on ${salesRecords.length} sales transactions`,
      recommendation: 'Continue current strategy',
      created_at: new Date().toISOString()
    });
    
    // Pricing opportunity insight
    const pricingOpportunities = products.filter(p => {
      const compPrices = competitorPrices.filter(cp => cp.product_id === p.id);
      if (compPrices.length === 0) return false;
      const avgCompPrice = compPrices.reduce((sum, cp) => sum + cp.price, 0) / compPrices.length;
      return p.price < avgCompPrice * 0.9; // Priced 10% below average
    });
    
    if (pricingOpportunities.length > 0) {
      insights.push({
        id: uuidv4(),
        tenant_id: tenantId,
        type: 'opportunity',
        title: 'Pricing Opportunity Detected',
        summary: `${pricingOpportunities.length} products priced below market average`,
        details: 'You can increase prices without losing competitiveness',
        recommendation: 'Review pricing recommendations page',
        created_at: new Date().toISOString()
      });
    }
    
    return insights;
  }
}

module.exports = AmazonToDbAdapter;
