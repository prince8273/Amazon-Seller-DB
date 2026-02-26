# Complete Deployment Guide - Backend + Frontend to Vercel

## 🎯 Overview

Deploy both Python backend and React frontend to Vercel with database integration.

## 📋 Prerequisites

- Vercel account (sign up at vercel.com)
- Vercel CLI installed: `npm install -g vercel`
- Git repository (optional but recommended)

## 🚀 Step 1: Deploy Backend (Python/FastAPI)

### 1.1 Login to Vercel

```bash
vercel login
```

### 1.2 Deploy Backend

```bash
# From project root directory
vercel --prod
```

When prompted:
- Set up and deploy? **Yes**
- Which scope? Select your account
- Link to existing project? **No**
- Project name? **amazon-seller-backend** (or your choice)
- Directory? **./** (current directory)
- Override settings? **No**

### 1.3 Add Vercel Postgres

```bash
vercel storage add
```

Select **Postgres** when prompted.

This automatically adds `DATABASE_URL` environment variable.

### 1.4 Set Additional Environment Variables

Go to Vercel Dashboard → Your Backend Project → Settings → Environment Variables

Add:
```
SECRET_KEY=your-jwt-secret-key-minimum-32-characters-long-change-this
ENVIRONMENT=production
```

### 1.5 Migrate Database to Vercel Postgres

```bash
# Pull environment variables locally
vercel env pull .env.local

# Update the database script to use Vercel Postgres
# Edit scripts/create_database.py to read DATABASE_URL from .env.local

# Run migration
python scripts/create_database.py
```

### 1.6 Get Your Backend URL

After deployment, Vercel will show:
```
✅ Production: https://amazon-seller-backend.vercel.app
```

**Save this URL** - you'll need it for frontend configuration.

## 🎨 Step 2: Deploy Frontend (React/Vite)

### 2.1 Update Frontend Environment

Edit `frontend/.env.production`:
```
VITE_API_URL=https://amazon-seller-backend.vercel.app
```

Replace with your actual backend URL from Step 1.6.

### 2.2 Create Frontend Vercel Configuration

Create `frontend/vercel.json`:
```json
{
  "buildCommand": "npm run build",
  "outputDirectory": "dist",
  "framework": "vite",
  "rewrites": [
    {
      "source": "/(.*)",
      "destination": "/index.html"
    }
  ]
}
```

### 2.3 Deploy Frontend

```bash
# Navigate to frontend directory
cd frontend

# Deploy to Vercel
vercel --prod
```

When prompted:
- Set up and deploy? **Yes**
- Which scope? Select your account
- Link to existing project? **No**
- Project name? **amazon-seller-frontend** (or your choice)
- Directory? **./** (current directory)
- Override settings? **No**

### 2.4 Get Your Frontend URL

After deployment:
```
✅ Production: https://amazon-seller-frontend.vercel.app
```

## 🔧 Step 3: Update CORS Settings

### 3.1 Update Backend CORS

Edit `src/main.py`:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://amazon-seller-frontend.vercel.app",  # Your frontend URL
        "http://localhost:5173",  # Local development
        "http://localhost:3000"   # Alternative local port
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

Redeploy backend:
```bash
cd ..  # Back to root
vercel --prod
```

## ✅ Step 4: Test Production Deployment

### 4.1 Test Backend

```bash
curl https://amazon-seller-backend.vercel.app/health
```

Expected response:
```json
{"status": "healthy"}
```

### 4.2 Test Login

```bash
curl -X POST https://amazon-seller-backend.vercel.app/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"prince@gmail.com","password":"password123"}'
```

### 4.3 Test Frontend

Open browser:
```
https://amazon-seller-frontend.vercel.app
```

Login with:
- Email: prince@gmail.com
- Password: password123

## 🔐 Step 5: Verify Data Flow

1. **Login** → Should get JWT token
2. **Dashboard** → Should load Prince's data:
   - Store name: Prince Electronics Store
   - Rating: 4.7
   - Products: 10 items
   - Sales metrics
   - Revenue data

3. **Test Different Seller** → Login as john@gmail.com
   - Should see John's different data
   - Confirms multi-tenant isolation works

## 📊 Database Migration Script for Vercel Postgres

Update `scripts/create_database.py` for Postgres:

```python
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv('.env.local')

# Get DATABASE_URL from environment
DATABASE_URL = os.getenv('DATABASE_URL')

if DATABASE_URL and DATABASE_URL.startswith('postgres://'):
    DATABASE_URL = DATABASE_URL.replace('postgres://', 'postgresql://', 1)

# Use psycopg2 for Postgres instead of sqlite3
import psycopg2
from psycopg2.extras import execute_values

conn = psycopg2.connect(DATABASE_URL)
# ... rest of your database creation code
```

## 🎯 Quick Deployment Checklist

### Backend
- [ ] `vercel login`
- [ ] `vercel --prod` (deploy backend)
- [ ] Add Vercel Postgres storage
- [ ] Set `SECRET_KEY` environment variable
- [ ] Migrate database to Postgres
- [ ] Test `/health` endpoint
- [ ] Test `/api/auth/login` endpoint

### Frontend
- [ ] Update `frontend/.env.production` with backend URL
- [ ] Create `frontend/vercel.json`
- [ ] `cd frontend && vercel --prod`
- [ ] Update backend CORS with frontend URL
- [ ] Redeploy backend with new CORS
- [ ] Test login in browser
- [ ] Test dashboard loads data

## 🔄 Continuous Deployment (Optional)

### Connect to GitHub

1. Push code to GitHub repository
2. Go to Vercel Dashboard
3. Import Git Repository
4. Vercel will auto-deploy on every push

### Separate Repositories

**Backend:**
```bash
git init
git add .
git commit -m "Initial backend"
git remote add origin https://github.com/yourusername/amazon-backend.git
git push -u origin main
```

**Frontend:**
```bash
cd frontend
git init
git add .
git commit -m "Initial frontend"
git remote add origin https://github.com/yourusername/amazon-frontend.git
git push -u origin main
```

## 🐛 Troubleshooting

### Backend Issues

**Error: Module not found**
```bash
# Check requirements.txt includes all dependencies
pip freeze > requirements.txt
vercel --prod
```

**Error: Database connection failed**
```bash
# Verify DATABASE_URL is set
vercel env ls

# Check Postgres is added
vercel storage ls
```

### Frontend Issues

**Error: API calls failing**
```bash
# Check VITE_API_URL is correct
cat frontend/.env.production

# Verify CORS is configured
curl -I https://your-backend.vercel.app/api/auth/login
```

**Error: 404 on refresh**
```bash
# Ensure vercel.json has rewrites
cat frontend/vercel.json
```

## 📝 Environment Variables Summary

### Backend (.env or Vercel Dashboard)
```
DATABASE_URL=postgresql://...  (auto-added by Vercel Postgres)
SECRET_KEY=your-secret-key-here
ENVIRONMENT=production
```

### Frontend (.env.production)
```
VITE_API_URL=https://your-backend.vercel.app
```

## 🎉 Success Indicators

✅ Backend health check returns `{"status": "healthy"}`
✅ Login returns JWT token and seller data
✅ Dashboard loads metrics from database
✅ Different sellers see different data
✅ Frontend connects to backend successfully
✅ No CORS errors in browser console

## 🔗 Useful Links

- Vercel Dashboard: https://vercel.com/dashboard
- Vercel Docs: https://vercel.com/docs
- Vercel Postgres: https://vercel.com/docs/storage/vercel-postgres
- FastAPI on Vercel: https://vercel.com/docs/frameworks/fastapi

## 📞 Support

If deployment fails:
1. Check Vercel deployment logs
2. Verify all environment variables are set
3. Test backend endpoints with curl
4. Check browser console for errors
5. Verify database migration completed

---

**Ready to deploy!** Follow the steps above and your Amazon Seller Intelligence Platform will be live on Vercel.
