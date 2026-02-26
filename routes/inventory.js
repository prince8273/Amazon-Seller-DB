const express = require('express');
const router = express.Router();
const db = require('../database/db');

// GET /fba/inventory/v1/summaries
router.get('/summaries', async (req, res) => {
  try {
    const { tenantId, marketplaceIds, granularityType = 'Marketplace' } = req.query;

    if (!tenantId) {
      return res.status(400).json({
        errors: [{ code: 'InvalidInput', message: 'tenantId is required' }]
      });
    }

    let sql = 'SELECT * FROM inventory WHERE tenant_id = ?';
    const params = [tenantId];

    if (marketplaceIds) {
      const marketplaces = marketplaceIds.split(',');
      sql += ` AND marketplace_id IN (${marketplaces.map(() => '?').join(',')})`;
      params.push(...marketplaces);
    }

    const inventory = await db.all(sql, params);

    const formattedInventory = inventory.map(item => ({
      asin: item.asin,
      fnSku: item.fn_sku,
      sellerSku: item.seller_sku,
      condition: item.condition,
      inventoryDetails: {
        fulfillableQuantity: item.fulfillable_quantity,
        inboundWorkingQuantity: item.inbound_working_quantity,
        inboundShippedQuantity: item.inbound_shipped_quantity,
        inboundReceivingQuantity: item.inbound_receiving_quantity,
        reservedQuantity: item.reserved_quantity
      },
      lastUpdatedTime: item.last_updated_time,
      totalQuantity: item.total_quantity
    }));

    res.json({
      payload: {
        granularity: {
          granularityType: granularityType,
          granularityId: marketplaceIds || 'ATVPDKIKX0DER'
        },
        inventorySummaries: formattedInventory
      }
    });
  } catch (error) {
    console.error('Error fetching inventory:', error);
    res.status(500).json({
      errors: [{ code: 'InternalError', message: error.message }]
    });
  }
});

module.exports = router;
