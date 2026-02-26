import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { authAPI, dashboardAPI } from '../config/api';

const DashboardComplete = () => {
    const [kpis, setKpis] = useState(null);
    const [trends, setTrends] = useState([]);
    const [alerts, setAlerts] = useState([]);
    const [insights, setInsights] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');
    const navigate = useNavigate();

    useEffect(() => {
        if (!authAPI.isAuthenticated()) {
            navigate("/login");
            return;
        }
        
        loadDashboardData();
    }, [navigate]);

    const loadDashboardData = async () => {
        try {
            // Load all dashboard data in parallel
            const [kpisData, trendsData, alertsData, insightsData] = await Promise.all([
                dashboardAPI.getKPIs(),
                dashboardAPI.getTrends(),
                dashboardAPI.getAlerts(),
                dashboardAPI.getInsights()
            ]);
            
            setKpis(kpisData);
            setTrends(trendsData.trends || []);
            setAlerts(alertsData.alerts || []);
            setInsights(insightsData.insights || []);
        } catch (err) {
            setError(err.message);
            if (err.message.includes("401") || err.message.includes("authentication")) {
                authAPI.logout();
                navigate("/login");
            }
        } finally {
            setLoading(false);
        }
    };

    const handleLogout = () => {
        authAPI.logout();
        navigate("/login");
    };

    if (loading) {
        return (
            <div className="loading-container">
                <div className="spinner"></div>
                <p>Loading your dashboard...</p>
            </div>
        );
    }

    if (error) {
        return (
            <div className="error-container">
                <p>Error: {error}</p>
                <button onClick={loadDashboardData}>Retry</button>
            </div>
        );
    }

    const seller = authAPI.getSeller();

    return (
        <div className="dashboard">
            {/* Header */}
            <header className="dashboard-header">
                <div className="header-left">
                    <h1>Welcome, {seller?.store_name}!</h1>
                    <p>Rating: ⭐ {seller?.rating}/5.0</p>
                </div>
                <div className="header-right">
                    <button onClick={handleLogout} className="btn-secondary">
                        Logout
                    </button>
                </div>
            </header>

            {/* KPI Metrics */}
            <div className="metrics-grid">
                <div className="metric-card">
                    <h3>Revenue</h3>
                    <p className="metric-value">
                        ${kpis?.revenue?.value?.toLocaleString()}
                    </p>
                    <span className={`metric-change ${kpis?.revenue?.change === 'up' ? 'positive' : 'negative'}`}>
                        {kpis?.revenue?.change === 'up' ? '↑' : '↓'} {kpis?.revenue?.trend}%
                    </span>
                </div>

                <div className="metric-card">
                    <h3>Orders</h3>
                    <p className="metric-value">
                        {kpis?.orders?.value}
                    </p>
                    <span className={`metric-change ${kpis?.orders?.change === 'up' ? 'positive' : 'negative'}`}>
                        {kpis?.orders?.change === 'up' ? '↑' : '↓'} {kpis?.orders?.trend}%
                    </span>
                </div>

                <div className="metric-card">
                    <h3>Products</h3>
                    <p className="metric-value">
                        {kpis?.products?.value}
                    </p>
                    <span className={`metric-change ${kpis?.products?.change === 'up' ? 'positive' : 'negative'}`}>
                        {kpis?.products?.change === 'up' ? '↑' : '↓'} {kpis?.products?.trend}%
                    </span>
                </div>

                <div className="metric-card">
                    <h3>Avg Order Value</h3>
                    <p className="metric-value">
                        ${kpis?.avg_order_value?.value?.toFixed(2)}
                    </p>
                    <span className={`metric-change ${kpis?.avg_order_value?.change === 'up' ? 'positive' : 'negative'}`}>
                        {kpis?.avg_order_value?.change === 'up' ? '↑' : '↓'} {kpis?.avg_order_value?.trend}%
                    </span>
                </div>
            </div>

            {/* Alerts Section */}
            {alerts.length > 0 && (
                <div className="alerts-section">
                    <h2>Active Alerts ({alerts.length})</h2>
                    <div className="alerts-list">
                        {alerts.map((alert) => (
                            <div key={alert.id} className={`alert alert-${alert.priority}`}>
                                <div className="alert-header">
                                    <span className="alert-priority">{alert.priority.toUpperCase()}</span>
                                    <span className="alert-type">{alert.type}</span>
                                </div>
                                <h4>{alert.title}</h4>
                                <p>{alert.message}</p>
                                {alert.action && (
                                    <button className="btn-action">
                                        {alert.action.label}
                                    </button>
                                )}
                                <div className="alert-meta">
                                    <span>Confidence: {(alert.confidence * 100).toFixed(0)}%</span>
                                    <span>Impact: {alert.impact}</span>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            )}

            {/* Insights Section */}
            {insights.length > 0 && (
                <div className="insights-section">
                    <h2>AI Insights ({insights.length})</h2>
                    <div className="insights-list">
                        {insights.map((insight) => (
                            <div key={insight.id} className={`insight insight-${insight.type}`}>
                                <div className="insight-header">
                                    <span className="insight-type">{insight.type}</span>
                                    <span className="insight-confidence">
                                        {(insight.confidence * 100).toFixed(0)}% confident
                                    </span>
                                </div>
                                <h4>{insight.title}</h4>
                                <p>{insight.summary}</p>
                                {insight.action && (
                                    <button className="btn-action">
                                        {insight.action.label}
                                    </button>
                                )}
                                <div className="insight-meta">
                                    <span>Impact: {insight.impact}</span>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            )}

            {/* Trends Chart (Simple visualization) */}
            {trends.length > 0 && (
                <div className="trends-section">
                    <h2>Revenue Trends (Last 30 Days)</h2>
                    <div className="trends-chart">
                        <table>
                            <thead>
                                <tr>
                                    <th>Date</th>
                                    <th>Revenue</th>
                                    <th>Orders</th>
                                </tr>
                            </thead>
                            <tbody>
                                {trends.slice(-7).map((trend) => (
                                    <tr key={trend.date}>
                                        <td>{new Date(trend.date).toLocaleDateString()}</td>
                                        <td>${trend.revenue.toFixed(2)}</td>
                                        <td>{trend.orders}</td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </div>
            )}
        </div>
    );
};

export default DashboardComplete;
