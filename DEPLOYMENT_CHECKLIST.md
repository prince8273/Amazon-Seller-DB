# 🚀 Deployment Checklist

Use this checklist to deploy your Amazon Seller Intelligence Platform to Vercel.

## ✅ Pre-Deployment (Already Done)

- [x] Database created with 10 sellers
- [x] Backend running locally (http://127.0.0.1:8001)
- [x] Login endpoint tested
- [x] Dashboard endpoint tested
- [x] Frontend files created
- [x] API configuration ready
- [x] Multi-tenant isolation verified

## 📦 Step 1: Deploy Backend

### 1.1 Install Vercel CLI
```bash
npm install -g vercel
```
- [ ] Vercel CLI installed

### 1.2 Login to Vercel
```bash
vercel login
```
- [ ] Logged in to Vercel

### 1.3 Deploy Backend
```bash
vercel --prod
```
- [ ] Backend deployed
- [ ] Backend URL copied: ___________________________

### 1.4 Add Vercel Postgres
```bash
vercel storage add
# Select: Postgres
```
- [ ] Vercel Postgres added
- [ ] DATABASE_URL automatically set

### 1.5 Set Environment Variables

Go to: Vercel Dashboard → Backend Project → Settings → Environment Variables

Add:
```
SECRET_KEY=your-secret-key-minimum-32-characters-long
```
- [ ] SECRET_KEY added

### 1.6 Test Backend
```bash
curl https://YOUR-BACKEND-URL.vercel.app/health
```
Expected: `{"status": "healthy"}`
- [ ] Backend health check passed

## 🎨 Step 2: Deploy Frontend

### 2.1 Update Frontend Configuration

Edit `frontend/.env.production`:
```
VITE_API_URL=https://YOUR-BACKEND-URL.vercel.app
```
- [ ] Frontend .env.production updated with backend URL

### 2.2 Create Vercel Config (if not exists)

Create `frontend/vercel.json`:
```json
{
  "buildCommand": "npm run build",
  "outputDirectory": "dist",
  "framework": "vite"
}
```
- [ ] frontend/vercel.json created

### 2.3 Deploy Frontend
```bash
cd frontend
vercel --prod
```
- [ ] Frontend deployed
- [ ] Frontend URL copied: ___________________________

## 🔧 Step 3: Update CORS

### 3.1 Update Backend CORS

Edit `src/main.py`:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://YOUR-FRONTEND-URL.vercel.app",
        "http://localhost:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```
- [ ] CORS updated with frontend URL

### 3.2 Redeploy Backend
```bash
cd ..  # Back to root
vercel --prod
```
- [ ] Backend redeployed with new CORS

## 💾 Step 4: Migrate Database

### 4.1 Pull Environment Variables
```bash
vercel env pull .env.local
```
- [ ] Environment variables pulled

### 4.2 Update Database Script for Postgres

Edit `scripts/create_database.py` to use Postgres:
```python
import os
from dotenv import load_dotenv
import psycopg2

load_dotenv('.env.local')
DATABASE_URL = os.getenv('DATABASE_URL')

if DATABASE_URL.startswith('postgres://'):
    DATABASE_URL = DATABASE_URL.replace('postgres://', 'postgresql://', 1)

conn = psycopg2.connect(DATABASE_URL)
# ... rest of script
```
- [ ] Database script updated for Postgres

### 4.3 Run Migration
```bash
python scripts/create_database.py
```
- [ ] Database migrated to Vercel Postgres
- [ ] 10 sellers created
- [ ] All tables populated

## 🧪 Step 5: Test Production

### 5.1 Test Backend Login
```bash
curl -X POST https://YOUR-BACKEND-URL.vercel.app/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"prince@gmail.com","password":"password123"}'
```
Expected: JWT token + seller data
- [ ] Backend login works

### 5.2 Test Frontend

Open browser: `https://YOUR-FRONTEND-URL.vercel.app`

- [ ] Login page loads
- [ ] Can login with prince@gmail.com / password123
- [ ] Dashboard loads
- [ ] Shows "Prince Electronics Store"
- [ ] Shows revenue: $55,300.68 (or similar)
- [ ] Shows 10 products
- [ ] No CORS errors in console

### 5.3 Test Multi-Tenant

- [ ] Logout
- [ ] Login with john@gmail.com / password123
- [ ] Dashboard shows "John Fashion Hub"
- [ ] Shows different products (Fashion items)
- [ ] Shows different metrics
- [ ] Confirms data isolation

## ✅ Final Verification

### Backend Checklist
- [ ] Health endpoint works
- [ ] Login endpoint works
- [ ] Dashboard endpoint works
- [ ] Returns data from Postgres
- [ ] CORS configured correctly
- [ ] Environment variables set

### Frontend Checklist
- [ ] Login page loads
- [ ] Can submit login form
- [ ] Redirects to dashboard after login
- [ ] Dashboard displays data
- [ ] Logout works
- [ ] No console errors

### Database Checklist
- [ ] Vercel Postgres connected
- [ ] All 18 tables created
- [ ] 10 sellers populated
- [ ] Products, sales, reviews populated
- [ ] Queries work correctly
- [ ] Multi-tenant isolation working

## 🎉 Success Criteria

Your deployment is successful when:

✅ Backend URL returns `{"status": "healthy"}`
✅ Login returns JWT token
✅ Dashboard loads with real data
✅ Prince sees Prince's data
✅ John sees John's different data
✅ No errors in browser console
✅ No errors in Vercel logs

## 📊 Deployment URLs

Record your URLs here:

**Backend URL**: ___________________________________________

**Frontend URL**: __________________________________________

**Vercel Dashboard**: https://vercel.com/dashboard

## 🐛 Troubleshooting

### Backend Issues

**"Module not found"**
- Check `requirements.txt` has all dependencies
- Redeploy: `vercel --prod`

**"Database connection failed"**
- Verify Vercel Postgres is added: `vercel storage ls`
- Check DATABASE_URL is set: `vercel env ls`

**"Internal Server Error"**
- Check Vercel logs: Vercel Dashboard → Deployments → View Logs
- Verify SECRET_KEY is set

### Frontend Issues

**"API calls failing"**
- Check `.env.production` has correct backend URL
- Verify CORS is configured in backend
- Check browser console for errors

**"404 on page refresh"**
- Ensure `vercel.json` has rewrites configuration

**"Login not working"**
- Check backend URL in `.env.production`
- Verify backend is deployed and healthy
- Check network tab in browser dev tools

### Database Issues

**"No data showing"**
- Verify database migration ran successfully
- Check Vercel Postgres connection
- Test backend endpoints with curl

**"Wrong data showing"**
- Verify tenant_id filtering in queries
- Check JWT token contains correct tenant_id
- Test with different seller accounts

## 📞 Support Resources

- **Vercel Docs**: https://vercel.com/docs
- **Vercel Postgres**: https://vercel.com/docs/storage/vercel-postgres
- **FastAPI on Vercel**: https://vercel.com/docs/frameworks/fastapi

## 📝 Notes

- Deployment typically takes 2-5 minutes
- Database migration may take 1-2 minutes
- First request after deployment may be slow (cold start)
- Subsequent requests will be fast

## ✨ Congratulations!

Once all checkboxes are checked, your Amazon Seller Intelligence Platform is live! 🎊

Share your URLs:
- Backend: https://YOUR-BACKEND.vercel.app
- Frontend: https://YOUR-FRONTEND.vercel.app

Users can now login and see their data from the database!
