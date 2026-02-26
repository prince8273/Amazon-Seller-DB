const { v4: uuidv4 } = require('uuid');

// 4 Different Sellers with Different Business Models
const TENANTS = [
  {
    id: 'tenant-001',
    seller_name: 'TechGear Pro',
    seller_id: 'A2XAMPLE1234',
    marketplace_ids: JSON.stringify(['ATVPDKIKX0DER', 'A2EUQ1WTGCTBG2']),
    business_type: 'Electronics & Accessories'
  },
  {
    id: 'tenant-002',
    seller_name: 'HomeStyle Living',
    seller_id: 'A3XAMPLE5678',
    marketplace_ids: JSON.stringify(['ATVPDKIKX0DER', 'A1PA6795UKMFR9']),
    business_type: 'Home & Kitchen'
  },
  {
    id: 'tenant-003',
    seller_name: 'FitLife Sports',
    seller_id: 'A4XAMPLE9012',
    marketplace_ids: JSON.stringify(['ATVPDKIKX0DER', 'A1F83G8C2ARO7P', 'A1VC38T7YXB528']),
    business_type: 'Sports & Outdoors'
  },
  {
    id: 'tenant-004',
    seller_name: 'BookWorm Treasures',
    seller_id: 'A5XAMPLE3456',
    marketplace_ids: JSON.stringify(['ATVPDKIKX0DER']),
    business_type: 'Books & Media'
  }
];

// Product Catalogs per Tenant
const PRODUCT_CATALOGS = {
  'tenant-001': [ // TechGear Pro - Electronics
    { category: 'Electronics', brand: 'TechGear', products: [
      'Wireless Bluetooth Headphones',
      'USB-C Fast Charger 65W',
      'Portable Power Bank 20000mAh',
      'Smartphone Camera Lens Kit',
      'LED Desk Lamp with USB Port',
      'Wireless Charging Pad',
      'HDMI Cable 4K 6ft',
      'Laptop Stand Aluminum',
      'Mechanical Gaming Keyboard',
      'Wireless Mouse Ergonomic'
    ]}
  ],
  'tenant-002': [ // HomeStyle Living - Home & Kitchen
    { category: 'Home & Kitchen', brand: 'HomeStyle', products: [
      'Stainless Steel Cookware Set 10-Piece',
      'Memory Foam Pillow Set of 2',
      'Cotton Bed Sheet Set Queen',
      'Kitchen Knife Set with Block',
      'Non-Stick Frying Pan 12 Inch',
      'Glass Food Storage Containers',
      'Bamboo Cutting Board Large',
      'Ceramic Dinnerware Set 16-Piece',
      'Stainless Steel Trash Can 13 Gallon',
      'Shower Curtain Waterproof'
    ]}
  ],
  'tenant-003': [ // FitLife Sports - Sports & Outdoors
    { category: 'Sports & Outdoors', brand: 'FitLife', products: [
      'Yoga Mat Extra Thick with Strap',
      'Resistance Bands Set of 5',
      'Adjustable Dumbbells 50lbs',
      'Foam Roller for Muscle Recovery',
      'Jump Rope Speed Training',
      'Gym Bag Duffel with Shoe Compartment',
      'Water Bottle Insulated 32oz',
      'Fitness Tracker Smart Watch',
      'Camping Tent 4-Person',
      'Hiking Backpack 40L'
    ]}
  ],
  'tenant-004': [ // BookWorm Treasures - Books
    { category: 'Books', brand: 'Various', products: [
      'The Art of Programming - Hardcover',
      'Modern Web Development Guide',
      'Data Science Fundamentals',
      'Machine Learning Basics',
      'Cloud Architecture Patterns',
      'Agile Project Management',
      'UX Design Principles',
      'Cybersecurity Essentials',
      'DevOps Handbook',
      'Software Testing Complete Guide'
    ]}
  ]
};

const MARKETPLACE_CONFIG = {
  'ATVPDKIKX0DER': { country: 'US', currency: 'USD', name: 'Amazon.com' },
  'A2EUQ1WTGCTBG2': { country: 'CA', currency: 'CAD', name: 'Amazon.ca' },
  'A1PA6795UKMFR9': { country: 'DE', currency: 'EUR', name: 'Amazon.de' },
  'A1F83G8C2ARO7P': { country: 'UK', currency: 'GBP', name: 'Amazon.co.uk' },
  'A1VC38T7YXB528': { country: 'JP', currency: 'JPY', name: 'Amazon.co.jp' }
};

function generateASIN() {
  return 'B0' + Math.random().toString(36).substr(2, 8).toUpperCase();
}

function generateSKU(brand, index) {
  return `${brand.toUpperCase()}-${String(index).padStart(4, '0')}-${Math.random().toString(36).substr(2, 4).toUpperCase()}`;
}

function generateProducts(tenantId) {
  const products = [];
  const catalog = PRODUCT_CATALOGS[tenantId];
  const tenant = TENANTS.find(t => t.id === tenantId);
  const marketplaceIds = JSON.parse(tenant.marketplace_ids);
  
  catalog.forEach(cat => {
    cat.products.forEach((productName, index) => {
      marketplaceIds.forEach(marketplaceId => {
        const asin = generateASIN();
        products.push({
          id: uuidv4(),
          tenant_id: tenantId,
          asin: asin,
          seller_sku: generateSKU(cat.brand, index),
          title: productName,
          category: cat.category,
          brand: cat.brand,
          condition: 'NewItem',
          marketplace_id: marketplaceId
        });
      });
    });
  });
  
  return products;
}

function generateOrders(tenantId, products, count = 50) {
  const orders = [];
  const orderItems = [];
  const statuses = ['Pending', 'Unshipped', 'PartiallyShipped', 'Shipped', 'Canceled'];
  
  for (let i = 0; i < count; i++) {
    const orderId = uuidv4();
    const amazonOrderId = `902-${Math.random().toString(36).substr(2, 9).toUpperCase()}`;
    const purchaseDate = new Date(Date.now() - Math.random() * 90 * 24 * 60 * 60 * 1000);
    
    // Select random products from this tenant
    const itemCount = Math.floor(Math.random() * 3) + 1;
    const selectedProducts = [];
    for (let j = 0; j < itemCount; j++) {
      selectedProducts.push(products[Math.floor(Math.random() * products.length)]);
    }
    
    const marketplace = MARKETPLACE_CONFIG[selectedProducts[0].marketplace_id];
    let totalAmount = 0;
    let totalShipped = 0;
    let totalUnshipped = 0;
    
    // Generate order items
    selectedProducts.forEach(product => {
      const quantity = Math.floor(Math.random() * 3) + 1;
      const shipped = Math.floor(Math.random() * (quantity + 1));
      const itemPrice = (Math.random() * 100 + 10).toFixed(2);
      const itemTax = (itemPrice * 0.08).toFixed(2);
      const shippingPrice = 5.99;
      const shippingTax = 0.48;
      const promotionDiscount = Math.random() > 0.7 ? (itemPrice * 0.1).toFixed(2) : 0;
      
      totalAmount += parseFloat(itemPrice) + parseFloat(itemTax) + shippingPrice + shippingTax - promotionDiscount;
      totalShipped += shipped;
      totalUnshipped += (quantity - shipped);
      
      orderItems.push({
        id: uuidv4(),
        tenant_id: tenantId,
        order_id: orderId,
        amazon_order_id: amazonOrderId,
        order_item_id: Math.random().toString(36).substr(2, 14),
        asin: product.asin,
        seller_sku: product.seller_sku,
        title: product.title,
        quantity_ordered: quantity,
        quantity_shipped: shipped,
        item_price_amount: itemPrice,
        item_price_currency: marketplace.currency,
        item_tax_amount: itemTax,
        shipping_price_amount: shippingPrice,
        shipping_tax_amount: shippingTax,
        promotion_discount_amount: promotionDiscount,
        promotion_discount_tax_amount: promotionDiscount > 0 ? (promotionDiscount * 0.08).toFixed(2) : 0,
        is_gift: false,
        is_transparency: false
      });
    });
    
    orders.push({
      id: orderId,
      tenant_id: tenantId,
      amazon_order_id: amazonOrderId,
      order_status: statuses[Math.floor(Math.random() * statuses.length)],
      purchase_date: purchaseDate.toISOString(),
      marketplace_id: selectedProducts[0].marketplace_id,
      last_update_date: new Date(purchaseDate.getTime() + Math.random() * 5 * 24 * 60 * 60 * 1000).toISOString(),
      order_total_amount: totalAmount.toFixed(2),
      order_total_currency: marketplace.currency,
      number_items_shipped: totalShipped,
      number_items_unshipped: totalUnshipped,
      payment_method: 'Other',
      shipment_service_level: 'Standard',
      order_type: 'StandardOrder',
      earliest_ship_date: new Date(purchaseDate.getTime() + 24 * 60 * 60 * 1000).toISOString(),
      latest_ship_date: new Date(purchaseDate.getTime() + 3 * 24 * 60 * 60 * 1000).toISOString(),
      earliest_delivery_date: new Date(purchaseDate.getTime() + 5 * 24 * 60 * 60 * 1000).toISOString(),
      latest_delivery_date: new Date(purchaseDate.getTime() + 10 * 24 * 60 * 60 * 1000).toISOString(),
      fulfillment_channel: Math.random() > 0.5 ? 'AFN' : 'MFN',
      ship_service_level: 'Std US D2D Dom'
    });
  }
  
  return { orders, orderItems };
}

function generateInventory(tenantId, products) {
  return products.map(product => ({
    id: uuidv4(),
    tenant_id: tenantId,
    asin: product.asin,
    seller_sku: product.seller_sku,
    fn_sku: `X00${Math.random().toString(36).substr(2, 7).toUpperCase()}`,
    condition: product.condition,
    marketplace_id: product.marketplace_id,
    fulfillable_quantity: Math.floor(Math.random() * 200),
    inbound_working_quantity: Math.floor(Math.random() * 50),
    inbound_shipped_quantity: Math.floor(Math.random() * 30),
    inbound_receiving_quantity: Math.floor(Math.random() * 20),
    reserved_quantity: Math.floor(Math.random() * 10),
    total_quantity: 0 // Will be calculated
  }));
}

module.exports = {
  TENANTS,
  PRODUCT_CATALOGS,
  MARKETPLACE_CONFIG,
  generateProducts,
  generateOrders,
  generateInventory
};
