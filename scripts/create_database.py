import sqlite3
import uuid
import hashlib
import random
import json
import argparse
import sys
from datetime import datetime, timedelta

DB_PATH = "seller_database.db"

def generate_id():
    return str(uuid.uuid4())

def hash_password(password):
    """
    Hash password using SHA-256.
    NOTE: In production, use bcrypt or argon2 instead of SHA-256.
    SHA-256 is acceptable for dev/mock data only.
    """
    return hashlib.sha256(password.encode()).hexdigest()

def clear_database(conn):
    """Drop all tables and recreate them from scratch."""
    print("🗑️  Clearing existing database...")
    cursor = conn.cursor()
    
    # Disable foreign key constraints temporarily for safe drops
    cursor.execute("PRAGMA foreign_keys = OFF")
    
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    for table in tables:
        cursor.execute(f"DROP TABLE IF EXISTS {table[0]}")
    
    # Re-enable foreign key constraints
    cursor.execute("PRAGMA foreign_keys = ON")
    
    conn.commit()
    print("✅ Database cleared")
    create_all_tables(conn)

def create_all_tables(conn):
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS tenants (
        id TEXT PRIMARY KEY, name TEXT NOT NULL,
        slug TEXT UNIQUE NOT NULL, contact_email TEXT,
        plan TEXT DEFAULT 'basic', max_products INTEGER,
        max_users INTEGER, is_active BOOLEAN DEFAULT TRUE,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL, hashed_password TEXT NOT NULL,
        full_name TEXT, is_active BOOLEAN DEFAULT TRUE,
        is_superuser BOOLEAN DEFAULT FALSE,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        last_login DATETIME,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id)
    );
    CREATE TABLE IF NOT EXISTS sellers (
        id TEXT PRIMARY KEY, user_id TEXT NOT NULL UNIQUE,
        tenant_id TEXT NOT NULL, email TEXT NOT NULL,
        store_name TEXT NOT NULL, rating FLOAT DEFAULT 0.0,
        total_sales REAL DEFAULT 0, total_products INTEGER DEFAULT 0,
        total_orders INTEGER DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id),
        FOREIGN KEY (tenant_id) REFERENCES tenants(id),
        UNIQUE(tenant_id, email)
    );
    CREATE TABLE IF NOT EXISTS products (
        id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL,
        sku TEXT NOT NULL, normalized_sku TEXT, name TEXT NOT NULL,
        category TEXT, price REAL NOT NULL, cost REAL,
        currency TEXT DEFAULT 'USD', inventory_level INTEGER DEFAULT 0,
        marketplace TEXT DEFAULT 'Amazon', extra_metadata TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id)
    );
    CREATE TABLE IF NOT EXISTS sales_records (
        id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL,
        product_id TEXT NOT NULL, quantity INTEGER NOT NULL,
        revenue REAL NOT NULL, date DATE NOT NULL,
        marketplace TEXT, extra_data TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id),
        FOREIGN KEY (product_id) REFERENCES products(id)
    );
    CREATE TABLE IF NOT EXISTS reviews (
        id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL,
        product_id TEXT NOT NULL, rating INTEGER,
        text TEXT, review_text TEXT, sentiment TEXT, 
        sentiment_label TEXT, sentiment_score FLOAT,
        sentiment_confidence FLOAT, is_spam BOOLEAN DEFAULT FALSE,
        source TEXT DEFAULT 'Amazon',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id),
        FOREIGN KEY (product_id) REFERENCES products(id)
    );
    CREATE TABLE IF NOT EXISTS price_history (
        id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL,
        product_id TEXT NOT NULL, price REAL NOT NULL,
        competitor_id TEXT, source TEXT DEFAULT 'internal',
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id),
        FOREIGN KEY (product_id) REFERENCES products(id)
    );
    CREATE TABLE IF NOT EXISTS alerts (
        id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL,
        title TEXT NOT NULL, message TEXT NOT NULL,
        details TEXT, action_url TEXT, action_label TEXT,
        priority TEXT DEFAULT 'info', is_dismissed BOOLEAN DEFAULT FALSE,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id)
    );
    CREATE TABLE IF NOT EXISTS insights (
        id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL,
        type TEXT DEFAULT 'trend', title TEXT NOT NULL,
        summary TEXT NOT NULL, details TEXT,
        metrics TEXT, recommendation TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id)
    );
    CREATE TABLE IF NOT EXISTS competitor_prices (
        id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL,
        product_id TEXT NOT NULL, competitor_name TEXT NOT NULL,
        competitor_id TEXT, price REAL NOT NULL,
        source TEXT DEFAULT 'scraper',
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id),
        FOREIGN KEY (product_id) REFERENCES products(id)
    );
    CREATE TABLE IF NOT EXISTS pricing_recommendations (
        id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL,
        product_id TEXT NOT NULL, current_price REAL,
        recommended_price REAL, confidence FLOAT DEFAULT 0.0,
        expected_revenue REAL, expected_margin REAL,
        reasoning TEXT, status TEXT DEFAULT 'pending',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id),
        FOREIGN KEY (product_id) REFERENCES products(id)
    );
    CREATE TABLE IF NOT EXISTS promotions (
        id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL,
        name TEXT NOT NULL, discount FLOAT DEFAULT 0.0,
        start_date DATE, end_date DATE, status TEXT DEFAULT 'active',
        sales_lift FLOAT DEFAULT 0.0, revenue REAL DEFAULT 0,
        roi FLOAT DEFAULT 0.0, units_sold INTEGER DEFAULT 0,
        product_ids TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id)
    );
    CREATE TABLE IF NOT EXISTS forecast_data (
        id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL,
        product_id TEXT NOT NULL, date DATE NOT NULL,
        predicted_demand INTEGER DEFAULT 0,
        confidence_lower INTEGER DEFAULT 0,
        confidence_upper INTEGER DEFAULT 0,
        confidence_level FLOAT DEFAULT 0.95,
        model_version TEXT DEFAULT 'v1.0',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id),
        FOREIGN KEY (product_id) REFERENCES products(id)
    );
    CREATE TABLE IF NOT EXISTS inventory_alerts (
        id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL,
        product_id TEXT NOT NULL, product_name TEXT,
        priority TEXT DEFAULT 'warning', title TEXT NOT NULL,
        message TEXT NOT NULL, recommendation TEXT,
        impact TEXT, actionable BOOLEAN DEFAULT TRUE,
        is_dismissed BOOLEAN DEFAULT FALSE,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id),
        FOREIGN KEY (product_id) REFERENCES products(id)
    );
    CREATE TABLE IF NOT EXISTS query_history (
        id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL,
        user_id TEXT NOT NULL, query_text TEXT NOT NULL,
        query_mode TEXT DEFAULT 'quick', status TEXT DEFAULT 'completed',
        progress INTEGER DEFAULT 100, results TEXT,
        execution_time INTEGER DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id),
        FOREIGN KEY (user_id) REFERENCES users(id)
    );
    CREATE TABLE IF NOT EXISTS sentiment_themes (
        id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL,
        product_id TEXT NOT NULL, theme TEXT NOT NULL,
        sentiment TEXT, count INTEGER DEFAULT 0,
        percentage FLOAT DEFAULT 0.0,
        sample_reviews TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id),
        FOREIGN KEY (product_id) REFERENCES products(id)
    );
    CREATE TABLE IF NOT EXISTS complaints (
        id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL,
        product_id TEXT NOT NULL, review_id TEXT,
        category TEXT NOT NULL,
        severity TEXT DEFAULT 'medium', description TEXT,
        frequency INTEGER DEFAULT 1,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id),
        FOREIGN KEY (product_id) REFERENCES products(id),
        FOREIGN KEY (review_id) REFERENCES reviews(id)
    );
    CREATE TABLE IF NOT EXISTS user_preferences (
        id TEXT PRIMARY KEY, user_id TEXT NOT NULL UNIQUE,
        tenant_id TEXT NOT NULL, preferences TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id),
        FOREIGN KEY (tenant_id) REFERENCES tenants(id)
    );
    CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
    CREATE INDEX IF NOT EXISTS idx_users_tenant ON users(tenant_id);
    CREATE INDEX IF NOT EXISTS idx_products_tenant ON products(tenant_id);
    CREATE INDEX IF NOT EXISTS idx_sales_tenant ON sales_records(tenant_id);
    CREATE INDEX IF NOT EXISTS idx_reviews_tenant ON reviews(tenant_id);
    CREATE INDEX IF NOT EXISTS idx_sellers_email ON sellers(email);
    CREATE INDEX IF NOT EXISTS idx_sellers_tenant ON sellers(tenant_id);
    """)
    conn.commit()
    print("✅ All 18 tables created")

MOCK_SELLERS = [
    {"tid":"tenant-001","uid":"user-001","sid":"seller-001",
     "email":"princesingh29757@gmail.com","pwd":"password123","name":"Prince Kumar",
     "store":"Prince Electronics Store","rating":4.7,
     "sales":125000,"products":45,"orders":890,"cat":"Electronics","plan":"pro"},
    {"tid":"tenant-002","uid":"user-002","sid":"seller-002",
     "email":"john.smith.seller@gmail.com","pwd":"password123","name":"John Smith",
     "store":"John Fashion Hub","rating":4.3,
     "sales":89000,"products":30,"orders":654,"cat":"Fashion","plan":"basic"},
    {"tid":"tenant-003","uid":"user-003","sid":"seller-003",
     "email":"mary.johnson.store@gmail.com","pwd":"password123","name":"Mary Johnson",
     "store":"Mary Home Decor","rating":4.8,
     "sales":210000,"products":60,"orders":1200,"cat":"Home","plan":"pro"},
    {"tid":"tenant-004","uid":"user-004","sid":"seller-004",
     "email":"alex.brown.sports@gmail.com","pwd":"password123","name":"Alex Brown",
     "store":"Alex Sports World","rating":4.1,
     "sales":67000,"products":25,"orders":430,"cat":"Sports","plan":"basic"},
    {"tid":"tenant-005","uid":"user-005","sid":"seller-005",
     "email":"sara.wilson.beauty@gmail.com","pwd":"password123","name":"Sara Wilson",
     "store":"Sara Beauty Shop","rating":4.6,
     "sales":175000,"products":80,"orders":980,"cat":"Beauty","plan":"pro"},
    {"tid":"tenant-006","uid":"user-006","sid":"seller-006",
     "email":"rahul.sharma.tech@gmail.com","pwd":"password123","name":"Rahul Sharma",
     "store":"Rahul Tech Gadgets","rating":4.9,
     "sales":290000,"products":55,"orders":1500,"cat":"Electronics","plan":"enterprise"},
    {"tid":"tenant-007","uid":"user-007","sid":"seller-007",
     "email":"priya.patel.fashion@gmail.com","pwd":"password123","name":"Priya Patel",
     "store":"Priya Clothing Co","rating":4.4,
     "sales":95000,"products":40,"orders":720,"cat":"Fashion","plan":"basic"},
    {"tid":"tenant-008","uid":"user-008","sid":"seller-008",
     "email":"david.lee.books@gmail.com","pwd":"password123","name":"David Lee",
     "store":"David Books Store","rating":4.2,
     "sales":45000,"products":200,"orders":2100,"cat":"Books","plan":"basic"},
    {"tid":"tenant-009","uid":"user-009","sid":"seller-009",
     "email":"lisa.anderson.kitchen@gmail.com","pwd":"password123","name":"Lisa Anderson",
     "store":"Lisa Kitchen World","rating":4.5,
     "sales":140000,"products":70,"orders":860,"cat":"Kitchen","plan":"pro"},
    {"tid":"tenant-010","uid":"user-010","sid":"seller-010",
     "email":"demo@example.com","pwd":"demo123","name":"Demo User",
     "store":"Demo Test Store","rating":4.0,
     "sales":50000,"products":30,"orders":300,"cat":"General","plan":"basic"},
    {"tid":"tenant-011","uid":"user-011","sid":"seller-011",
     "email":"michael.chen.electronics@gmail.com","pwd":"password123","name":"Michael Chen",
     "store":"Chen Tech Solutions","rating":4.6,
     "sales":185000,"products":52,"orders":1050,"cat":"Electronics","plan":"pro"},
    {"tid":"tenant-012","uid":"user-012","sid":"seller-012",
     "email":"emma.rodriguez.home@gmail.com","pwd":"password123","name":"Emma Rodriguez",
     "store":"Emma's Home Essentials","rating":4.5,
     "sales":156000,"products":65,"orders":920,"cat":"Home","plan":"pro"},
    {"tid":"tenant-013","uid":"user-013","sid":"seller-013",
     "email":"james.williams.sports@gmail.com","pwd":"password123","name":"James Williams",
     "store":"Williams Athletic Gear","rating":4.3,
     "sales":98000,"products":38,"orders":680,"cat":"Sports","plan":"basic"},
    {"tid":"tenant-014","uid":"user-014","sid":"seller-014",
     "email":"sophia.martinez.beauty@gmail.com","pwd":"password123","name":"Sophia Martinez",
     "store":"Sophia's Beauty Boutique","rating":4.8,
     "sales":220000,"products":95,"orders":1350,"cat":"Beauty","plan":"enterprise"},
    {"tid":"tenant-015","uid":"user-015","sid":"seller-015",
     "email":"robert.taylor.books@gmail.com","pwd":"password123","name":"Robert Taylor",
     "store":"Taylor's Book Haven","rating":4.4,
     "sales":72000,"products":180,"orders":1800,"cat":"Books","plan":"basic"},
]

PRODUCTS_BY_CAT = {
    "Electronics": [("Wireless Mouse",29.99,12),("Mechanical Keyboard",89.99,35),
                    ("USB-C Hub",45.99,18),("Laptop Stand",39.99,15),
                    ("Webcam 1080p",59.99,22),("Bluetooth Headphones",79.99,28),
                    ("Charging Cable",12.99,3),("LED Desk Lamp",34.99,12),
                    ("Power Bank",49.99,18),("Smart Plug",19.99,7)],
    "Fashion":     [("Casual T-Shirt",24.99,8),("Yoga Pants",34.99,12),
                    ("Denim Jacket",59.99,22),("Summer Dress",44.99,16),
                    ("Sports Sneakers",69.99,25),("Leather Belt",19.99,6),
                    ("Wool Scarf",29.99,10),("Baseball Cap",14.99,4.5),
                    ("Formal Shirt",39.99,14),("Running Shorts",22.99,8)],
    "Home":        [("Throw Pillow",29.99,10),("Cutting Board",24.99,8),
                    ("Scented Candles",19.99,5),("Wall Clock",34.99,12),
                    ("Storage Basket",22.99,7),("Picture Frame",14.99,4),
                    ("Shower Curtain",27.99,9),("Bath Towels",39.99,14),
                    ("Desk Organizer",32.99,11),("Plant Pot",17.99,5.5)],
    "Sports":      [("Yoga Mat",39.99,14),("Resistance Bands",19.99,6),
                    ("Water Bottle",24.99,8),("Jump Rope",14.99,4.5),
                    ("Gym Gloves",22.99,7),("Foam Roller",29.99,10),
                    ("Running Armband",12.99,3.5),("Knee Brace",17.99,5.5),
                    ("Dumbbells Set",59.99,22),("Pull Up Bar",34.99,12)],
    "Beauty":      [("Vitamin C Serum",24.99,8),("Moisturizer",19.99,6),
                    ("Hair Growth Oil",22.99,7),("Makeup Brushes",29.99,10),
                    ("Face Wash",14.99,4.5),("Lip Gloss Set",12.99,3.5),
                    ("Eye Shadow",27.99,9),("Sunscreen SPF50",17.99,5.5),
                    ("Perfume",49.99,18),("Nail Polish Set",15.99,5)],
    "Books":       [("Business Guide",19.99,5),("Python Book",34.99,10),
                    ("Self Help Book",14.99,4),("Recipe Book",24.99,7),
                    ("Children Story",9.99,2.5),("Science History",29.99,8),
                    ("Finance Book",22.99,6),("Art Design Book",39.99,12),
                    ("Travel Guide",17.99,5),("Fiction Novel",12.99,3.5)],
    "Kitchen":     [("Chef Knife",49.99,18),("Cast Iron Skillet",59.99,22),
                    ("Spatula Set",14.99,4.5),("Mixing Bowls",29.99,10),
                    ("Coffee Grinder",39.99,14),("Vegetable Peeler",9.99,2.5),
                    ("Measuring Cups",12.99,3.5),("Baking Sheet",22.99,7),
                    ("Spice Rack",27.99,9),("Instant Pot",89.99,35)],
    "General":     [("Wireless Earbuds",39.99,14),("Smart Watch",79.99,28),
                    ("BT Speaker",49.99,18),("Phone Case",14.99,4.5),
                    ("Screen Protector",9.99,2.5),("Cable Kit",19.99,6),
                    ("Mini Fan",17.99,5.5),("Hardcover Notebook",12.99,3.5),
                    ("Premium Pens",22.99,7),("Sticky Notes",7.99,2)],
}

REVIEWS = {
    "positive": ["Amazing product! Exactly what I needed.",
                 "Great quality and fast delivery. Very satisfied!",
                 "Highly recommend this to everyone.",
                 "Best purchase I made this year!",
                 "Exceeded my expectations. Will buy again."],
    "neutral":  ["Average product. Does the job okay.",
                 "Okay quality for the price I paid.",
                 "Nothing special but works fine.",
                 "Decent product, expected a bit better."],
    "negative": ["Stopped working after 2 weeks. Disappointing.",
                 "Poor quality. Not worth the price at all.",
                 "Arrived damaged. Very unhappy.",
                 "Does not match the description at all."]
}

def seed_seller(conn, s, dry_run=False):
    """
    Seed a single seller with complete mock data including:
    - Tenant, user, and seller records
    - Products (10 per seller)
    - Sales records (60 days of history)
    - Reviews with sentiment analysis
    - Price history and competitor prices
    - Pricing recommendations
    - Alerts and insights
    - Forecasts and inventory alerts
    - Promotions, sentiment themes, complaints
    - Query history and user preferences
    
    Args:
        conn: SQLite database connection (None if dry_run=True)
        s: Seller dictionary with configuration
        dry_run: If True, print what would be seeded without writing to DB
    """
    tid, uid, sid = s["tid"], s["uid"], s["sid"]
    cat = s["cat"]
    
    if dry_run:
        print(f"  🔍 Would seed: {s['store']} ({s['email']})")
        return
    
    # Check if tenant already exists (idempotency) - only during real execution
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM tenants WHERE id=?", (tid,))
    if c.fetchone()[0] > 0:
        print(f"  ⏭  Skipping {s['store']} (already seeded)")
        return
    
    # Create tenant, user, and seller
    c = conn.cursor()
    
    # Set plan-based limits
    PLAN_LIMITS = {
        "basic": {"max_products": 100, "max_users": 2},
        "pro": {"max_products": 1000, "max_users": 10},
        "enterprise": {"max_products": 999999, "max_users": 999999}
    }
    limits = PLAN_LIMITS.get(s["plan"], PLAN_LIMITS["basic"])
    
    c.execute("INSERT INTO tenants (id,name,slug,contact_email,plan,max_products,max_users) VALUES (?,?,?,?,?,?,?)",
              (tid, s["store"], s["email"].split("@")[0], s["email"], s["plan"], limits["max_products"], limits["max_users"]))
    c.execute("INSERT INTO users (id,tenant_id,email,hashed_password,full_name) VALUES (?,?,?,?,?)",
              (uid, tid, s["email"], hash_password(s["pwd"]), s["name"]))
    c.execute("INSERT INTO sellers (id,user_id,tenant_id,email,store_name,rating,total_sales,total_products,total_orders) VALUES (?,?,?,?,?,?,?,?,?)",
              (sid, uid, tid, s["email"], s["store"], s["rating"], s["sales"], s["products"], s["orders"]))
    
    templates = PRODUCTS_BY_CAT.get(cat, PRODUCTS_BY_CAT["General"])
    pids = []
    product_map = {}
    
    # Create products
    for i, (pname, price, cost) in enumerate(templates):
        pid = f"{tid}-p{i+1:02d}"  # Use FULL tenant ID to avoid collisions
        sku = f"{cat[:3].upper()}-{i+1:03d}"
        normalized_sku = sku.lower().replace("-", "")
        inv = random.randint(15, 250)
        c.execute("INSERT INTO products (id,tenant_id,sku,normalized_sku,name,category,price,cost,currency,inventory_level,marketplace) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                  (pid, tid, sku, normalized_sku, pname, cat, price, cost, "USD", inv, "Amazon"))
        pids.append((pid, price))
        product_map[pid] = {"name": pname, "price": price, "cost": cost}
    
    # Sales records (60 days)
    for day in range(60):
        d = (datetime.now() - timedelta(days=day)).strftime("%Y-%m-%d")
        for _ in range(random.randint(2,6)):
            pid, price = random.choice(pids)
            qty = random.randint(1,8)
            rev = round(qty*price,2)
            try:
                c.execute("INSERT INTO sales_records (id,tenant_id,product_id,quantity,revenue,date,marketplace) VALUES (?,?,?,?,?,?,?)",
                          (generate_id(), tid, pid, qty, rev, d, "Amazon"))
            except sqlite3.IntegrityError:
                pass  # Skip constraint violations
    
    # Reviews with all required columns
    sents = ["positive"]*60 + ["neutral"]*25 + ["negative"]*15
    review_ids = []
    for _ in range(random.randint(50,80)):
        pid, _ = random.choice(pids)
        sent = random.choice(sents)
        r = {"positive":random.randint(4,5),"neutral":3,"negative":random.randint(1,2)}[sent]
        sc = {"positive":round(random.uniform(0.78,0.97),2),"neutral":round(random.uniform(0.6,0.78),2),"negative":round(random.uniform(0.75,0.95),2)}[sent]
        review_text = random.choice(REVIEWS[sent])
        review_id = generate_id()
        try:
            c.execute("INSERT INTO reviews (id,tenant_id,product_id,rating,text,review_text,sentiment,sentiment_label,sentiment_score,sentiment_confidence,source) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                      (review_id, tid, pid, r, review_text, review_text, sent, sent, sc, sc, "Amazon"))
            review_ids.append((review_id, pid, sent))
        except sqlite3.IntegrityError:
            pass
    
    # Price history for ALL products (with competitor_id explicitly set to None)
    for pid, price in pids:
        for day in range(30):
            ts = (datetime.now()-timedelta(days=day)).strftime("%Y-%m-%d %H:%M:%S")
            hp = round(price*(1+random.uniform(-0.05,0.05)),2)
            try:
                c.execute("INSERT INTO price_history (id,tenant_id,product_id,price,competitor_id,source,timestamp) VALUES (?,?,?,?,?,?,?)",
                          (generate_id(), tid, pid, hp, None, "internal", ts))
            except sqlite3.IntegrityError:
                pass
    
    # Competitor prices for ALL products
    for pid, price in pids:
        for comp_idx, comp in enumerate(["Competitor A","Competitor B","Competitor C"]):
            cp = round(price*(1+random.uniform(-0.15,0.15)),2)
            try:
                c.execute("INSERT INTO competitor_prices (id,tenant_id,product_id,competitor_name,competitor_id,price,source) VALUES (?,?,?,?,?,?,?)",
                          (generate_id(), tid, pid, comp, f"comp-{comp_idx+1:03d}", cp, "scraper"))
            except sqlite3.IntegrityError:
                pass
    
    # Pricing recommendations for first 5 products
    for pid, price in pids[:5]:
        rp = round(price*(1+random.uniform(-0.05,0.10)),2)
        exp_rev = round(random.uniform(3000, 8000), 2)
        exp_margin = round(random.uniform(25, 45), 2)
        try:
            c.execute("INSERT INTO pricing_recommendations (id,tenant_id,product_id,current_price,recommended_price,confidence,expected_revenue,expected_margin,reasoning,status) VALUES (?,?,?,?,?,?,?,?,?,?)",
                      (generate_id(), tid, pid, price, rp, round(random.uniform(0.75,0.95),2), exp_rev, exp_margin,
                       "Based on competitor analysis and market trends","pending"))
        except sqlite3.IntegrityError:
            pass
    
    # Alerts with all columns
    alert_data = [
        ("Low Stock Alert", "One of your products is running low", "Product inventory below threshold", "/inventory", "View Inventory", "critical"),
        ("Price Drop", "Competitor reduced price by 12%", "Competitor A lowered price on Wireless Mouse", "/pricing", "Adjust Price", "warning"),
        ("New Reviews", "2 new negative reviews received", "Recent negative feedback on shipping delays", "/sentiment", "View Reviews", "warning"),
        ("Sales Milestone", f"Congrats on {s['orders']} total orders!", f"You've reached {s['orders']} orders milestone", None, None, "info"),
    ]
    for title, msg, details, url, label, pri in random.sample(alert_data, 3):
        try:
            c.execute("INSERT INTO alerts (id,tenant_id,title,message,details,action_url,action_label,priority) VALUES (?,?,?,?,?,?,?,?)",
                      (generate_id(), tid, title, msg, details, url, label, pri))
        except sqlite3.IntegrityError:
            pass
    
    # Insights with details and metrics
    insight_data = [
        ("trend","Sales Trending Up",f"Sales up {random.randint(5,20)}% vs last month","Your sales have shown consistent growth over the past 30 days",'{"growth":"15%","period":"30d"}', "Increase inventory for top sellers"),
        ("opportunity","Pricing Opportunity","Some products priced below market average","Analysis shows 3 products could support 5-10% price increase",'{"products":3,"potential_increase":"5-10%"}', "Consider increasing prices 5-10%"),
        ("warning","Inventory Risk","Products approaching stockout","5 products have less than 2 weeks of inventory",'{"at_risk_products":5,"days_remaining":14}', "Reorder top products now"),
        ("trend","Top Category","Your best category is driving most revenue",f"{cat} category accounts for 65% of revenue",'{"category":"' + cat + '","percentage":65}', "Focus marketing on this category"),
    ]
    for itype, title, summary, details, metrics, rec in random.sample(insight_data, 3):
        try:
            c.execute("INSERT INTO insights (id,tenant_id,type,title,summary,details,metrics,recommendation) VALUES (?,?,?,?,?,?,?,?)",
                      (generate_id(), tid, itype, title, summary, details, metrics, rec))
        except sqlite3.IntegrityError:
            pass
    
    # Forecast data for ALL products
    for pid, price in pids:
        base = random.randint(20,55)
        for day in range(1,31):
            fd = (datetime.now()+timedelta(days=day)).strftime("%Y-%m-%d")
            pred = base+random.randint(-5,10)
            try:
                c.execute("INSERT INTO forecast_data (id,tenant_id,product_id,date,predicted_demand,confidence_lower,confidence_upper,confidence_level,model_version) VALUES (?,?,?,?,?,?,?,?,?)",
                          (generate_id(), tid, pid, fd, pred, int(pred*0.85), int(pred*1.15), 0.95, "v1.0"))
            except sqlite3.IntegrityError:
                pass
    
    # Inventory alerts for first 5 products
    for pid, price in pids[:5]:
        pname = product_map[pid]["name"]
        try:
            c.execute("INSERT INTO inventory_alerts (id,tenant_id,product_id,product_name,priority,title,message,recommendation,impact,actionable) VALUES (?,?,?,?,?,?,?,?,?,?)",
                      (generate_id(), tid, pid, pname, "warning","Low Stock Warning",
                       f"{pname} inventory is low","Order more stock soon",
                       f"Potential revenue loss: ${random.randint(500,5000)}", True))
        except sqlite3.IntegrityError:
            pass
    
    # Promotions with product_ids JSON
    product_ids_json = json.dumps([p[0] for p in pids[:3]])
    try:
        c.execute("INSERT INTO promotions (id,tenant_id,name,discount,start_date,end_date,status,sales_lift,revenue,roi,units_sold,product_ids) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                  (generate_id(), tid, f"{cat} Sale", round(random.uniform(10,20),1),
                   (datetime.now()-timedelta(days=5)).strftime("%Y-%m-%d"),
                   (datetime.now()+timedelta(days=25)).strftime("%Y-%m-%d"),
                   "active", round(random.uniform(15,35),1),
                   round(random.uniform(5000,20000),2),
                   round(random.uniform(150,250),1), random.randint(100,500), product_ids_json))
    except sqlite3.IntegrityError:
        pass
    
    # Sentiment themes for ALL products (not just first one)
    for pid, price in pids:
        themes = [("Product Quality","positive",random.randint(40,80)),
                  ("Shipping Speed","positive",random.randint(30,60)),
                  ("Value for Money","neutral",random.randint(20,40)),
                  ("Durability","negative",random.randint(10,25))]
        total = sum(c2 for _,_,c2 in themes)
        for theme, sent, cnt in themes:
            # Get sample review IDs for this sentiment and product
            sample_ids = [rid for rid, rpid, rsent in review_ids if rsent == sent and rpid == pid][:3]
            sample_json = json.dumps(sample_ids) if sample_ids else json.dumps([])
            try:
                c.execute("INSERT INTO sentiment_themes (id,tenant_id,product_id,theme,sentiment,count,percentage,sample_reviews) VALUES (?,?,?,?,?,?,?,?)",
                          (generate_id(), tid, pid, theme, sent, cnt, round(cnt/total*100,1), sample_json))
            except sqlite3.IntegrityError:
                pass
    
    # Complaints - distribute across multiple products
    complaint_categories = [
        ("Shipping Delay", "high", "Product arrived later than expected"),
        ("Product Defect", "high", "Item was damaged or defective"),
        ("Wrong Item", "medium", "Received incorrect product"),
        ("Poor Packaging", "low", "Packaging was insufficient"),
    ]
    
    # Group negative reviews by product
    neg_reviews_by_product = {}
    for rid, rpid, rsent in review_ids:
        if rsent == "negative":
            neg_reviews_by_product.setdefault(rpid, []).append(rid)
    
    # Insert complaints for first 3 products
    for pid, price in pids[:3]:
        for category, severity, description in complaint_categories[:2]:
            review_id = neg_reviews_by_product.get(pid, [None])[0]
            try:
                c.execute("INSERT INTO complaints (id,tenant_id,product_id,review_id,category,severity,description,frequency) VALUES (?,?,?,?,?,?,?,?)",
                          (generate_id(), tid, pid, review_id, category, severity, description, random.randint(5,25)))
            except sqlite3.IntegrityError:
                pass
    
    # Query history with enriched results JSON
    sample_queries = [
        ("What are my top selling products this month?", "quick", 8),
        ("Show me products with declining sales", "quick", 12),
        ("Analyze sentiment trends for Electronics category", "deep", 25),
    ]
    for query_text, mode, exec_time in sample_queries[:2]:
        results_json = json.dumps({
            "summary": f"Analysis of your {cat} store shows strong performance this month.",
            "insights": [
                {
                    "type": "finding",
                    "title": "Top Performer",
                    "description": f"Your best product drove approximately 30% of total revenue."
                }
            ],
            "data": {
                "products": [
                    {
                        "name": templates[0][0],
                        "revenue": round(templates[0][1] * 45, 2),
                        "units": 45,
                        "growth": round(random.uniform(5, 25), 1)
                    }
                ]
            },
            "visualizations": [{"type": "bar", "data": []}],
            "actionItems": [
                {
                    "priority": "high",
                    "action": f"Reorder {templates[0][0]}",
                    "reason": "Inventory running low based on current sales velocity"
                }
            ]
        })
        try:
            c.execute("INSERT INTO query_history (id,tenant_id,user_id,query_text,query_mode,status,progress,results,execution_time) VALUES (?,?,?,?,?,?,?,?,?)",
                      (generate_id(), tid, uid, query_text, mode, "completed", 100, results_json, exec_time))
        except sqlite3.IntegrityError:
            pass
    
    # User preferences with correct JSON structure
    prefs_json = json.dumps({
        "notifications": {"email": True, "push": False, "alerts": True},
        "display": {"theme": "light", "language": "en", "timezone": "America/New_York"},
        "dataRefresh": {"interval": 300, "autoRefresh": True}
    })
    try:
        c.execute("INSERT INTO user_preferences (id,user_id,tenant_id,preferences) VALUES (?,?,?,?)",
                  (generate_id(), uid, tid, prefs_json))
    except sqlite3.IntegrityError:
        pass
    
    conn.commit()
    print(f"  ✅ {s['store']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create and seed the seller database")
    parser.add_argument("--dry-run", action="store_true", help="Print what would be seeded without writing to DB")
    parser.add_argument("--reset", action="store_true", help="Drop all tables and recreate from scratch")
    parser.add_argument("-y", "--yes", action="store_true", help="Skip confirmation prompts")
    args = parser.parse_args()
    
    # Validate flag combination
    if args.dry_run and args.reset:
        print("❌ Error: --dry-run and --reset cannot be used together")
        sys.exit(1)
    
    conn = None
    try:
        if args.dry_run:
            print("🔍 DRY RUN MODE - No database changes will be made")
            print(f"\n👥 Would add {len(MOCK_SELLERS)} sellers with mock data...")
            for seller in MOCK_SELLERS:
                seed_seller(None, seller, dry_run=True)
            print("\n🔍 Dry run complete - no data written")
            sys.exit(0)
        
        # Confirmation prompt for --reset
        if args.reset and not args.yes:
            print("⚠️  WARNING: --reset will DELETE ALL DATA in the database!")
            print(f"   Database: {DB_PATH}")
            response = input("   Are you sure you want to continue? (yes/no): ").strip().lower()
            if response not in ["yes", "y"]:
                print("❌ Reset cancelled")
                sys.exit(0)
        
        print("🚀 Creating Seller Database...")
        conn = sqlite3.connect(DB_PATH)
        
        if args.reset:
            clear_database(conn)
        else:
            create_all_tables(conn)
        
        print(f"\n👥 Adding {len(MOCK_SELLERS)} sellers with mock data...")
        for seller in MOCK_SELLERS:
            seed_seller(conn, seller, dry_run=False)
        
        if not args.dry_run:
            cursor = conn.cursor()
            print("\n📊 Final Count:")
            for table in ["tenants","users","sellers","products","sales_records","reviews",
                          "alerts","insights","competitor_prices","pricing_recommendations",
                          "promotions","forecast_data","inventory_alerts","query_history",
                          "sentiment_themes","complaints","user_preferences","price_history"]:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                print(f"  {table}: {cursor.fetchone()[0]} rows")
            
            print(f"\n✅ Database ready: {DB_PATH}")
            print("\n🔑 Test logins:")
            
            # Show first 3 sellers
            for s in MOCK_SELLERS[:3]:
                print(f"  {s['email']} / {s['pwd']}")
            
            # Highlight demo account
            demo_account = next((s for s in MOCK_SELLERS if s['email'] == 'demo@example.com'), None)
            if demo_account:
                print(f"\n  🎯 Demo account: {demo_account['email']} / {demo_account['pwd']}")
            
            # Show count of remaining
            remaining = len(MOCK_SELLERS) - 3
            if remaining > 0:
                print(f"\n  ... and {remaining} more sellers")
        else:
            print("\n🔍 Dry run complete - no data written")
        
        sys.exit(0)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
        
    finally:
        if conn:
            conn.close()
