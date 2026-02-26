# Amazon Seller Intelligence Platform - Deployment Script (PowerShell)
# This script deploys both backend and frontend to Vercel

Write-Host "🚀 Amazon Seller Intelligence Platform - Deployment" -ForegroundColor Cyan
Write-Host "==================================================" -ForegroundColor Cyan
Write-Host ""

# Check if vercel CLI is installed
$vercelInstalled = Get-Command vercel -ErrorAction SilentlyContinue
if (-not $vercelInstalled) {
    Write-Host "❌ Vercel CLI not found. Installing..." -ForegroundColor Red
    npm install -g vercel
}

Write-Host "📦 Step 1: Deploy Backend" -ForegroundColor Yellow
Write-Host "-------------------------" -ForegroundColor Yellow
Write-Host "Deploying Python/FastAPI backend..."
vercel --prod

Write-Host ""
Write-Host "✅ Backend deployed!" -ForegroundColor Green
Write-Host ""
Write-Host "⚠️  IMPORTANT: Copy your backend URL from above" -ForegroundColor Yellow
Write-Host "   Example: https://amazon-seller-backend.vercel.app"
Write-Host ""
$BACKEND_URL = Read-Host "Enter your backend URL"

# Update frontend environment
Write-Host ""
Write-Host "📝 Step 2: Update Frontend Configuration" -ForegroundColor Yellow
Write-Host "----------------------------------------" -ForegroundColor Yellow
"VITE_API_URL=$BACKEND_URL" | Out-File -FilePath "frontend\.env.production" -Encoding UTF8
Write-Host "✅ Frontend configured with backend URL" -ForegroundColor Green

Write-Host ""
Write-Host "📦 Step 3: Deploy Frontend" -ForegroundColor Yellow
Write-Host "-------------------------" -ForegroundColor Yellow
Set-Location frontend
Write-Host "Deploying React/Vite frontend..."
vercel --prod
Set-Location ..

Write-Host ""
Write-Host "🎉 Deployment Complete!" -ForegroundColor Green
Write-Host "=======================" -ForegroundColor Green
Write-Host ""
Write-Host "✅ Backend: Check Vercel dashboard for URL" -ForegroundColor Green
Write-Host "✅ Frontend: Check Vercel dashboard for URL" -ForegroundColor Green
Write-Host ""
Write-Host "📋 Next Steps:" -ForegroundColor Cyan
Write-Host "1. Add Vercel Postgres: vercel storage add"
Write-Host "2. Set SECRET_KEY in Vercel dashboard"
Write-Host "3. Migrate database: python scripts/create_database.py"
Write-Host "4. Test login at your frontend URL"
Write-Host ""
Write-Host "📖 See DEPLOY_TO_VERCEL.md for detailed instructions" -ForegroundColor Cyan
