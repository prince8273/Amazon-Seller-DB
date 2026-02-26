# Internal API Key Setup

## Overview
The Mock API (port 3001) now supports internal service-to-service communication using an internal API key. This allows backend services to call the API without JWT authentication.

## How It Works

### 1. Middleware
The FastAPI application includes middleware that checks for the `X-Internal-Key` header in incoming requests:
- If the header matches the internal API key, JWT authentication is bypassed
- If the header is missing or incorrect, normal JWT authentication is required

### 2. Configuration
The internal API key is configured via environment variable:
```bash
INTERNAL_API_KEY=super-secret-internal-key-change-in-production
```

**Default value:** `super-secret-internal-key-change-in-production`

### 3. Usage
To make internal service calls, include the header:
```bash
curl -H "X-Internal-Key: super-secret-internal-key-change-in-production" \
     http://localhost:3001/api/v1/dashboard/kpis
```

Or in JavaScript/Node.js:
```javascript
const response = await fetch('http://localhost:3001/api/v1/dashboard/kpis', {
  headers: {
    'X-Internal-Key': 'super-secret-internal-key-change-in-production'
  }
});
```

## Security Notes

1. **Change in Production**: Always use a strong, unique key in production environments
2. **Environment Variables**: Store the key in environment variables, never hardcode it
3. **HTTPS Only**: In production, ensure all internal communication uses HTTPS
4. **Network Isolation**: Ideally, internal services should be on a private network

## Testing

After restarting the Mock API, test the internal key:

```bash
# Without internal key (should require JWT)
curl http://localhost:3001/api/v1/dashboard/kpis

# With internal key (should work without JWT)
curl -H "X-Internal-Key: super-secret-internal-key-change-in-production" \
     http://localhost:3001/api/v1/dashboard/kpis
```

## Files Modified

1. `src/main.py` - Added middleware to check X-Internal-Key header
2. `src/services/auth_service.py` - Updated to skip JWT validation for internal calls
