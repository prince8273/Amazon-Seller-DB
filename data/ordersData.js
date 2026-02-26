const mockOrders = new Map();
const mockOrderItems = new Map();

// Marketplace configurations with currency mapping
const marketplaceConfig = {
  'ATVPDKIKX0DER': { country: 'US', currency: 'USD', name: 'Amazon.com' },
  'A2EUQ1WTGCTBG2': { country: 'CA', currency: 'CAD', name: 'Amazon.ca' },
  'A1PA6795UKMFR9': { country: 'DE', currency: 'EUR', name: 'Amazon.de' },
  'A1F83G8C2ARO7P': { country: 'UK', currency: 'GBP', name: 'Amazon.co.uk' },
  'A1VC38T7YXB528': { country: 'JP', currency: 'JPY', name: 'Amazon.co.jp' }
};

function generateOrders(count = 10) {
  const orders = [];
  const statuses = ['Pending', 'Unshipped', 'PartiallyShipped', 'Shipped', 'Canceled', 'Unfulfillable'];
  const marketplaceIds = Object.keys(marketplaceConfig);
  
  for (let i = 0; i < count; i++) {
    const orderId = `902-${Math.random().toString(36).substr(2, 9).toUpperCase()}`;
    const marketplaceId = marketplaceIds[Math.floor(Math.random() * marketplaceIds.length)];
    const marketplace = marketplaceConfig[marketplaceId];
    const purchaseDate = new Date(Date.now() - Math.random() * 90 * 24 * 60 * 60 * 1000);
    const lastUpdateDate = new Date(purchaseDate.getTime() + Math.random() * 5 * 24 * 60 * 60 * 1000);
    
    // Generate order items first to ensure consistency
    const items = generateOrderItemsForOrder(orderId, marketplace);
    const totalAmount = items.reduce((sum, item) => {
      return sum + parseFloat(item.ItemPrice.Amount) + parseFloat(item.ItemTax.Amount) + 
             parseFloat(item.ShippingPrice.Amount) + parseFloat(item.ShippingTax.Amount) -
             parseFloat(item.PromotionDiscount.Amount);
    }, 0);
    
    const totalQuantity = items.reduce((sum, item) => sum + item.QuantityOrdered, 0);
    const shippedQuantity = items.reduce((sum, item) => sum + item.QuantityShipped, 0);
    
    const order = {
      AmazonOrderId: orderId,
      OrderStatus: statuses[Math.floor(Math.random() * statuses.length)],
      PurchaseDate: purchaseDate.toISOString(),
      MarketplaceId: marketplaceId,
      LastUpdateDate: lastUpdateDate.toISOString(),
      OrderTotal: {
        CurrencyCode: marketplace.currency,
        Amount: totalAmount.toFixed(2)
      },
      NumberOfItemsShipped: shippedQuantity,
      NumberOfItemsUnshipped: totalQuantity - shippedQuantity,
      PaymentMethod: 'Other',
      ShipmentServiceLevelCategory: 'Standard',
      OrderType: 'StandardOrder',
      EarliestShipDate: new Date(purchaseDate.getTime() + 24 * 60 * 60 * 1000).toISOString(),
      LatestShipDate: new Date(purchaseDate.getTime() + 3 * 24 * 60 * 60 * 1000).toISOString(),
      EarliestDeliveryDate: new Date(purchaseDate.getTime() + 5 * 24 * 60 * 60 * 1000).toISOString(),
      LatestDeliveryDate: new Date(purchaseDate.getTime() + 10 * 24 * 60 * 60 * 1000).toISOString(),
      FulfillmentChannel: Math.random() > 0.5 ? 'AFN' : 'MFN',
      ShipServiceLevel: 'Std US D2D Dom',
      // Flattened fields for easier database integration
      OrderTotalAmount: totalAmount.toFixed(2),
      OrderTotalCurrency: marketplace.currency,
      MarketplaceName: marketplace.name,
      MarketplaceCountry: marketplace.country
    };
    
    orders.push(order);
    mockOrders.set(orderId, order);
    mockOrderItems.set(orderId, items);
  }
  
  return orders;
}

function generateOrderItemsForOrder(orderId, marketplace) {
  const itemCount = Math.floor(Math.random() * 3) + 1;
  const items = [];
  
  for (let i = 0; i < itemCount; i++) {
    const quantity = Math.floor(Math.random() * 3) + 1;
    const shippedQty = Math.floor(Math.random() * (quantity + 1));
    const itemPrice = (Math.random() * 100 + 10).toFixed(2);
    const itemTax = (itemPrice * 0.08).toFixed(2);
    const shippingPrice = '5.99';
    const shippingTax = '0.48';
    const promotionDiscount = Math.random() > 0.7 ? (itemPrice * 0.1).toFixed(2) : '0.00';
    const promotionDiscountTax = promotionDiscount !== '0.00' ? (promotionDiscount * 0.08).toFixed(2) : '0.00';
    
    const asin = `B0${Math.random().toString(36).substr(2, 8).toUpperCase()}`;
    const sku = `SKU-${Math.random().toString(36).substr(2, 8).toUpperCase()}`;
    
    items.push({
      OrderItemId: `${Math.random().toString(36).substr(2, 14)}`,
      ASIN: asin,
      SellerSKU: sku,
      Title: `Sample Product ${asin}`,
      QuantityOrdered: quantity,
      QuantityShipped: shippedQty,
      ItemPrice: {
        CurrencyCode: marketplace.currency,
        Amount: itemPrice
      },
      ItemTax: {
        CurrencyCode: marketplace.currency,
        Amount: itemTax
      },
      ShippingPrice: {
        CurrencyCode: marketplace.currency,
        Amount: shippingPrice
      },
      ShippingTax: {
        CurrencyCode: marketplace.currency,
        Amount: shippingTax
      },
      PromotionDiscount: {
        CurrencyCode: marketplace.currency,
        Amount: promotionDiscount
      },
      PromotionDiscountTax: {
        CurrencyCode: marketplace.currency,
        Amount: promotionDiscountTax
      },
      IsGift: false,
      IsTransparency: false,
      ProductInfo: {
        NumberOfItems: 1
      },
      TaxCollection: {
        Model: 'MarketplaceFacilitator',
        ResponsibleParty: 'Amazon Services, Inc.'
      },
      // Flattened fields for easier database integration
      ItemPriceAmount: itemPrice,
      ItemTaxAmount: itemTax,
      ShippingPriceAmount: shippingPrice,
      ShippingTaxAmount: shippingTax,
      PromotionDiscountAmount: promotionDiscount,
      TotalItemRevenue: (parseFloat(itemPrice) + parseFloat(itemTax) + parseFloat(shippingPrice) + 
                        parseFloat(shippingTax) - parseFloat(promotionDiscount) - parseFloat(promotionDiscountTax)).toFixed(2),
      Currency: marketplace.currency
    });
  }
  
  return items;
}

function getOrderById(orderId) {
  return mockOrders.get(orderId) || null;
}

function getOrderItems(orderId) {
  // Return pre-generated items for consistency
  return mockOrderItems.get(orderId) || [];
}

module.exports = { generateOrders, getOrderById, getOrderItems };
