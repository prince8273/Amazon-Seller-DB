# Quick Start Guide - Amazon Seller Intelligence Platform

## ✅ What You Have

- ✅ Python/FastAPI backend running on http://127.0.0.1:8001
- ✅ SQLite database with 10 sellers and complete data
- ✅ React frontend files ready for deployment
- ✅ Login and Dashboard working locally

## 🚀 Deploy in 3 Steps

### Option 1: Automated Deployment (Recommended)

**Windows (PowerShell):**
```powershell
.\deploy.ps1
```

**Mac/Linux (Bash):**
```bash
chmod +x deploy.sh
./deploy.sh
```

### Option 2: Manual Deployment

#### Step 1: Deploy Backend
```bash
vercel --prod
```
Copy the backend URL (e.g., https://your-backend.vercel.app)

#### Step 2: Configure Frontend
Edit `frontend/.env.production`:
```
VITE_API_URL=https://your-backend.vercel.app
```

#### Step 3: Deploy Frontend
```bash
cd frontend
vercel --prod
```

## 🔧 Post-Deployment Setup

### 1. Add Database (Vercel Postgres)
```bash
vercel storage add
# Select: Postgres
```

### 2. Set Environment Variables

Go to Vercel Dashboard → Backend Project → Settings → Environment Variables

Add:
```
SECRET_KEY=your-secret-key-minimum-32-characters-long
```

### 3. Migrate Database

```bash
# Pull environment variables
vercel env pull .env.local

# Run migration
python scripts/create_database.py
```

## 🧪 Test Your Deployment

### Test Backend
```bash
curl https://your-backend.vercel.app/health
```

### Test Login
```bash
curl -X POST https://your-backend.vercel.app/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"prince@gmail.com","password":"password123"}'
```

### Test Frontend
Open browser: `https://your-frontend.vercel.app`

Login with:
- Email: prince@gmail.com
- Password: password123

## 📊 What Happens When You Login

1. **Frontend** sends email/password to backend
2. **Backend** checks database for user
3. **Backend** returns JWT token + seller data
4. **Frontend** stores token in localStorage
5. **Frontend** requests dashboard data with token
6. **Backend** queries database filtered by tenant_id
7. **Frontend** displays seller's metrics:
   - Revenue, orders, products, reviews
   - Product list with inventory
   - All data from YOUR database

## 🔐 Test Accounts

All passwords: `password123`

| Email | Store | Sales | Products |
|-------|-------|-------|----------|
| prince@gmail.com | Prince Electronics | $125K | 45 |
| john@gmail.com | John Fashion Hub | $89K | 30 |
| mary@gmail.com | Mary Home Decor | $210K | 60 |
| alex@gmail.com | Alex Sports World | $67K | 25 |
| sara@gmail.com | Sara Beauty Shop | $175K | 80 |

## 🎯 Data Flow Diagram

```
┌─────────────────────────────────────────────────┐
│  User enters: prince@gmail.com / password123    │
└────────────────────┬────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────┐
│  Frontend: POST /api/auth/login                 │
└────────────────────┬────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────┐
│  Backend: Query database                        │
│  SELECT * FROM users WHERE email = 'prince...'  │
│  SELECT * FROM sellers WHERE tenant_id = '...'  │
└────────────────────┬────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────┐
│  Backend: Return JWT + Seller Data              │
│  {                                               │
│    token: "eyJ...",                              │
│    seller: {                                     │
│      store_name: "Prince Electronics Store",    │
│      rating: 4.7,                                │
│      total_sales: 125000                         │
│    }                                             │
│  }                                               │
└────────────────────┬────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────┐
│  Frontend: Store token, redirect to dashboard   │
└────────────────────┬────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────┐
│  Frontend: GET /api/seller/dashboard            │
│  Headers: Authorization: Bearer {token}         │
└────────────────────┬────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────┐
│  Backend: Extract tenant_id from token          │
│  Query database filtered by tenant_id:          │
│  - Products WHERE tenant_id = 'tenant-001'      │
│  - Sales WHERE tenant_id = 'tenant-001'         │
│  - Reviews WHERE tenant_id = 'tenant-001'       │
└────────────────────┬────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────┐
│  Backend: Return Dashboard Data                 │
│  {                                               │
│    seller: {...},                                │
│    metrics: {revenue, orders, products},         │
│    products: [10 products from database]         │
│  }                                               │
└────────────────────┬────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────┐
│  Frontend: Display Dashboard                    │
│  - Show Prince's store name                     │
│  - Show Prince's metrics                        │
│  - Show Prince's 10 products                    │
│  - All data from database!                      │
└─────────────────────────────────────────────────┘
```

## ✅ Success Checklist

- [ ] Backend deployed to Vercel
- [ ] Frontend deployed to Vercel
- [ ] Vercel Postgres added
- [ ] SECRET_KEY environment variable set
- [ ] Database migrated to Postgres
- [ ] Can login with prince@gmail.com
- [ ] Dashboard shows Prince's data
- [ ] Can login with john@gmail.com
- [ ] Dashboard shows John's different data
- [ ] Multi-tenant isolation confirmed

## 🐛 Common Issues

### "API calls failing"
- Check `frontend/.env.production` has correct backend URL
- Verify CORS is configured in `src/main.py`

### "Database connection failed"
- Verify Vercel Postgres is added
- Check DATABASE_URL environment variable is set
- Run database migration script

### "Token expired"
- Login again to get new token
- Tokens expire after 7 days

## 📚 Documentation

- **DEPLOY_TO_VERCEL.md** - Detailed deployment guide
- **FRONTEND_INTEGRATION_COMPLETE.md** - Frontend integration details
- **SUCCESS_SUMMARY.md** - System overview and test results
- **SETUP_GUIDE.md** - Local development setup

## 🎉 You're Done!

Your Amazon Seller Intelligence Platform is now:
- ✅ Deployed to production
- ✅ Connected to database
- ✅ Serving real data
- ✅ Multi-tenant secure
- ✅ Ready for users

Login and see your data come alive! 🚀
