const marketplaceConfig = {
  'ATVPDKIKX0DER': { country: 'US', currency: 'USD' },
  'A2EUQ1WTGCTBG2': { country: 'CA', currency: 'CAD' },
  'A1PA6795UKMFR9': { country: 'DE', currency: 'EUR' },
  'A1F83G8C2ARO7P': { country: 'UK', currency: 'GBP' },
  'A1VC38T7YXB528': { country: 'JP', currency: 'JPY' }
};

const productCategories = [
  'Electronics', 'Home & Kitchen', 'Sports & Outdoors', 
  'Books', 'Clothing', 'Toys & Games', 'Health & Personal Care',
  'Beauty', 'Automotive', 'Office Products'
];

function generateInventory(marketplaceId = 'ATVPDKIKX0DER') {
  const inventory = [];
  const conditions = ['NewItem', 'UsedLikeNew', 'UsedVeryGood'];
  const marketplace = marketplaceConfig[marketplaceId] || marketplaceConfig['ATVPDKIKX0DER'];
  
  for (let i = 0; i < 20; i++) {
    const asin = `B0${Math.random().toString(36).substr(2, 8).toUpperCase()}`;
    const sku = `SKU-${Math.random().toString(36).substr(2, 8).toUpperCase()}`;
    const normalizedSku = `NORM-${sku}`;
    const fulfillableQty = Math.floor(Math.random() * 100);
    const inboundWorking = Math.floor(Math.random() * 20);
    const inboundShipped = Math.floor(Math.random() * 30);
    const inboundReceiving = Math.floor(Math.random() * 10);
    const totalQty = fulfillableQty + inboundWorking + inboundShipped + inboundReceiving;
    const price = (Math.random() * 100 + 10).toFixed(2);
    const category = productCategories[Math.floor(Math.random() * productCategories.length)];
    
    inventory.push({
      asin: asin,
      fnSku: `X00${Math.random().toString(36).substr(2, 7).toUpperCase()}`,
      sellerSku: sku,
      normalizedSku: normalizedSku,
      condition: conditions[Math.floor(Math.random() * conditions.length)],
      inventoryDetails: {
        fulfillableQuantity: fulfillableQty,
        inboundWorkingQuantity: inboundWorking,
        inboundShippedQuantity: inboundShipped,
        inboundReceivingQuantity: inboundReceiving
      },
      lastUpdatedTime: new Date().toISOString(),
      productName: `Sample Product ${asin}`,
      category: category,
      totalQuantity: totalQty,
      // Nested price structure (Amazon format)
      price: {
        amount: price,
        currencyCode: marketplace.currency
      },
      marketplaceId: marketplaceId,
      // Flattened fields for database integration
      priceAmount: price,
      currency: marketplace.currency,
      inventoryLevel: fulfillableQty,
      reservedQuantity: inboundWorking + inboundShipped + inboundReceiving,
      // Business intelligence fields
      stockStatus: fulfillableQty === 0 ? 'OUT_OF_STOCK' : fulfillableQty < 10 ? 'LOW_STOCK' : 'IN_STOCK',
      daysOfInventory: fulfillableQty > 0 ? Math.floor(fulfillableQty / (Math.random() * 5 + 1)) : 0,
      // Metadata for Product.metadata field
      metadata: {
        asin: asin,
        condition: conditions[Math.floor(Math.random() * conditions.length)],
        fnSku: `X00${Math.random().toString(36).substr(2, 7).toUpperCase()}`,
        inboundDetails: {
          working: inboundWorking,
          shipped: inboundShipped,
          receiving: inboundReceiving
        }
      }
    });
  }
  
  return inventory;
}

module.exports = { generateInventory };
