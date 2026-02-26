const express = require('express');
const router = express.Router();
const db = require('../database/db');
const { MARKETPLACE_CONFIG } = require('../database/seedData');

// GET /orders/v0/orders - Amazon SP-API compatible
router.get('/orders', async (req, res) => {
  try {
    const { 
      tenantId, 
      CreatedAfter, 
      CreatedBefore, 
      LastUpdatedAfter, 
      MarketplaceIds, 
      OrderStatuses, 
      MaxResultsPerPage = 100 
    } = req.query;

    if (!tenantId) {
      return res.status(400).json({
        errors: [{ code: 'InvalidInput', message: 'tenantId is required' }]
      });
    }

    let sql = `
      SELECT * FROM orders 
      WHERE tenant_id = ?
    `;
    const params = [tenantId];

    if (CreatedAfter) {
      sql += ` AND purchase_date >= ?`;
      params.push(CreatedAfter);
    }

    if (CreatedBefore) {
      sql += ` AND purchase_date <= ?`;
      params.push(CreatedBefore);
    }

    if (LastUpdatedAfter) {
      sql += ` AND last_update_date >= ?`;
      params.push(LastUpdatedAfter);
    }

    if (OrderStatuses) {
      const statuses = OrderStatuses.split(',');
      sql += ` AND order_status IN (${statuses.map(() => '?').join(',')})`;
      params.push(...statuses);
    }

    sql += ` ORDER BY purchase_date DESC LIMIT ?`;
    params.push(parseInt(MaxResultsPerPage));

    const orders = await db.all(sql, params);

    // Transform to Amazon SP-API format
    const formattedOrders = orders.map(order => {
      const marketplace = MARKETPLACE_CONFIG[order.marketplace_id];
      return {
        AmazonOrderId: order.amazon_order_id,
        OrderStatus: order.order_status,
        PurchaseDate: order.purchase_date,
        MarketplaceId: order.marketplace_id,
        LastUpdateDate: order.last_update_date,
        OrderTotal: {
          CurrencyCode: order.order_total_currency,
          Amount: order.order_total_amount
        },
        NumberOfItemsShipped: order.number_items_shipped,
        NumberOfItemsUnshipped: order.number_items_unshipped,
        PaymentMethod: order.payment_method,
        ShipmentServiceLevelCategory: order.shipment_service_level,
        OrderType: order.order_type,
        EarliestShipDate: order.earliest_ship_date,
        LatestShipDate: order.latest_ship_date,
        EarliestDeliveryDate: order.earliest_delivery_date,
        LatestDeliveryDate: order.latest_delivery_date,
        FulfillmentChannel: order.fulfillment_channel,
        ShipServiceLevel: order.ship_service_level,
        // Additional fields
        MarketplaceName: marketplace?.name,
        MarketplaceCountry: marketplace?.country
      };
    });

    res.json({
      payload: {
        Orders: formattedOrders,
        NextToken: formattedOrders.length >= MaxResultsPerPage ? 'mock-next-token' : null,
        CreatedBefore: CreatedBefore || new Date().toISOString()
      }
    });
  } catch (error) {
    console.error('Error fetching orders:', error);
    res.status(500).json({
      errors: [{ code: 'InternalError', message: error.message }]
    });
  }
});

// GET /orders/v0/orders/:orderId - Get specific order
router.get('/orders/:orderId', async (req, res) => {
  try {
    const { tenantId } = req.query;
    
    if (!tenantId) {
      return res.status(400).json({
        errors: [{ code: 'InvalidInput', message: 'tenantId is required' }]
      });
    }

    const order = await db.get(
      'SELECT * FROM orders WHERE amazon_order_id = ? AND tenant_id = ?',
      [req.params.orderId, tenantId]
    );

    if (!order) {
      return res.status(404).json({
        errors: [{ code: 'NotFound', message: 'Order not found' }]
      });
    }

    const marketplace = MARKETPLACE_CONFIG[order.marketplace_id];

    res.json({
      payload: {
        Order: {
          AmazonOrderId: order.amazon_order_id,
          OrderStatus: order.order_status,
          PurchaseDate: order.purchase_date,
          MarketplaceId: order.marketplace_id,
          LastUpdateDate: order.last_update_date,
          OrderTotal: {
            CurrencyCode: order.order_total_currency,
            Amount: order.order_total_amount
          },
          NumberOfItemsShipped: order.number_items_shipped,
          NumberOfItemsUnshipped: order.number_items_unshipped,
          PaymentMethod: order.payment_method,
          ShipmentServiceLevelCategory: order.shipment_service_level,
          OrderType: order.order_type,
          EarliestShipDate: order.earliest_ship_date,
          LatestShipDate: order.latest_ship_date,
          EarliestDeliveryDate: order.earliest_delivery_date,
          LatestDeliveryDate: order.latest_delivery_date,
          FulfillmentChannel: order.fulfillment_channel,
          ShipServiceLevel: order.ship_service_level,
          MarketplaceName: marketplace?.name,
          MarketplaceCountry: marketplace?.country
        }
      }
    });
  } catch (error) {
    console.error('Error fetching order:', error);
    res.status(500).json({
      errors: [{ code: 'InternalError', message: error.message }]
    });
  }
});

// GET /orders/v0/orders/:orderId/orderItems
router.get('/orders/:orderId/orderItems', async (req, res) => {
  try {
    const { tenantId } = req.query;
    
    if (!tenantId) {
      return res.status(400).json({
        errors: [{ code: 'InvalidInput', message: 'tenantId is required' }]
      });
    }

    const items = await db.all(
      'SELECT * FROM order_items WHERE amazon_order_id = ? AND tenant_id = ?',
      [req.params.orderId, tenantId]
    );

    const formattedItems = items.map(item => ({
      OrderItemId: item.order_item_id,
      ASIN: item.asin,
      SellerSKU: item.seller_sku,
      Title: item.title,
      QuantityOrdered: item.quantity_ordered,
      QuantityShipped: item.quantity_shipped,
      ItemPrice: {
        CurrencyCode: item.item_price_currency,
        Amount: item.item_price_amount
      },
      ItemTax: {
        CurrencyCode: item.item_price_currency,
        Amount: item.item_tax_amount
      },
      ShippingPrice: {
        CurrencyCode: item.item_price_currency,
        Amount: item.shipping_price_amount
      },
      ShippingTax: {
        CurrencyCode: item.item_price_currency,
        Amount: item.shipping_tax_amount
      },
      PromotionDiscount: {
        CurrencyCode: item.item_price_currency,
        Amount: item.promotion_discount_amount
      },
      PromotionDiscountTax: {
        CurrencyCode: item.item_price_currency,
        Amount: item.promotion_discount_tax_amount
      },
      IsGift: item.is_gift,
      IsTransparency: item.is_transparency,
      ProductInfo: {
        NumberOfItems: 1
      },
      TaxCollection: {
        Model: 'MarketplaceFacilitator',
        ResponsibleParty: 'Amazon Services, Inc.'
      }
    }));

    res.json({
      payload: {
        AmazonOrderId: req.params.orderId,
        OrderItems: formattedItems,
        NextToken: null
      }
    });
  } catch (error) {
    console.error('Error fetching order items:', error);
    res.status(500).json({
      errors: [{ code: 'InternalError', message: error.message }]
    });
  }
});

module.exports = router;
