import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { authAPI } from '../config/api';

const Login = () => {
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);
    const navigate = useNavigate();

    const handleLogin = async (e) => {
        e.preventDefault();
        setError('');
        setLoading(true);

        try {
            // authAPI.login now handles token storage automatically
            const data = await authAPI.login(email, password);
            
            // Optionally fetch user profile
            // const userProfile = await authAPI.getMe();
            
            // Redirect to dashboard
            navigate("/dashboard");
        } catch (err) {
            setError(err.message || "Invalid email or password");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="login-container">
            <div className="login-card">
                <h1>Amazon Seller Intelligence</h1>
                <p>Sign in to your account</p>
                
                {error && (
                    <div className="error-message">
                        {error}
                    </div>
                )}
                
                <form onSubmit={handleLogin}>
                    <div className="form-group">
                        <label htmlFor="email">Email</label>
                        <input
                            id="email"
                            type="email"
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            placeholder="prince@gmail.com"
                            required
                            disabled={loading}
                        />
                    </div>
                    
                    <div className="form-group">
                        <label htmlFor="password">Password</label>
                        <input
                            id="password"
                            type="password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            placeholder="Enter your password"
                            required
                            disabled={loading}
                        />
                    </div>
                    
                    <button 
                        type="submit" 
                        className="btn-primary"
                        disabled={loading}
                    >
                        {loading ? "Signing in..." : "Sign In"}
                    </button>
                </form>
                
                <div className="test-accounts">
                    <p>Test Accounts:</p>
                    <ul>
                        <li>prince@gmail.com / password123</li>
                        <li>john@gmail.com / password123</li>
                        <li>mary@gmail.com / password123</li>
                    </ul>
                </div>
            </div>
        </div>
    );
};

export default Login;
