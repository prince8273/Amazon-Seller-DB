#!/bin/bash

# Amazon Seller Intelligence Platform - Deployment Script
# This script deploys both backend and frontend to Vercel

echo "🚀 Amazon Seller Intelligence Platform - Deployment"
echo "=================================================="
echo ""

# Check if vercel CLI is installed
if ! command -v vercel &> /dev/null
then
    echo "❌ Vercel CLI not found. Installing..."
    npm install -g vercel
fi

echo "📦 Step 1: Deploy Backend"
echo "-------------------------"
echo "Deploying Python/FastAPI backend..."
vercel --prod

echo ""
echo "✅ Backend deployed!"
echo ""
echo "⚠️  IMPORTANT: Copy your backend URL from above"
echo "   Example: https://amazon-seller-backend.vercel.app"
echo ""
read -p "Enter your backend URL: " BACKEND_URL

# Update frontend environment
echo ""
echo "📝 Step 2: Update Frontend Configuration"
echo "----------------------------------------"
echo "VITE_API_URL=$BACKEND_URL" > frontend/.env.production
echo "✅ Frontend configured with backend URL"

echo ""
echo "📦 Step 3: Deploy Frontend"
echo "-------------------------"
cd frontend
echo "Deploying React/Vite frontend..."
vercel --prod
cd ..

echo ""
echo "🎉 Deployment Complete!"
echo "======================="
echo ""
echo "✅ Backend: Check Vercel dashboard for URL"
echo "✅ Frontend: Check Vercel dashboard for URL"
echo ""
echo "📋 Next Steps:"
echo "1. Add Vercel Postgres: vercel storage add"
echo "2. Set SECRET_KEY in Vercel dashboard"
echo "3. Migrate database: python scripts/create_database.py"
echo "4. Test login at your frontend URL"
echo ""
echo "📖 See DEPLOY_TO_VERCEL.md for detailed instructions"
