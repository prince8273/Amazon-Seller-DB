// API Configuration
const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

/**
 * Make API calls with automatic token handling
 */
export const apiCall = async (endpoint, options = {}) => {
    const token = localStorage.getItem("token");
    
    const response = await fetch(`${API_URL}${endpoint}`, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            "Authorization": token ? `Bearer ${token}` : "",
            ...options.headers
        }
    });
    
    if (!response.ok) {
        const error = await response.json().catch(() => ({ detail: "Request failed" }));
        throw new Error(error.detail || `API Error: ${response.status}`);
    }
    
    const data = await response.json();
    // Handle payload wrapper if present
    return data?.payload || data;
};

/**
 * Authentication API calls
 */
export const authAPI = {
    login: async (email, password) => {
        const response = await apiCall("/api/auth/login", {
            method: "POST",
            body: JSON.stringify({ email, password })
        });
        
        // Store token with new field name
        if (response.access_token) {
            localStorage.setItem("token", response.access_token);
            localStorage.setItem("tokenType", response.token_type || "bearer");
            localStorage.setItem("tenant_id", response.tenant_id);
            localStorage.setItem("user_id", response.user_id);
            if (response.seller) {
                localStorage.setItem("seller", JSON.stringify(response.seller));
            }
        }
        
        return response;
    },
    
    getMe: async () => {
        return apiCall("/api/auth/me", { method: "GET" });
    },
    
    logout: () => {
        localStorage.removeItem("token");
        localStorage.removeItem("tokenType");
        localStorage.removeItem("tenant_id");
        localStorage.removeItem("user_id");
        localStorage.removeItem("seller");
    },
    
    isAuthenticated: () => {
        return !!localStorage.getItem("token");
    },
    
    getSeller: () => {
        const seller = localStorage.getItem("seller");
        return seller ? JSON.parse(seller) : null;
    }
};

/**
 * Dashboard API calls
 */
export const dashboardAPI = {
    getKPIs: async () => {
        return apiCall("/api/v1/dashboard/kpis", { method: "GET" });
    },
    
    getTrends: async () => {
        return apiCall("/api/v1/dashboard/trends", { method: "GET" });
    },
    
    getAlerts: async () => {
        return apiCall("/api/v1/dashboard/alerts", { method: "GET" });
    },
    
    getInsights: async () => {
        return apiCall("/api/v1/dashboard/insights", { method: "GET" });
    },
    
    getStats: async () => {
        return apiCall("/api/v1/dashboard/stats", { method: "GET" });
    }
};

/**
 * Amazon Sync API calls
 */
export const syncAPI = {
    syncAll: async () => {
        return apiCall("/api/v1/sync/amazon", { method: "POST" });
    },
    
    syncInventory: async () => {
        return apiCall("/api/v1/sync/amazon/inventory", { method: "POST" });
    },
    
    syncOrders: async () => {
        return apiCall("/api/v1/sync/amazon/orders", { method: "POST" });
    },
    
    getStatus: async () => {
        return apiCall("/api/v1/sync/status", { method: "GET" });
    }
};

/**
 * Seller/Dashboard API calls (legacy)
 */
export const sellerAPI = {
    getDashboard: async () => {
        return apiCall("/api/seller/dashboard", {
            method: "GET"
        });
    }
};

export default apiCall;
