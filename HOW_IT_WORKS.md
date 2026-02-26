# How It Works - Database to Frontend Data Flow

## 🎯 Complete Data Journey

This document explains exactly how data flows from your SQLite database to the frontend when a user logs in.

## 📊 Database Structure

Your database has **10 sellers**, each with their own data:

```
seller_database.db
├── tenants (10 rows)
├── users (10 rows)
├── sellers (10 rows)
├── products (100 rows - 10 per seller)
├── sales_records (2,373 rows)
├── reviews (647 rows)
└── ... 12 more tables
```

## 🔐 Step-by-Step: Login Flow

### Step 1: User Enters Credentials

**Frontend (Login.jsx):**
```javascript
// User enters: prince@gmail.com / password123
const data = await authAPI.login(email, password);
```

**HTTP Request:**
```http
POST http://127.0.0.1:8001/api/auth/login
Content-Type: application/json

{
  "email": "prince@gmail.com",
  "password": "password123"
}
```

### Step 2: Backend Validates Credentials

**Backend (src/api/auth.py):**
```python
# Query 1: Find user by email
user = db.query(User).filter(User.email == "prince@gmail.com").first()

# SQL executed:
# SELECT * FROM users WHERE email = 'prince@gmail.com'
# Returns: user_id='user-001', tenant_id='tenant-001'

# Query 2: Verify password
if hash_password("password123") == user.hashed_password:
    # Password correct!
    
# Query 3: Get seller data
seller = db.query(Seller).filter(
    Seller.email == "prince@gmail.com",
    Seller.tenant_id == "tenant-001"
).first()

# SQL executed:
# SELECT * FROM sellers 
# WHERE email = 'prince@gmail.com' 
# AND tenant_id = 'tenant-001'
# Returns: store_name, rating, total_sales, etc.
```

### Step 3: Backend Returns JWT Token

**Backend Response:**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user_id": "user-001",
  "tenant_id": "tenant-001",
  "seller": {
    "store_name": "Prince Electronics Store",
    "email": "prince@gmail.com",
    "rating": 4.7,
    "total_sales": 125000.0,
    "total_products": 45,
    "total_orders": 890
  }
}
```

**JWT Token Contains:**
```json
{
  "user_id": "user-001",
  "email": "prince@gmail.com",
  "tenant_id": "tenant-001",
  "exp": 1772561617
}
```

### Step 4: Frontend Stores Auth Data

**Frontend (Login.jsx):**
```javascript
// Store in localStorage
localStorage.setItem("token", data.token);
localStorage.setItem("tenant_id", "tenant-001");
localStorage.setItem("user_id", "user-001");
localStorage.setItem("seller", JSON.stringify(data.seller));

// Redirect to dashboard
navigate("/dashboard");
```

## 📈 Step-by-Step: Dashboard Data Flow

### Step 5: Frontend Requests Dashboard

**Frontend (Dashboard.jsx):**
```javascript
// Component loads
useEffect(() => {
    loadDashboard();
}, []);

// Request dashboard data
const data = await sellerAPI.getDashboard();
```

**HTTP Request:**
```http
GET http://127.0.0.1:8001/api/seller/dashboard
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

### Step 6: Backend Extracts Tenant ID from Token

**Backend (src/services/auth_service.py):**
```python
# Decode JWT token
payload = jwt.decode(token, SECRET_KEY)
tenant_id = payload.get("tenant_id")  # "tenant-001"
email = payload.get("email")  # "prince@gmail.com"

# Attach to user object
user.tenant_id = tenant_id
```

### Step 7: Backend Queries Database (Filtered by Tenant)

**Backend (src/api/seller.py):**
```python
# Get tenant_id from authenticated user
tid = str(current_user.tenant_id)  # "tenant-001"

# Query 1: Get seller info
seller = db.query(Seller).filter(
    Seller.tenant_id == tid,
    Seller.email == current_user.email
).first()

# SQL: SELECT * FROM sellers 
#      WHERE tenant_id = 'tenant-001' 
#      AND email = 'prince@gmail.com'

# Query 2: Count products
products = db.query(func.count(Product.id)).filter(
    Product.tenant_id == tid
).scalar()

# SQL: SELECT COUNT(id) FROM products 
#      WHERE tenant_id = 'tenant-001'
# Returns: 10

# Query 3: Sum revenue
revenue = db.query(func.sum(SalesRecord.revenue)).filter(
    SalesRecord.tenant_id == tid
).scalar()

# SQL: SELECT SUM(revenue) FROM sales_records 
#      WHERE tenant_id = 'tenant-001'
# Returns: 55300.68

# Query 4: Count orders
orders = db.query(func.count(SalesRecord.id)).filter(
    SalesRecord.tenant_id == tid
).scalar()

# SQL: SELECT COUNT(id) FROM sales_records 
#      WHERE tenant_id = 'tenant-001'
# Returns: 250

# Query 5: Count reviews
reviews = db.query(func.count(Review.id)).filter(
    Review.tenant_id == tid
).scalar()

# SQL: SELECT COUNT(id) FROM reviews 
#      WHERE tenant_id = 'tenant-001'
# Returns: 69

# Query 6: Get recent products
recent_products = db.query(Product).filter(
    Product.tenant_id == tid
).limit(10).all()

# SQL: SELECT * FROM products 
#      WHERE tenant_id = 'tenant-001' 
#      LIMIT 10
# Returns: 10 products with all details
```

### Step 8: Backend Returns Dashboard Data

**Backend Response:**
```json
{
  "seller": {
    "store_name": "Prince Electronics Store",
    "rating": 4.7,
    "total_sales": 55300.68,
    "total_products": 10,
    "total_orders": 250
  },
  "metrics": {
    "revenue": {
      "value": 55300.68,
      "change": 12.5
    },
    "products": {
      "value": 10,
      "change": 5.0
    },
    "orders": {
      "value": 250,
      "change": 8.3
    },
    "reviews": {
      "value": 69,
      "change": 3.1
    }
  },
  "products": [
    {
      "id": "tenant-0-p01",
      "name": "Wireless Mouse",
      "price": 29.99,
      "inventory": 212,
      "category": "Electronics"
    },
    // ... 9 more products
  ]
}
```

### Step 9: Frontend Displays Data

**Frontend (Dashboard.jsx):**
```javascript
// Update state with data from database
setSeller(data.seller);
setMetrics(data.metrics);
setProducts(data.products);

// Render UI
<h1>Welcome, {seller.store_name}!</h1>
// Shows: "Welcome, Prince Electronics Store!"

<p>Rating: ⭐ {seller.rating}/5.0</p>
// Shows: "Rating: ⭐ 4.7/5.0"

<div className="metric-card">
  <h3>Revenue</h3>
  <p>${metrics.revenue.value.toLocaleString()}</p>
  // Shows: "$55,300.68"
</div>

<table>
  {products.map(product => (
    <tr>
      <td>{product.name}</td>
      // Shows: "Wireless Mouse"
      <td>${product.price}</td>
      // Shows: "$29.99"
      <td>{product.inventory}</td>
      // Shows: "212"
    </tr>
  ))}
</table>
```

## 🔒 Multi-Tenant Isolation

### What Happens When John Logs In?

**Same Flow, Different Data:**

1. John enters: john@gmail.com / password123
2. Backend finds: user_id='user-002', tenant_id='tenant-002'
3. Backend queries: WHERE tenant_id = 'tenant-002'
4. Returns John's data:
   - Store: "John Fashion Hub"
   - Products: 30 different products
   - Sales: John's sales only
   - Reviews: John's reviews only

**Prince NEVER sees John's data!**
**John NEVER sees Prince's data!**

Every query has `WHERE tenant_id = 'tenant-001'` or `'tenant-002'`

## 📊 Database Queries Summary

For each dashboard load, backend executes:

```sql
-- 1. Get seller info
SELECT * FROM sellers WHERE tenant_id = ? AND email = ?

-- 2. Count products
SELECT COUNT(id) FROM products WHERE tenant_id = ?

-- 3. Sum revenue
SELECT SUM(revenue) FROM sales_records WHERE tenant_id = ?

-- 4. Count orders
SELECT COUNT(id) FROM sales_records WHERE tenant_id = ?

-- 5. Count reviews
SELECT COUNT(id) FROM reviews WHERE tenant_id = ?

-- 6. Get products
SELECT * FROM products WHERE tenant_id = ? LIMIT 10
```

All queries filtered by `tenant_id` = complete data isolation!

## 🎯 Key Takeaways

1. **Login** → Backend checks database, returns JWT with tenant_id
2. **Dashboard** → Backend extracts tenant_id from JWT
3. **Queries** → All filtered by tenant_id (multi-tenant isolation)
4. **Response** → Real data from YOUR database
5. **Frontend** → Displays seller's data only

## ✅ Verification

Test with different sellers:

```bash
# Login as Prince
curl -X POST http://127.0.0.1:8001/api/auth/login \
  -d '{"email":"prince@gmail.com","password":"password123"}'
# Returns: tenant_id = "tenant-001"

# Login as John
curl -X POST http://127.0.0.1:8001/api/auth/login \
  -d '{"email":"john@gmail.com","password":"password123"}'
# Returns: tenant_id = "tenant-002"
```

Each gets their own data from the database!

## 🚀 Ready to Deploy

Now that you understand the data flow:
1. Deploy backend to Vercel
2. Deploy frontend to Vercel
3. Migrate database to Vercel Postgres
4. Login and see YOUR data come alive!

See **DEPLOY_TO_VERCEL.md** for deployment instructions.
