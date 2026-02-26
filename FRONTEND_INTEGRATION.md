# Frontend Integration Guide

## Overview

This mock backend provides all the endpoints expected by the E-commerce Intelligence frontend according to `FRONTEND_ARCHITECTURE.md`.

## Complete API Reference

### 1. Dashboard Endpoints

#### Get KPI Metrics
```typescript
GET /api/v1/dashboard/stats?date_range=30d

Response: {
  payload: {
    gmv: {
      value: number,
      change: number,
      trend: 'up' | 'down' | 'stable',
      currency: string
    },
    margin: {
      value: number,
      change: number,
      trend: 'up' | 'down' | 'stable'
    },
    conversion: {
      value: number,
      change: number,
      trend: 'up' | 'down' | 'stable'
    },
    inventory_health: {
      value: number,
      at_risk_products: number,
      out_of_stock: number,
      low_stock: number,
      change: number,
      trend: 'up' | 'down' | 'stable'
    }
  }
}
```

#### Get Trend Data
```typescript
GET /api/v1/dashboard/trends?days=30

Response: {
  payload: {
    trends: Array<{
      date: string,
      sales: number,
      revenue: number,
      orders: number
    }>
  }
}
```

#### Get Alerts
```typescript
GET /api/v1/dashboard/alerts

Response: {
  payload: {
    alerts: Array<{
      id: string,
      type: 'pricing' | 'inventory' | 'sentiment' | 'forecast',
      severity: 'low' | 'medium' | 'high' | 'critical',
      title: string,
      description: string,
      product_id?: string,
      created_at: string,
      action_required: boolean,
      recommended_action: string
    }>,
    total_alerts: number,
    critical_count: number,
    high_count: number
  }
}
```

#### Get Insights
```typescript
GET /api/v1/dashboard/insights

Response: {
  payload: {
    insights: Array<{
      id: string,
      type: 'opportunity' | 'risk' | 'trend',
      title: string,
      description: string,
      confidence: number,
      impact: 'low' | 'medium' | 'high',
      related_products: string[]
    }>
  }
}
```

### 2. Pricing Endpoints

#### Get Pricing Analysis
```typescript
GET /api/v1/pricing/analysis?product_id=B0ABC123

Response: {
  payload: {
    product_id: string,
    product_name: string,
    current_price: number,
    suggested_price: number,
    price_gap: number,
    price_gap_percentage: number,
    competitor_prices: Array<{
      competitor_id: string,
      name: string,
      price: number
    }>,
    confidence_score: number,
    reasoning: string,
    expected_impact: {
      revenue_change: number,
      margin_change: number,
      volume_change: number
    }
  }
}
```

#### Get Price History
```typescript
GET /api/v1/pricing/history/:productId?days=30

Response: {
  payload: {
    product_id: string,
    history: Array<{
      date: string,
      price: number,
      competitor_id?: string,
      source: 'your_store' | 'competitor'
    }>,
    period: string
  }
}
```

#### Get Competitor Matrix
```typescript
GET /api/v1/pricing/matrix?category=Electronics

Response: {
  payload: {
    matrix: Array<{
      product_id: string,
      product_name: string,
      sku: string,
      category: string,
      your_price: number,
      competitor_prices: Record<string, number>,
      lowest_competitor: number,
      price_gap: number,
      position: 'leading' | 'trailing'
    }>,
    competitors: Array<{
      id: string,
      name: string
    }>,
    summary: {
      total_products: number,
      leading_count: number,
      trailing_count: number,
      average_gap: number
    }
  }
}
```

### 3. Forecast Endpoints

#### Get Product Forecast
```typescript
GET /api/v1/forecast/product/:productId?horizon=30

Response: {
  payload: {
    product_id: string,
    product_name: string,
    forecast_horizon_days: number,
    predicted_demand: number[],
    confidence_intervals: Array<[number, number]>,
    seasonality_detected: boolean,
    seasonality_pattern: {
      detected: boolean,
      period: number,
      strength: number,
      peaks: number[]
    },
    inventory_alerts: Array<{
      alert_type: 'stockout_risk' | 'overstock_risk' | 'reorder_point',
      severity: 'low' | 'medium' | 'high' | 'critical',
      product_id: string,
      current_inventory: number,
      recommended_action: string,
      days_until_stockout?: number
    }>,
    confidence_score: number,
    model_version: string,
    current_inventory: number,
    avg_daily_demand: number,
    days_until_stockout: number
  }
}
```

#### Get Forecast Alerts
```typescript
GET /api/v1/forecast/alerts

Response: {
  payload: {
    alerts: Array<{
      alert_type: string,
      severity: string,
      product_id: string,
      product_name: string,
      sku: string,
      current_inventory: number,
      recommended_action: string,
      days_until_stockout: number
    }>,
    total_alerts: number,
    critical_count: number,
    high_count: number
  }
}
```

### 4. Transformation Endpoints

#### Get Sales Records
```typescript
POST /api/v1/transform/sales-records
Content-Type: application/json

{
  "startDate": "2026-01-01",
  "endDate": "2026-02-23",
  "marketplaceId": "ATVPDKIKX0DER"
}

Response: {
  payload: {
    salesRecords: Array<{
      sku: string,
      asin: string,
      date: string,
      quantity: number,
      revenue: string,
      marketplace: string,
      currency: string
    }>,
    totalRecords: number
  }
}
```

#### Get Products
```typescript
POST /api/v1/transform/products
Content-Type: application/json

{
  "marketplaceId": "ATVPDKIKX0DER"
}

Response: {
  payload: {
    products: Array<{
      sku: string,
      normalizedSku: string,
      name: string,
      category: string,
      price: number,
      currency: string,
      marketplace: string,
      inventoryLevel: number,
      metadata: object
    }>,
    totalProducts: number
  }
}
```

## Frontend Service Implementation Examples

### Dashboard Service
```typescript
// src/services/dashboardService.ts
import axios from 'axios';

const API_BASE = 'http://localhost:3000/api/v1';

export const dashboardService = {
  async getStats(dateRange?: string) {
    const response = await axios.get(`${API_BASE}/dashboard/stats`, {
      params: { date_range: dateRange }
    });
    return response.data.payload;
  },

  async getTrends(days: number = 30) {
    const response = await axios.get(`${API_BASE}/dashboard/trends`, {
      params: { days }
    });
    return response.data.payload.trends;
  },

  async getAlerts() {
    const response = await axios.get(`${API_BASE}/dashboard/alerts`);
    return response.data.payload;
  },

  async getInsights() {
    const response = await axios.get(`${API_BASE}/dashboard/insights`);
    return response.data.payload.insights;
  }
};
```

### Pricing Service
```typescript
// src/services/pricingService.ts
import axios from 'axios';

const API_BASE = 'http://localhost:3000/api/v1';

export const pricingService = {
  async getAnalysis(productId: string) {
    const response = await axios.get(`${API_BASE}/pricing/analysis`, {
      params: { product_id: productId }
    });
    return response.data.payload;
  },

  async getPriceHistory(productId: string, days: number = 30) {
    const response = await axios.get(`${API_BASE}/pricing/history/${productId}`, {
      params: { days }
    });
    return response.data.payload;
  },

  async getCompetitorMatrix(category?: string) {
    const response = await axios.get(`${API_BASE}/pricing/matrix`, {
      params: { category }
    });
    return response.data.payload;
  }
};
```

### Forecast Service
```typescript
// src/services/forecastService.ts
import axios from 'axios';

const API_BASE = 'http://localhost:3000/api/v1';

export const forecastService = {
  async getForecast(productId: string, horizon: number = 30) {
    const response = await axios.get(`${API_BASE}/forecast/product/${productId}`, {
      params: { horizon }
    });
    return response.data.payload;
  },

  async getAlerts() {
    const response = await axios.get(`${API_BASE}/forecast/alerts`);
    return response.data.payload;
  }
};
```

## React Query Hooks

### Dashboard Hooks
```typescript
// src/hooks/useDashboard.ts
import { useQuery } from '@tanstack/react-query';
import { dashboardService } from '../services/dashboardService';

export const useDashboardStats = (dateRange?: string) => {
  return useQuery({
    queryKey: ['dashboard', 'stats', dateRange],
    queryFn: () => dashboardService.getStats(dateRange),
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
};

export const useDashboardTrends = (days: number = 30) => {
  return useQuery({
    queryKey: ['dashboard', 'trends', days],
    queryFn: () => dashboardService.getTrends(days),
    staleTime: 10 * 60 * 1000, // 10 minutes
  });
};

export const useDashboardAlerts = () => {
  return useQuery({
    queryKey: ['dashboard', 'alerts'],
    queryFn: () => dashboardService.getAlerts(),
    staleTime: 2 * 60 * 1000, // 2 minutes
    refetchInterval: 5 * 60 * 1000, // Refetch every 5 minutes
  });
};
```

### Pricing Hooks
```typescript
// src/hooks/usePricing.ts
import { useQuery } from '@tanstack/react-query';
import { pricingService } from '../services/pricingService';

export const usePricingAnalysis = (productId: string) => {
  return useQuery({
    queryKey: ['pricing', 'analysis', productId],
    queryFn: () => pricingService.getAnalysis(productId),
    enabled: !!productId,
    staleTime: 60 * 60 * 1000, // 1 hour
  });
};

export const usePriceHistory = (productId: string, days: number = 30) => {
  return useQuery({
    queryKey: ['pricing', 'history', productId, days],
    queryFn: () => pricingService.getPriceHistory(productId, days),
    enabled: !!productId,
    staleTime: 60 * 60 * 1000, // 1 hour
  });
};

export const useCompetitorMatrix = (category?: string) => {
  return useQuery({
    queryKey: ['pricing', 'matrix', category],
    queryFn: () => pricingService.getCompetitorMatrix(category),
    staleTime: 60 * 60 * 1000, // 1 hour
  });
};
```

### Forecast Hooks
```typescript
// src/hooks/useForecast.ts
import { useQuery } from '@tanstack/react-query';
import { forecastService } from '../services/forecastService';

export const useForecast = (productId: string, horizon: number = 30) => {
  return useQuery({
    queryKey: ['forecast', productId, horizon],
    queryFn: () => forecastService.getForecast(productId, horizon),
    enabled: !!productId,
    staleTime: 12 * 60 * 60 * 1000, // 12 hours
  });
};

export const useForecastAlerts = () => {
  return useQuery({
    queryKey: ['forecast', 'alerts'],
    queryFn: () => forecastService.getAlerts(),
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
};
```

## Component Examples

### Dashboard Component
```typescript
// src/pages/Dashboard.tsx
import React from 'react';
import { useDashboardStats, useDashboardTrends, useDashboardAlerts } from '../hooks/useDashboard';

export const Dashboard: React.FC = () => {
  const { data: stats, isLoading: statsLoading } = useDashboardStats();
  const { data: trends, isLoading: trendsLoading } = useDashboardTrends(30);
  const { data: alerts, isLoading: alertsLoading } = useDashboardAlerts();

  if (statsLoading || trendsLoading || alertsLoading) {
    return <div>Loading...</div>;
  }

  return (
    <div className="dashboard">
      <div className="kpi-cards">
        <MetricCard
          title="GMV"
          value={`$${stats.gmv.value}`}
          change={stats.gmv.change}
          trend={stats.gmv.trend}
        />
        <MetricCard
          title="Margin"
          value={`${stats.margin.value}%`}
          change={stats.margin.change}
          trend={stats.margin.trend}
        />
        <MetricCard
          title="Inventory Health"
          value={`${stats.inventory_health.value}%`}
          change={stats.inventory_health.change}
          trend={stats.inventory_health.trend}
        />
      </div>

      <TrendChart data={trends} />
      
      <AlertPanel alerts={alerts.alerts} />
    </div>
  );
};
```

### Pricing Page Component
```typescript
// src/pages/PricingPage.tsx
import React, { useState } from 'react';
import { usePricingAnalysis, useCompetitorMatrix } from '../hooks/usePricing';

export const PricingPage: React.FC = () => {
  const [selectedProduct, setSelectedProduct] = useState<string>('');
  const { data: analysis } = usePricingAnalysis(selectedProduct);
  const { data: matrix } = useCompetitorMatrix();

  return (
    <div className="pricing-page">
      <CompetitorMatrix
        data={matrix}
        onProductSelect={setSelectedProduct}
      />
      
      {analysis && (
        <PricingAnalysisPanel
          analysis={analysis}
          onApplyRecommendation={() => {
            // Handle price update
          }}
        />
      )}
    </div>
  );
};
```

## Testing

```bash
# Start the mock backend
npm start

# Test dashboard endpoints
curl http://localhost:3000/api/v1/dashboard/stats
curl http://localhost:3000/api/v1/dashboard/trends?days=30
curl http://localhost:3000/api/v1/dashboard/alerts

# Test pricing endpoints
curl "http://localhost:3000/api/v1/pricing/analysis?product_id=B0ABC123"
curl http://localhost:3000/api/v1/pricing/matrix

# Test forecast endpoints
curl http://localhost:3000/api/v1/forecast/product/B0ABC123?horizon=30
curl http://localhost:3000/api/v1/forecast/alerts
```

## Summary

This mock backend provides:

✅ All dashboard endpoints (stats, trends, alerts, insights)
✅ Complete pricing intelligence (analysis, history, competitor matrix)
✅ Demand forecasting (predictions, seasonality, alerts)
✅ Data transformation (sales records, products)
✅ Amazon SP-API compatible endpoints
✅ Response formats matching frontend expectations
✅ Realistic mock data with proper calculations

The frontend can now be developed and tested against this backend without needing the full Python backend or real Amazon API access.
