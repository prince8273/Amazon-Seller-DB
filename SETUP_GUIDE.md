# Complete Setup Guide - Amazon Seller Intelligence Platform

## 📋 Overview

This guide walks you through setting up the complete system:
- Python/FastAPI backend
- SQLite database (local) → Vercel Postgres (production)
- Multi-tenant architecture with 10 mock sellers
- Deployment to Vercel

## 🚀 Quick Start (Local Development)

### Step 1: Create Database

```bash
# Create the database with 10 sellers
python scripts/create_database.py
```

This creates `seller_database.db` with:
- 18 tables (tenants, users, sellers, products, sales, reviews, etc.)
- 10 mock sellers with complete data
- Products, sales history, reviews, alerts, insights

### Step 2: Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Run Backend

```bash
python -m uvicorn src.main:app --reload
```

Backend runs on `http://localhost:8000`

### Step 4: Test Login

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"prince@gmail.com","password":"password123"}'
```

Expected response:
```json
{
  "token": "eyJ...",
  "user_id": "user-001",
  "tenant_id": "tenant-001",
  "seller": {
    "store_name": "Prince Electronics Store",
    "email": "prince@gmail.com",
    "rating": 4.7,
    "total_sales": 125000.0,
    "total_products": 45,
    "total_orders": 890
  }
}
```

### Step 5: Test Dashboard

```bash
# Use the token from login response
curl http://localhost:8000/api/seller/dashboard \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

## 🔐 Test Credentials

| Email | Password | Store Name | Category |
|-------|----------|------------|----------|
| prince@gmail.com | password123 | Prince Electronics Store | Electronics |
| john@gmail.com | password123 | John Fashion Hub | Fashion |
| mary@gmail.com | password123 | Mary Home Decor | Home |
| alex@gmail.com | password123 | Alex Sports World | Sports |
| sara@gmail.com | password123 | Sara Beauty Shop | Beauty |
| rahul@gmail.com | password123 | Rahul Tech Gadgets | Electronics |
| priya@gmail.com | password123 | Priya Clothing Co | Fashion |
| david@gmail.com | password123 | David Books Store | Books |
| lisa@gmail.com | password123 | Lisa Kitchen World | Kitchen |
| demo@example.com | demo123 | Demo Test Store | General |

## 🌐 Deploy to Vercel

### Step 1: Install Vercel CLI

```bash
npm install -g vercel
```

### Step 2: Login to Vercel

```bash
vercel login
```

### Step 3: Add Vercel Postgres

```bash
vercel storage add
# Select "Postgres"
```

This automatically adds `DATABASE_URL` environment variable.

### Step 4: Set Environment Variables

Go to Vercel Dashboard → Your Project → Settings → Environment Variables

Add:
```
SECRET_KEY=your-jwt-secret-key-minimum-32-characters-long
ENVIRONMENT=production
```

### Step 5: Deploy

```bash
vercel --prod
```

### Step 6: Migrate Database to Postgres

After deployment, run the database script against Vercel Postgres:

```bash
# Pull environment variables
vercel env pull .env.local

# Run migration (update script to use DATABASE_URL from .env.local)
python scripts/create_database.py
```

## 📁 Project Structure

```
├── scripts/
│   └── create_database.py          # Database creation script
├── src/
│   ├── api/
│   │   ├── auth.py                 # Login endpoint
│   │   └── seller.py               # Dashboard endpoint
│   ├── models/
│   │   ├── user.py                 # User model
│   │   ├── seller.py               # Seller model
│   │   ├── product.py              # Product model
│   │   ├── sales_record.py         # Sales model
│   │   └── review.py               # Review model
│   ├── services/
│   │   └── auth_service.py         # JWT authentication
│   ├── database.py                 # Database connection
│   └── main.py                     # FastAPI app
├── requirements.txt                # Python dependencies
├── vercel.json                     # Vercel configuration
└── .vercelignore                   # Files to ignore in deployment
```

## 🔑 Key Features

### Multi-Tenant Data Isolation

Every query MUST filter by `tenant_id`:

```python
# ✅ CORRECT - Filters by tenant_id
products = db.query(Product).filter(
    Product.tenant_id == tenant_id
).all()

# ❌ WRONG - Returns ALL sellers' data (security risk!)
products = db.query(Product).all()
```

### JWT Authentication

Token contains:
- `user_id` - User identifier
- `email` - User email
- `tenant_id` - Tenant identifier (for data isolation)

### Database Schema

18 tables with complete seller intelligence:
- Foundation: tenants, users, sellers, products, sales_records
- Intelligence: alerts, insights, competitor_prices, pricing_recommendations
- Forecasting: forecast_data, inventory_alerts
- Analytics: reviews, sentiment_themes, complaints

## 🧪 Testing

### Test Login (Different Sellers)

```bash
# Prince's data
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"prince@gmail.com","password":"password123"}'

# John's data (different!)
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"john@gmail.com","password":"password123"}'
```

### Test Tenant Isolation

Login as Prince → Get dashboard → Should only see Prince's products
Login as John → Get dashboard → Should only see John's products

## 📊 API Endpoints

### Authentication
- `POST /api/auth/login` - Login and get JWT token

### Seller Dashboard
- `GET /api/seller/dashboard` - Get dashboard data (requires auth)

### Health Check
- `GET /health` - Check API status

## 🔧 Troubleshooting

### Database not found
```bash
# Make sure you ran the database creation script
python scripts/create_database.py
```

### Import errors
```bash
# Install dependencies
pip install -r requirements.txt
```

### Vercel deployment fails
```bash
# Check vercel.json is in root directory
# Check requirements.txt has all dependencies
# Check src/main.py exists
```

### Token expired
```bash
# Login again to get a new token
# Tokens expire after 7 days
```

## 🎯 Next Steps

1. ✅ Create database locally
2. ✅ Test login with all 10 sellers
3. ✅ Test dashboard endpoint
4. ✅ Deploy to Vercel
5. ✅ Add Vercel Postgres
6. ✅ Migrate database to Postgres
7. ✅ Test production deployment

## 📝 Notes

- SQLite for local development
- Vercel Postgres for production
- All passwords are hashed with SHA256
- JWT tokens expire after 7 days
- Multi-tenant isolation via tenant_id
- All queries filtered by tenant_id

## 🤝 Support

If you encounter issues:
1. Check database exists: `ls seller_database.db`
2. Check Python version: `python --version` (3.8+)
3. Check dependencies: `pip list`
4. Check logs: `uvicorn src.main:app --reload --log-level debug`
