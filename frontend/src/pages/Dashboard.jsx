import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { authAPI, sellerAPI } from '../config/api';

const Dashboard = () => {
    const [seller, setSeller] = useState(null);
    const [metrics, setMetrics] = useState(null);
    const [products, setProducts] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');
    const navigate = useNavigate();

    useEffect(() => {
        // Check authentication
        if (!authAPI.isAuthenticated()) {
            navigate("/login");
            return;
        }
        
        loadDashboard();
    }, [navigate]);

    const loadDashboard = async () => {
        try {
            const data = await sellerAPI.getDashboard();
            setSeller(data.seller);
            setMetrics(data.metrics);
            setProducts(data.products);
        } catch (err) {
            setError(err.message);
            if (err.message.includes("401") || err.message.includes("authentication")) {
                // Token expired, redirect to login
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
                <button onClick={loadDashboard}>Retry</button>
            </div>
        );
    }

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

            {/* Metrics Grid */}
            <div className="metrics-grid">
                <div className="metric-card">
                    <h3>Revenue</h3>
                    <p className="metric-value">
                        ${metrics?.revenue?.value?.toLocaleString()}
                    </p>
                    <span className={`metric-change ${metrics?.revenue?.change > 0 ? 'positive' : 'negative'}`}>
                        {metrics?.revenue?.change > 0 ? '↑' : '↓'} {Math.abs(metrics?.revenue?.change)}%
                    </span>
                </div>

                <div className="metric-card">
                    <h3>Products</h3>
                    <p className="metric-value">
                        {metrics?.products?.value}
                    </p>
                    <span className={`metric-change ${metrics?.products?.change > 0 ? 'positive' : 'negative'}`}>
                        {metrics?.products?.change > 0 ? '↑' : '↓'} {Math.abs(metrics?.products?.change)}%
                    </span>
                </div>

                <div className="metric-card">
                    <h3>Orders</h3>
                    <p className="metric-value">
                        {metrics?.orders?.value}
                    </p>
                    <span className={`metric-change ${metrics?.orders?.change > 0 ? 'positive' : 'negative'}`}>
                        {metrics?.orders?.change > 0 ? '↑' : '↓'} {Math.abs(metrics?.orders?.change)}%
                    </span>
                </div>

                <div className="metric-card">
                    <h3>Reviews</h3>
                    <p className="metric-value">
                        {metrics?.reviews?.value}
                    </p>
                    <span className={`metric-change ${metrics?.reviews?.change > 0 ? 'positive' : 'negative'}`}>
                        {metrics?.reviews?.change > 0 ? '↑' : '↓'} {Math.abs(metrics?.reviews?.change)}%
                    </span>
                </div>
            </div>

            {/* Products Table */}
            <div className="products-section">
                <h2>Your Products</h2>
                <div className="products-table">
                    <table>
                        <thead>
                            <tr>
                                <th>Product Name</th>
                                <th>Category</th>
                                <th>Price</th>
                                <th>Inventory</th>
                            </tr>
                        </thead>
                        <tbody>
                            {products.map((product) => (
                                <tr key={product.id}>
                                    <td>{product.name}</td>
                                    <td>{product.category}</td>
                                    <td>${product.price}</td>
                                    <td>
                                        <span className={product.inventory < 50 ? 'low-stock' : ''}>
                                            {product.inventory}
                                        </span>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    );
};

export default Dashboard;
