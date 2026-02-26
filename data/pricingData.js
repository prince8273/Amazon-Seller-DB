function generatePricing() {
  const pricing = [];
  
  for (let i = 0; i < 20; i++) {
    const asin = `B0${Math.random().toString(36).substr(2, 8).toUpperCase()}`;
    const sku = `SKU-${Math.random().toString(36).substr(2, 8).toUpperCase()}`;
    const listingPrice = (Math.random() * 100 + 20).toFixed(2);
    const buyBoxPrice = (parseFloat(listingPrice) * (0.95 + Math.random() * 0.1)).toFixed(2);
    
    const competitiveOffers = [];
    const numCompetitors = Math.floor(Math.random() * 4) + 1;
    
    for (let j = 0; j < numCompetitors; j++) {
      competitiveOffers.push({
        SellerId: `SELLER${j + 1}${Math.random().toString(36).substr(2, 6).toUpperCase()}`,
        ListingPrice: {
          CurrencyCode: 'USD',
          Amount: (parseFloat(listingPrice) * (0.9 + Math.random() * 0.2)).toFixed(2)
        },
        IsFulfilledByAmazon: Math.random() > 0.5
      });
    }
    
    pricing.push({
      ASIN: asin,
      SellerSKU: sku,
      Price: {
        ListingPrice: {
          CurrencyCode: 'USD',
          Amount: listingPrice
        }
      },
      BuyBoxPrices: [{
        ListingPrice: {
          CurrencyCode: 'USD',
          Amount: buyBoxPrice
        }
      }],
      CompetitiveOffers: competitiveOffers
    });
  }
  
  return pricing;
}

module.exports = { generatePricing };
