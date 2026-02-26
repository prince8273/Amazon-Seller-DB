const express = require('express');
const router = express.Router();
const { generateInventory } = require('../data/inventoryData');

// GET /pricing/analysis - Pricing analysis for a product
router.get('/analysis', (req, res) => {
  const { product_id } = req.query;
  
  const inventory = generateInventory('ATVPDKIKX0DER');
  const product = inventory.find(p => p.asin === product_id) || inventory[0];
  
  const currentPrice = parseFloat(product.priceAmount);
  const competitorPrices = [
    { competitor_id: 'COMP-1', name: 'Competitor A', price: (currentPrice * 0.95).toFixed(2) },
    { competitor_id: 'COMP-2', name: 'Competitor B', price: (currentPrice * 1.05).toFixed(2) },
    { competitor_id: 'COMP-3', name: 'Competitor C', price: (currentPrice * 0.92).toFixed(2) }
  ];
  
  const lowestCompetitorPrice = Math.min(...competitorPrices.map(c => parseFloat(c.price)));
  const suggestedPrice = (lowestCompetitorPrice * 0.98).toFixed(2);
  const priceGap = (currentPrice - lowestCompetitorPrice).toFixed(2);
  
  res.json({
    payload: {
      product_id: product.asin,
      product_name: product.productName,
      current_price: currentPrice,
      suggested_price: parseFloat(suggestedPrice),
      price_gap: parseFloat(priceGap),
      price_gap_percentage: ((priceGap / currentPrice) * 100).toFixed(1),
      competitor_prices: competitorPrices,
      confidence_score: 0.87,
      reasoning: 'Based on competitor analysis, reducing price by 2% below lowest competitor will maximize revenue while maintaining margin.',
      expected_impact: {
        revenue_change: 8.5,
        margin_change: -1.2,
        volume_change: 12.3
      },
      created_at: new Date().toISOString()
    }
  });
});

// GET /pricing/history/:id - Price history for a product
router.get('/history/:id', (req, res) => {
  const { id } = req.params;
  const { days = 30 } = req.query;
  
  const history = [];
  const today = new Date();
  const basePrice = 99.99;
  
  for (let i = parseInt(days) - 1; i >= 0; i--) {
    const date = new Date(today);
    date.setDate(date.getDate() - i);
    
    // Your price
    history.push({
      date: date.toISOString().split('T')[0],
      price: (basePrice + Math.random() * 10 - 5).toFixed(2),
      source: 'your_store'
    });
    
    // Competitor prices (sample every 3 days)
    if (i % 3 === 0) {
      history.push({
        date: date.toISOString().split('T')[0],
        price: (basePrice * 0.95 + Math.random() * 8 - 4).toFixed(2),
        competitor_id: 'COMP-1',
        source: 'competitor'
      });
    }
  }
  
  res.json({
    payload: {
      product_id: id,
      history: history,
      period: `${days} days`
    }
  });
});

// GET /pricing/matrix - Competitor price matrix
router.get('/matrix', (req, res) => {
  const { category } = req.query;
  
  const inventory = generateInventory('ATVPDKIKX0DER');
  const products = category 
    ? inventory.filter(p => p.category === category).slice(0, 10)
    : inventory.slice(0, 10);
  
  const matrix = products.map(product => {
    const yourPrice = parseFloat(product.priceAmount);
    const comp1Price = (yourPrice * (0.9 + Math.random() * 0.2)).toFixed(2);
    const comp2Price = (yourPrice * (0.9 + Math.random() * 0.2)).toFixed(2);
    const comp3Price = (yourPrice * (0.9 + Math.random() * 0.2)).toFixed(2);
    
    return {
      product_id: product.asin,
      product_name: product.productName,
      sku: product.sellerSku,
      category: product.category,
      your_price: yourPrice,
      competitor_prices: {
        'COMP-1': parseFloat(comp1Price),
        'COMP-2': parseFloat(comp2Price),
        'COMP-3': parseFloat(comp3Price)
      },
      lowest_competitor: Math.min(parseFloat(comp1Price), parseFloat(comp2Price), parseFloat(comp3Price)),
      price_gap: (yourPrice - Math.min(parseFloat(comp1Price), parseFloat(comp2Price), parseFloat(comp3Price))).toFixed(2),
      position: yourPrice < Math.min(parseFloat(comp1Price), parseFloat(comp2Price), parseFloat(comp3Price)) ? 'leading' : 'trailing'
    };
  });
  
  res.json({
    payload: {
      matrix: matrix,
      competitors: [
        { id: 'COMP-1', name: 'Competitor A' },
        { id: 'COMP-2', name: 'Competitor B' },
        { id: 'COMP-3', name: 'Competitor C' }
      ],
      summary: {
        total_products: matrix.length,
        leading_count: matrix.filter(m => m.position === 'leading').length,
        trailing_count: matrix.filter(m => m.position === 'trailing').length,
        average_gap: (matrix.reduce((sum, m) => sum + parseFloat(m.price_gap), 0) / matrix.length).toFixed(2)
      }
    }
  });
});

module.exports = router;
