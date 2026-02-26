const db = require('./db');
const {
  TENANTS,
  generateProducts,
  generateOrders,
  generateInventory
} = require('./seedData');

async function seedDatabase() {
  try {
    await db.connect();
    await db.initialize();

    console.log('Seeding tenants...');
    for (const tenant of TENANTS) {
      await db.run(
        `INSERT OR REPLACE INTO tenants (id, seller_name, seller_id, marketplace_ids, business_type)
         VALUES (?, ?, ?, ?, ?)`,
        [tenant.id, tenant.seller_name, tenant.seller_id, tenant.marketplace_ids, tenant.business_type]
      );
    }
    console.log(`✓ Seeded ${TENANTS.length} tenants`);

    // Seed products, orders, and inventory for each tenant
    for (const tenant of TENANTS) {
      console.log(`\nSeeding data for ${tenant.seller_name}...`);
      
      // Products
      const products = generateProducts(tenant.id);
      for (const product of products) {
        await db.run(
          `INSERT OR REPLACE INTO products (id, tenant_id, asin, seller_sku, title, category, brand, condition, marketplace_id)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)`,
          [product.id, product.tenant_id, product.asin, product.seller_sku, product.title, 
           product.category, product.brand, product.condition, product.marketplace_id]
        );
      }
      console.log(`  ✓ Seeded ${products.length} products`);

      // Orders and Order Items
      const { orders, orderItems } = generateOrders(tenant.id, products, 100);
      for (const order of orders) {
        await db.run(
          `INSERT OR REPLACE INTO orders (id, tenant_id, amazon_order_id, order_status, purchase_date, 
           marketplace_id, last_update_date, order_total_amount, order_total_currency, 
           number_items_shipped, number_items_unshipped, payment_method, shipment_service_level, 
           order_type, earliest_ship_date, latest_ship_date, earliest_delivery_date, 
           latest_delivery_date, fulfillment_channel, ship_service_level)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
          [order.id, order.tenant_id, order.amazon_order_id, order.order_status, order.purchase_date,
           order.marketplace_id, order.last_update_date, order.order_total_amount, order.order_total_currency,
           order.number_items_shipped, order.number_items_unshipped, order.payment_method, 
           order.shipment_service_level, order.order_type, order.earliest_ship_date, order.latest_ship_date,
           order.earliest_delivery_date, order.latest_delivery_date, order.fulfillment_channel, 
           order.ship_service_level]
        );
      }
      console.log(`  ✓ Seeded ${orders.length} orders`);

      for (const item of orderItems) {
        await db.run(
          `INSERT OR REPLACE INTO order_items (id, tenant_id, order_id, amazon_order_id, order_item_id, 
           asin, seller_sku, title, quantity_ordered, quantity_shipped, item_price_amount, 
           item_price_currency, item_tax_amount, shipping_price_amount, shipping_tax_amount, 
           promotion_discount_amount, promotion_discount_tax_amount, is_gift, is_transparency)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
          [item.id, item.tenant_id, item.order_id, item.amazon_order_id, item.order_item_id,
           item.asin, item.seller_sku, item.title, item.quantity_ordered, item.quantity_shipped,
           item.item_price_amount, item.item_price_currency, item.item_tax_amount, 
           item.shipping_price_amount, item.shipping_tax_amount, item.promotion_discount_amount,
           item.promotion_discount_tax_amount, item.is_gift, item.is_transparency]
        );
      }
      console.log(`  ✓ Seeded ${orderItems.length} order items`);

      // Inventory
      const inventory = generateInventory(tenant.id, products);
      for (const inv of inventory) {
        const totalQty = inv.fulfillable_quantity + inv.inbound_working_quantity + 
                        inv.inbound_shipped_quantity + inv.inbound_receiving_quantity;
        await db.run(
          `INSERT OR REPLACE INTO inventory (id, tenant_id, asin, seller_sku, fn_sku, condition, 
           marketplace_id, fulfillable_quantity, inbound_working_quantity, inbound_shipped_quantity, 
           inbound_receiving_quantity, reserved_quantity, total_quantity)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
          [inv.id, inv.tenant_id, inv.asin, inv.seller_sku, inv.fn_sku, inv.condition,
           inv.marketplace_id, inv.fulfillable_quantity, inv.inbound_working_quantity,
           inv.inbound_shipped_quantity, inv.inbound_receiving_quantity, inv.reserved_quantity, totalQty]
        );
      }
      console.log(`  ✓ Seeded ${inventory.length} inventory records`);
    }

    console.log('\n✅ Database seeding completed successfully!');
    await db.close();
  } catch (error) {
    console.error('Error seeding database:', error);
    process.exit(1);
  }
}

// Run if called directly
if (require.main === module) {
  seedDatabase();
}

module.exports = seedDatabase;
