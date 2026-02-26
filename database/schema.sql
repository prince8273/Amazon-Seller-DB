-- Multi-Tenant Amazon Seller Mock Database Schema

-- Tenants (Sellers)
CREATE TABLE IF NOT EXISTS tenants (
  id VARCHAR(36) PRIMARY KEY,
  seller_name VARCHAR(255) NOT NULL,
  seller_id VARCHAR(50) UNIQUE NOT NULL,
  marketplace_ids TEXT, -- JSON array of marketplace IDs
  business_type VARCHAR(100),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Products (per tenant)
CREATE TABLE IF NOT EXISTS products (
  id VARCHAR(36) PRIMARY KEY,
  tenant_id VARCHAR(36) NOT NULL,
  asin VARCHAR(20) NOT NULL,
  seller_sku VARCHAR(100) NOT NULL,
  title VARCHAR(500) NOT NULL,
  category VARCHAR(100),
  brand VARCHAR(100),
  condition VARCHAR(50) DEFAULT 'NewItem',
  marketplace_id VARCHAR(50) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (tenant_id) REFERENCES tenants(id),
  UNIQUE(tenant_id, seller_sku, marketplace_id)
);

-- Orders
CREATE TABLE IF NOT EXISTS orders (
  id VARCHAR(36) PRIMARY KEY,
  tenant_id VARCHAR(36) NOT NULL,
  amazon_order_id VARCHAR(50) UNIQUE NOT NULL,
  order_status VARCHAR(50) NOT NULL,
  purchase_date TIMESTAMP NOT NULL,
  marketplace_id VARCHAR(50) NOT NULL,
  last_update_date TIMESTAMP NOT NULL,
  order_total_amount DECIMAL(10, 2) NOT NULL,
  order_total_currency VARCHAR(3) NOT NULL,
  number_items_shipped INT DEFAULT 0,
  number_items_unshipped INT DEFAULT 0,
  payment_method VARCHAR(50),
  shipment_service_level VARCHAR(50),
  order_type VARCHAR(50),
  earliest_ship_date TIMESTAMP,
  latest_ship_date TIMESTAMP,
  earliest_delivery_date TIMESTAMP,
  latest_delivery_date TIMESTAMP,
  fulfillment_channel VARCHAR(10),
  ship_service_level VARCHAR(50),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (tenant_id) REFERENCES tenants(id)
);

-- Order Items
CREATE TABLE IF NOT EXISTS order_items (
  id VARCHAR(36) PRIMARY KEY,
  tenant_id VARCHAR(36) NOT NULL,
  order_id VARCHAR(36) NOT NULL,
  amazon_order_id VARCHAR(50) NOT NULL,
  order_item_id VARCHAR(50) UNIQUE NOT NULL,
  asin VARCHAR(20) NOT NULL,
  seller_sku VARCHAR(100) NOT NULL,
  title VARCHAR(500) NOT NULL,
  quantity_ordered INT NOT NULL,
  quantity_shipped INT NOT NULL,
  item_price_amount DECIMAL(10, 2) NOT NULL,
  item_price_currency VARCHAR(3) NOT NULL,
  item_tax_amount DECIMAL(10, 2) DEFAULT 0,
  shipping_price_amount DECIMAL(10, 2) DEFAULT 0,
  shipping_tax_amount DECIMAL(10, 2) DEFAULT 0,
  promotion_discount_amount DECIMAL(10, 2) DEFAULT 0,
  promotion_discount_tax_amount DECIMAL(10, 2) DEFAULT 0,
  is_gift BOOLEAN DEFAULT FALSE,
  is_transparency BOOLEAN DEFAULT FALSE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (tenant_id) REFERENCES tenants(id),
  FOREIGN KEY (order_id) REFERENCES orders(id)
);

-- Inventory
CREATE TABLE IF NOT EXISTS inventory (
  id VARCHAR(36) PRIMARY KEY,
  tenant_id VARCHAR(36) NOT NULL,
  asin VARCHAR(20) NOT NULL,
  seller_sku VARCHAR(100) NOT NULL,
  fn_sku VARCHAR(50),
  condition VARCHAR(50) DEFAULT 'NewItem',
  marketplace_id VARCHAR(50) NOT NULL,
  fulfillable_quantity INT DEFAULT 0,
  inbound_working_quantity INT DEFAULT 0,
  inbound_shipped_quantity INT DEFAULT 0,
  inbound_receiving_quantity INT DEFAULT 0,
  reserved_quantity INT DEFAULT 0,
  total_quantity INT DEFAULT 0,
  last_updated_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (tenant_id) REFERENCES tenants(id),
  UNIQUE(tenant_id, seller_sku, marketplace_id)
);

-- Pricing Snapshots
CREATE TABLE IF NOT EXISTS pricing_snapshots (
  id VARCHAR(36) PRIMARY KEY,
  tenant_id VARCHAR(36) NOT NULL,
  asin VARCHAR(20) NOT NULL,
  seller_sku VARCHAR(100) NOT NULL,
  marketplace_id VARCHAR(50) NOT NULL,
  your_price DECIMAL(10, 2) NOT NULL,
  buy_box_price DECIMAL(10, 2),
  currency VARCHAR(3) NOT NULL,
  snapshot_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (tenant_id) REFERENCES tenants(id)
);

-- Sales Snapshots (aggregated daily)
CREATE TABLE IF NOT EXISTS sales_snapshots (
  id VARCHAR(36) PRIMARY KEY,
  tenant_id VARCHAR(36) NOT NULL,
  product_id VARCHAR(36) NOT NULL,
  snapshot_date DATE NOT NULL,
  units_sold INT DEFAULT 0,
  revenue DECIMAL(10, 2) DEFAULT 0,
  orders_count INT DEFAULT 0,
  currency VARCHAR(3) NOT NULL,
  FOREIGN KEY (tenant_id) REFERENCES tenants(id),
  FOREIGN KEY (product_id) REFERENCES products(id),
  UNIQUE(tenant_id, product_id, snapshot_date)
);

-- Indexes for performance
CREATE INDEX idx_orders_tenant ON orders(tenant_id);
CREATE INDEX idx_orders_purchase_date ON orders(purchase_date);
CREATE INDEX idx_order_items_tenant ON order_items(tenant_id);
CREATE INDEX idx_order_items_sku ON order_items(seller_sku);
CREATE INDEX idx_inventory_tenant ON inventory(tenant_id);
CREATE INDEX idx_products_tenant ON products(tenant_id);
CREATE INDEX idx_sales_snapshots_tenant_date ON sales_snapshots(tenant_id, snapshot_date);
