# Query Intelligence Feature - Setup Complete ✅

## Overview
The Query Intelligence feature allows sellers to ask natural language questions about their business data and get AI-powered insights.

## Database Status
✅ Database: `seller_database.db`
- 15 Tenants (sellers)
- 15 Users
- 150 Products
- 3,588 Sales Records
- 966 Reviews
- All required tables present and populated

## API Endpoint
**Endpoint**: `POST /api/v1/query/execute`
**Port**: 8000 (Python FastAPI Backend)

### Request Format
```json
{
  "query": "most selling product"
}
```

### Response Format
```json
{
  "query": "most selling product",
  "intent": "PRODUCT_PERFORMANCE",
  "agents_used": ["sales_analysis", "sentiment_analysis"],
  "results": {
    "sales_analysis": {
      "top_products": [...]
    },
    "sentiment_analysis": {
      "sentiment_by_product": {...}
    }
  },
  "natural_language_response": "Your best-selling product is...",
  "execution_time_ms": 45,
  "timestamp": "2026-02-26T10:30:00"
}
```

## Supported Query Types

### 1. Product Performance
**Examples**:
- "most selling product"
- "top selling products"
- "best performing items"

**Agents Used**: sales_analysis, sentiment_analysis

### 2. Revenue Analysis
**Examples**:
- "what is my total revenue"
- "show me sales earnings"
- "revenue by product"

**Agents Used**: sales_analysis, pricing_analysis

### 3. Inventory Status
**Examples**:
- "show me products with low inventory"
- "which items are out of stock"
- "inventory levels"

**Agents Used**: inventory_analysis

### 4. Sentiment Analysis
**Examples**:
- "which products have negative reviews"
- "show me customer feedback"
- "products with low ratings"

**Agents Used**: sentiment_analysis

### 5. Pricing Optimization
**Examples**:
- "pricing recommendations"
- "which products should I reprice"
- "expensive products"

**Agents Used**: pricing_analysis, competitor_analysis

### 6. Demand Forecast
**Examples**:
- "forecast future sales"
- "predict demand"
- "sales trends"

**Agents Used**: forecast_analysis, sales_analysis

## How to Start

### 1. Start Python Backend (Port 8000)
```bash
# Install dependencies (if not already installed)
pip install fastapi uvicorn sqlalchemy pydantic python-jose passlib

# Start the backend
uvicorn src.main:app --reload --port 8000
```

### 2. Start Mock API (Port 3001) - Optional
```bash
$env:PORT=3001
node server.js
```

### 3. Test the Query API
```bash
python test_query_api.py
```

## Test Credentials
Use any of these accounts to test:

1. **princesingh29757@gmail.com** / password123 (Pro Plan)
2. john.smith.seller@gmail.com / password123 (Basic Plan)
3. mary.johnson.store@gmail.com / password123 (Pro Plan)
4. demo@example.com / demo123 (Basic Plan)

## Architecture

```
User Query → FastAPI Backend (Port 8000)
              ↓
         Query Analysis (Intent Detection)
              ↓
         Agent Execution (Sales, Sentiment, Pricing, etc.)
              ↓
         Database Queries (seller_database.db)
              ↓
         Natural Language Response Generation
              ↓
         Return Results to User
```

## Agents Available

1. **sales_analysis**: Analyzes sales data, top products, revenue
2. **sentiment_analysis**: Analyzes customer reviews and ratings
3. **pricing_analysis**: Provides pricing recommendations
4. **inventory_analysis**: Checks inventory levels and alerts
5. **forecast_analysis**: Predicts future demand
6. **competitor_analysis**: Analyzes competitor pricing (uses competitor_prices table)

## Multi-Tenant Isolation
Every query is automatically filtered by `tenant_id` from the authenticated user's JWT token. This ensures:
- Seller A can NEVER see Seller B's data
- Each tenant has isolated data
- Security enforced at database level

## Query History
All queries are saved to the `query_history` table for:
- Analytics
- Performance monitoring
- User behavior tracking

Access history via: `GET /api/v1/query/history?limit=10`

## Future Enhancements
- [ ] Integrate OpenAI GPT-4 for better intent detection
- [ ] Add more complex multi-agent workflows
- [ ] Support follow-up questions with context
- [ ] Add voice query support
- [ ] Export query results to PDF/Excel
- [ ] Real-time query suggestions

## Files Modified
1. `src/api/query.py` - New query API endpoint
2. `src/main.py` - Registered query router
3. `test_query_api.py` - Test script

## Testing
Run the test script to verify everything works:
```bash
python test_query_api.py
```

Expected output:
- ✅ Login successful
- ✅ Query executed for "most selling product"
- ✅ Query executed for "show me products with low inventory"
- ✅ Query executed for "what is my total revenue"
- ✅ Query executed for "which products have negative reviews"
- ✅ Query history retrieved

## Troubleshooting

### Backend not starting?
```bash
# Check if port 8000 is in use
netstat -ano | findstr :8000

# Install missing dependencies
pip install -r requirements.txt
```

### Database not found?
Make sure `seller_database.db` exists in the project root:
```bash
python scripts/create_database.py --reset -y
```

### Authentication errors?
Check that JWT token is valid and user exists in database:
```bash
python scripts/show_users.py
```

## Success! 🎉
The Query Intelligence feature is now fully implemented and ready to use!
