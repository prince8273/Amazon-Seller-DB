"""
Enhanced Data Seeding Script
Generates comprehensive data with trends, conversion rates, and insights
"""
import sqlite3
import random
from datetime import datetime, timedelta
from uuid import uuid4

# Configuration
TENANT_ID = "tenant-001"
EMAIL = "princesingh29757@gmail.com"

# Product categories with realistic pricing
PRODUCT_CATEGORIES = {
    "Electronics": {
        "products": [
            {"name": "Wireless Mouse", "sku": "ELE-001", "base_price": 29.99, "cost": 15.00},
            {"name": "Mechanical Keyboard", "sku": "ELE-002", "base_price": 89.99, "cost": 45.00},
            {"name": "USB-C Hub", "sku": "ELE-003", "base_price": 45.99, "cost": 22.00},
            {"name": "Laptop Stand", "sku": "ELE-004", "base_price": 39.99, "cost": 18.00},
            {"name": "Webcam 1080p", "sku": "ELE-005", "base_price": 59.99, "cost": 30.00},
            {"name": "Bluetooth Speaker", "sku": "ELE-006", "base_price": 49.99, "cost": 25.00},
            {"name": "Phone Charger 65W", "sku": "ELE-007", "base_price": 34.99, "cost": 17.00},
            {"name": "HDMI Cable 4K", "sku": "ELE-008", "base_price": 19.99, "cost": 8.00},
            {"name": "Wireless Earbuds", "sku": "ELE-009", "base_price": 79.99, "cost": 40.00},
            {"name": "Power Bank 20000mAh", "sku": "ELE-010", "base_price": 44.99, "cost": 22.00},
        ]
    }
}

def connect_db():
    return sqlite3.connect('seller_database.db')

def generate_time_series_data(start_date, days, base_value, trend=0.02, seasonality=True):
    """Generate realistic time series with trend and seasonality"""
    data = []
    for i in range(days):
        date = start_date + timedelta(days=i)
        
        # Trend component
        trend_value = base_value * (1 + trend * i / days)
        
        # Seasonal component (weekly pattern)
        if seasonality:
            day_of_week = date.weekday()
            seasonal_factor = 1.0
            if day_of_week in [5, 6]:  # Weekend boost
                seasonal_factor = 1.3
            elif day_of_week in [0, 1]:  # Monday/Tuesday dip
                seasonal_factor = 0.8
        else:
            seasonal_factor = 1.0
        
        # Random noise
        noise = random.uniform(0.8, 1.2)
        
        value = trend_value * seasonal_factor * noise
        data.append((date, max(0, int(value))))
    
    return data

def seed_products(conn):
    """Seed products with enhanced attributes"""
    cursor = conn.cursor()
    products = []
    
    for category, cat_data in PRODUCT_CATEGORIES.items():
        for prod in cat_data["products"]:
            product_id = f"prod-{prod['sku']}"
            products.append(product_id)
            
            cursor.execute("""
                INSERT OR REPLACE INTO products 
                (id, tenant_id, sku, normalized_sku, name, category, price, cost, currency, inventory_level, marketplace)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                product_id, TENANT_ID, prod['sku'], prod['sku'].lower(),
                prod['name'], category, prod['base_price'], prod['cost'], 
                "USD", random.randint(50, 500), "Amazon"
            ))
    
    conn.commit()
    print(f"✓ Seeded {len(products)} products")
    return products

def seed_sales_with_trends(conn, products, days=180):
    """Seed sales data with realistic trends and patterns"""
    cursor = conn.cursor()
    start_date = datetime.now() - timedelta(days=days)
    total_sales = 0
    
    for product_id in products:
        # Each product has different base sales volume
        base_daily_sales = random.randint(3, 15)
        
        # Generate time series for this product
        sales_data = generate_time_series_data(
            start_date, days, base_daily_sales, 
            trend=random.uniform(-0.1, 0.3),  # Some products grow, some decline
            seasonality=True
        )
        
        # Get product price
        cursor.execute("SELECT price FROM products WHERE id = ?", (product_id,))
        price = cursor.fetchone()[0]
        
        for date, quantity in sales_data:
            if quantity > 0:
                revenue = quantity * price * random.uniform(0.95, 1.0)  # Some discounts
                
                cursor.execute("""
                    INSERT OR REPLACE INTO sales_records 
                    (id, tenant_id, product_id, quantity, revenue, date, marketplace)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    f"sale-{uuid4().hex[:12]}", TENANT_ID, product_id,
                    quantity, revenue, date.date(), "Amazon"
                ))
                total_sales += quantity
    
    conn.commit()
    print(f"✓ Seeded {total_sales} sales records across {days} days")

def seed_reviews_with_sentiment(conn, products):
    """Seed reviews with realistic sentiment distribution"""
    cursor = conn.cursor()
    sentiments = ["positive", "neutral", "negative"]
    sentiment_weights = [0.70, 0.20, 0.10]  # 70% positive, 20% neutral, 10% negative
    
    review_templates = {
        "positive": [
            "Excellent product! Highly recommend.",
            "Great quality for the price. Very satisfied.",
            "Works perfectly. Fast shipping too!",
            "Love it! Exactly what I needed.",
            "Amazing product. Will buy again.",
            "Best purchase I've made this year!",
            "Exceeded my expectations. 5 stars!",
            "Perfect! No complaints at all.",
        ],
        "neutral": [
            "It's okay. Does the job.",
            "Average product. Nothing special.",
            "Works as described.",
            "Decent for the price.",
            "Not bad, not great.",
            "It's fine. Met my basic needs.",
        ],
        "negative": [
            "Disappointed. Not as advertised.",
            "Poor quality. Broke after a week.",
            "Waste of money. Don't buy.",
            "Terrible product. Returning it.",
            "Not worth the price at all.",
        ]
    }
    
    total_reviews = 0
    for product_id in products:
        # Number of reviews per product varies
        num_reviews = random.randint(20, 80)
        
        for _ in range(num_reviews):
            sentiment = random.choices(sentiments, weights=sentiment_weights)[0]
            rating = {
                "positive": random.randint(4, 5),
                "neutral": 3,
                "negative": random.randint(1, 2)
            }[sentiment]
            
            sentiment_score = {
                "positive": random.uniform(0.6, 1.0),
                "neutral": random.uniform(0.3, 0.6),
                "negative": random.uniform(0.0, 0.3)
            }[sentiment]
            
            review_text = random.choice(review_templates[sentiment])
            
            cursor.execute("""
                INSERT OR REPLACE INTO reviews 
                (id, tenant_id, product_id, rating, text, sentiment, sentiment_score, is_spam)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                f"review-{uuid4().hex[:12]}", TENANT_ID, product_id,
                rating, review_text, sentiment, sentiment_score, False
            ))
            total_reviews += 1
    
    conn.commit()
    print(f"✓ Seeded {total_reviews} reviews with sentiment analysis")

def seed_pricing_recommendations(conn, products):
    """Seed AI-powered pricing recommendations"""
    cursor = conn.cursor()
    
    for product_id in products:
        cursor.execute("SELECT price, cost FROM products WHERE id = ?", (product_id,))
        current_price, cost = cursor.fetchone()
        
        # Generate recommendation based on market analysis
        strategies = [
            ("Increase price - High demand detected", random.uniform(1.05, 1.15)),
            ("Decrease price - Boost sales volume", random.uniform(0.90, 0.95)),
            ("Maintain price - Optimal performance", 1.0),
            ("Competitive pricing - Match market", random.uniform(0.95, 1.05)),
        ]
        
        reason, multiplier = random.choice(strategies)
        recommended_price = round(current_price * multiplier, 2)
        confidence = random.uniform(0.75, 0.95)
        
        cursor.execute("""
            INSERT OR REPLACE INTO pricing_recommendations 
            (id, tenant_id, product_id, current_price, recommended_price, reasoning, confidence, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            f"price-rec-{uuid4().hex[:8]}", TENANT_ID, product_id,
            current_price, recommended_price, reason, confidence, datetime.now()
        ))
    
    conn.commit()
    print(f"✓ Seeded {len(products)} pricing recommendations")

def seed_forecast_data(conn, products, days_ahead=90):
    """Seed demand forecast data"""
    cursor = conn.cursor()
    start_date = datetime.now()
    total_forecasts = 0
    
    for product_id in products:
        # Base forecast on historical average
        base_forecast = random.randint(5, 20)
        
        forecast_data = generate_time_series_data(
            start_date, days_ahead, base_forecast,
            trend=random.uniform(0.0, 0.2),
            seasonality=True
        )
        
        for date, predicted_qty in forecast_data:
            # Add confidence intervals
            lower_bound = int(predicted_qty * 0.8)
            upper_bound = int(predicted_qty * 1.2)
            
            cursor.execute("""
                INSERT OR REPLACE INTO forecast_data 
                (id, tenant_id, product_id, date, predicted_demand, 
                 confidence_lower, confidence_upper, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                f"forecast-{uuid4().hex[:12]}", TENANT_ID, product_id,
                date.date(), predicted_qty, lower_bound, upper_bound, datetime.now()
            ))
            total_forecasts += 1
    
    conn.commit()
    print(f"✓ Seeded {total_forecasts} forecast predictions")

def seed_conversion_metrics(conn, products, days=180):
    """Seed conversion rate and traffic data"""
    cursor = conn.cursor()
    start_date = datetime.now() - timedelta(days=days)
    
    total_metrics = 0
    
    for product_id in products:
        # Generate daily traffic and conversion data
        base_views = random.randint(100, 500)
        base_conversion = random.uniform(0.02, 0.08)  # 2-8% conversion rate
        
        traffic_data = generate_time_series_data(
            start_date, days, base_views, trend=0.1, seasonality=True
        )
        
        for date, views in traffic_data:
            # Calculate conversions based on views
            conversion_rate = base_conversion * random.uniform(0.8, 1.2)
            clicks = int(views * random.uniform(0.3, 0.5))  # 30-50% click-through
            add_to_cart = int(clicks * random.uniform(0.15, 0.25))  # 15-25% add to cart
            purchases = int(add_to_cart * conversion_rate * 10)  # Final conversion
            
            cursor.execute("""
                INSERT OR REPLACE INTO conversion_metrics 
                (id, tenant_id, product_id, date, page_views, clicks, add_to_cart, 
                 purchases, conversion_rate, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                f"conv-{uuid4().hex[:12]}", TENANT_ID, product_id, date.date(),
                views, clicks, add_to_cart, purchases, conversion_rate, datetime.now()
            ))
            total_metrics += 1
    
    conn.commit()
    print(f"✓ Seeded {total_metrics} conversion metrics")

def seed_competitor_data(conn, products):
    """Seed competitor pricing and performance data"""
    cursor = conn.cursor()
    
    for product_id in products:
        cursor.execute("SELECT price, name FROM products WHERE id = ?", (product_id,))
        our_price, product_name = cursor.fetchone()
        
        # Generate 3-5 competitors per product
        num_competitors = random.randint(3, 5)
        
        for i in range(num_competitors):
            competitor_price = our_price * random.uniform(0.85, 1.15)
            competitor_rating = random.uniform(3.5, 4.8)
            competitor_reviews = random.randint(50, 500)
            
            cursor.execute("""
                INSERT OR REPLACE INTO competitor_data 
                (id, tenant_id, product_id, competitor_name, competitor_price, 
                 competitor_rating, competitor_review_count, price_difference, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                f"comp-{uuid4().hex[:12]}", TENANT_ID, product_id,
                f"Competitor {chr(65+i)}", competitor_price, competitor_rating,
                competitor_reviews, our_price - competitor_price, datetime.now()
            ))
    
    conn.commit()
    print(f"✓ Seeded competitor data for {len(products)} products")
def seed_inventory_trends(conn, products, days=90):
    """Seed inventory level trends and alerts"""
    cursor = conn.cursor()
    start_date = datetime.now() - timedelta(days=days)
    
    for product_id in products:
        cursor.execute("SELECT inventory_level FROM products WHERE id = ?", (product_id,))
        current_inventory = cursor.fetchone()[0]
        
        # Generate inventory history
        base_inventory = current_inventory + random.randint(50, 200)
        
        for i in range(days):
            date = start_date + timedelta(days=i)
            # Simulate inventory depletion and restocking
            daily_sold = random.randint(1, 8)
            restock = random.randint(0, 100) if random.random() < 0.1 else 0  # 10% chance of restock
            
            inventory_level = max(0, base_inventory - (daily_sold * i) + restock)
            
            # Create alerts for low inventory
            alert_level = "normal"
            if inventory_level < 20:
                alert_level = "critical"
            elif inventory_level < 50:
                alert_level = "low"
            
            cursor.execute("""
                INSERT OR REPLACE INTO inventory_history 
                (id, tenant_id, product_id, date, inventory_level, units_sold, 
                 units_restocked, alert_level, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                f"inv-{uuid4().hex[:12]}", TENANT_ID, product_id, date.date(),
                inventory_level, daily_sold, restock, alert_level, datetime.now()
            ))
    
    conn.commit()
    print(f"✓ Seeded inventory trends for {days} days")

def seed_customer_insights(conn, products):
    """Seed customer behavior and demographic data"""
    cursor = conn.cursor()
    
    age_groups = ["18-24", "25-34", "35-44", "45-54", "55-64", "65+"]
    locations = ["US-CA", "US-NY", "US-TX", "US-FL", "CA-ON", "UK-LN", "DE-BE"]
    devices = ["Mobile", "Desktop", "Tablet"]
    
    for product_id in products:
        # Generate customer segments for each product
        for age_group in age_groups:
            for location in locations[:3]:  # Top 3 locations per product
                purchase_count = random.randint(5, 50)
                avg_order_value = random.uniform(30, 150)
                return_rate = random.uniform(0.02, 0.08)
                
                cursor.execute("""
                    INSERT OR REPLACE INTO customer_segments 
                    (id, tenant_id, product_id, age_group, location, device_type,
                     purchase_count, avg_order_value, return_rate, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    f"cust-{uuid4().hex[:12]}", TENANT_ID, product_id, age_group,
                    location, random.choice(devices), purchase_count, 
                    avg_order_value, return_rate, datetime.now()
                ))
    
    conn.commit()
    print(f"✓ Seeded customer insights data")

def seed_marketing_performance(conn, products, days=60):
    """Seed marketing campaign and ad performance data"""
    cursor = conn.cursor()
    start_date = datetime.now() - timedelta(days=days)
    
    campaigns = [
        {"name": "Google Ads - Electronics", "type": "PPC", "budget": 1000},
        {"name": "Facebook Ads - Retargeting", "type": "Social", "budget": 500},
        {"name": "Amazon PPC - Sponsored Products", "type": "Amazon", "budget": 800},
        {"name": "Email Marketing - Newsletter", "type": "Email", "budget": 200},
    ]
    
    for campaign in campaigns:
        for i in range(days):
            date = start_date + timedelta(days=i)
            
            # Generate daily performance metrics
            impressions = random.randint(1000, 5000)
            clicks = int(impressions * random.uniform(0.02, 0.08))  # 2-8% CTR
            conversions = int(clicks * random.uniform(0.05, 0.15))  # 5-15% conversion
            spend = random.uniform(20, campaign["budget"] / 30)  # Daily spend
            revenue = conversions * random.uniform(40, 100)  # Revenue per conversion
            
            cursor.execute("""
                INSERT OR REPLACE INTO marketing_performance 
                (id, tenant_id, campaign_name, campaign_type, date, impressions,
                 clicks, conversions, spend, revenue, ctr, conversion_rate, roas, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                f"mkt-{uuid4().hex[:12]}", TENANT_ID, campaign["name"], 
                campaign["type"], date.date(), impressions, clicks, conversions,
                spend, revenue, clicks/impressions if impressions > 0 else 0,
                conversions/clicks if clicks > 0 else 0,
                revenue/spend if spend > 0 else 0, datetime.now()
            ))
    
    conn.commit()
    print(f"✓ Seeded marketing performance data for {days} days")
def seed_seasonal_trends(conn, products):
    """Seed seasonal performance and trend data"""
    cursor = conn.cursor()
    
    seasons = [
        {"name": "Q1 Winter", "months": [1, 2, 3], "multiplier": 0.8},
        {"name": "Q2 Spring", "months": [4, 5, 6], "multiplier": 1.1},
        {"name": "Q3 Summer", "months": [7, 8, 9], "multiplier": 0.9},
        {"name": "Q4 Holiday", "months": [10, 11, 12], "multiplier": 1.4},
    ]
    
    for product_id in products:
        cursor.execute("SELECT price FROM products WHERE id = ?", (product_id,))
        base_price = cursor.fetchone()[0]
        
        for season in seasons:
            avg_sales = int(100 * season["multiplier"])
            avg_revenue = avg_sales * base_price * season["multiplier"]
            conversion_rate = random.uniform(0.03, 0.09) * season["multiplier"]
            
            cursor.execute("""
                INSERT OR REPLACE INTO seasonal_trends 
                (id, tenant_id, product_id, season_name, avg_monthly_sales,
                 avg_monthly_revenue, seasonal_conversion_rate, trend_direction, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                f"season-{uuid4().hex[:12]}", TENANT_ID, product_id, season["name"],
                avg_sales, avg_revenue, conversion_rate,
                "up" if season["multiplier"] > 1.0 else "down", datetime.now()
            ))
    
    conn.commit()
    print(f"✓ Seeded seasonal trends data")

def seed_profit_analysis(conn, products, days=90):
    """Seed detailed profit and margin analysis"""
    cursor = conn.cursor()
    start_date = datetime.now() - timedelta(days=days)
    
    for product_id in products:
        cursor.execute("SELECT price, cost FROM products WHERE id = ?", (product_id,))
        price, cost = cursor.fetchone()
        
        for i in range(0, days, 7):  # Weekly data
            date = start_date + timedelta(days=i)
            
            # Weekly metrics
            units_sold = random.randint(10, 50)
            gross_revenue = units_sold * price
            cogs = units_sold * cost
            
            # Additional costs
            amazon_fees = gross_revenue * 0.15  # 15% Amazon fees
            shipping_cost = units_sold * random.uniform(2, 5)
            advertising_cost = gross_revenue * random.uniform(0.05, 0.15)
            
            net_profit = gross_revenue - cogs - amazon_fees - shipping_cost - advertising_cost
            profit_margin = (net_profit / gross_revenue) * 100 if gross_revenue > 0 else 0
            
            cursor.execute("""
                INSERT OR REPLACE INTO profit_analysis 
                (id, tenant_id, product_id, week_ending, units_sold, gross_revenue,
                 cogs, amazon_fees, shipping_cost, advertising_cost, net_profit, 
                 profit_margin, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                f"profit-{uuid4().hex[:12]}", TENANT_ID, product_id, date.date(),
                units_sold, gross_revenue, cogs, amazon_fees, shipping_cost,
                advertising_cost, net_profit, profit_margin, datetime.now()
            ))
    
    conn.commit()
    print(f"✓ Seeded profit analysis for {days//7} weeks")

def create_missing_tables(conn):
    """Create additional tables for enhanced analytics"""
    cursor = conn.cursor()
    
    tables = [
        """CREATE TABLE IF NOT EXISTS conversion_metrics (
            id TEXT PRIMARY KEY,
            tenant_id TEXT NOT NULL,
            product_id TEXT NOT NULL,
            date DATE NOT NULL,
            page_views INTEGER DEFAULT 0,
            clicks INTEGER DEFAULT 0,
            add_to_cart INTEGER DEFAULT 0,
            purchases INTEGER DEFAULT 0,
            conversion_rate REAL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""",
        
        """CREATE TABLE IF NOT EXISTS competitor_data (
            id TEXT PRIMARY KEY,
            tenant_id TEXT NOT NULL,
            product_id TEXT NOT NULL,
            competitor_name TEXT NOT NULL,
            competitor_price REAL NOT NULL,
            competitor_rating REAL DEFAULT 0,
            competitor_review_count INTEGER DEFAULT 0,
            price_difference REAL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""",
        
        """CREATE TABLE IF NOT EXISTS inventory_history (
            id TEXT PRIMARY KEY,
            tenant_id TEXT NOT NULL,
            product_id TEXT NOT NULL,
            date DATE NOT NULL,
            inventory_level INTEGER DEFAULT 0,
            units_sold INTEGER DEFAULT 0,
            units_restocked INTEGER DEFAULT 0,
            alert_level TEXT DEFAULT 'normal',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""",
        
        """CREATE TABLE IF NOT EXISTS customer_segments (
            id TEXT PRIMARY KEY,
            tenant_id TEXT NOT NULL,
            product_id TEXT NOT NULL,
            age_group TEXT NOT NULL,
            location TEXT NOT NULL,
            device_type TEXT NOT NULL,
            purchase_count INTEGER DEFAULT 0,
            avg_order_value REAL DEFAULT 0,
            return_rate REAL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""",
        
        """CREATE TABLE IF NOT EXISTS marketing_performance (
            id TEXT PRIMARY KEY,
            tenant_id TEXT NOT NULL,
            campaign_name TEXT NOT NULL,
            campaign_type TEXT NOT NULL,
            date DATE NOT NULL,
            impressions INTEGER DEFAULT 0,
            clicks INTEGER DEFAULT 0,
            conversions INTEGER DEFAULT 0,
            spend REAL DEFAULT 0,
            revenue REAL DEFAULT 0,
            ctr REAL DEFAULT 0,
            conversion_rate REAL DEFAULT 0,
            roas REAL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""",
        
        """CREATE TABLE IF NOT EXISTS seasonal_trends (
            id TEXT PRIMARY KEY,
            tenant_id TEXT NOT NULL,
            product_id TEXT NOT NULL,
            season_name TEXT NOT NULL,
            avg_monthly_sales INTEGER DEFAULT 0,
            avg_monthly_revenue REAL DEFAULT 0,
            seasonal_conversion_rate REAL DEFAULT 0,
            trend_direction TEXT DEFAULT 'stable',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""",
        
        """CREATE TABLE IF NOT EXISTS profit_analysis (
            id TEXT PRIMARY KEY,
            tenant_id TEXT NOT NULL,
            product_id TEXT NOT NULL,
            week_ending DATE NOT NULL,
            units_sold INTEGER DEFAULT 0,
            gross_revenue REAL DEFAULT 0,
            cogs REAL DEFAULT 0,
            amazon_fees REAL DEFAULT 0,
            shipping_cost REAL DEFAULT 0,
            advertising_cost REAL DEFAULT 0,
            net_profit REAL DEFAULT 0,
            profit_margin REAL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )"""
    ]
    
    for table_sql in tables:
        cursor.execute(table_sql)
    
    conn.commit()
    print("✓ Created additional analytics tables")

def main():
    """Main seeding function"""
    print("🌱 Starting Enhanced Data Seeding...")
    print(f"Target Tenant: {TENANT_ID}")
    print(f"Target Email: {EMAIL}")
    
    conn = connect_db()
    
    try:
        # Create additional tables
        create_missing_tables(conn)
        
        # Seed all data
        products = seed_products(conn)
        seed_sales_with_trends(conn, products, days=180)
        seed_reviews_with_sentiment(conn, products)
        seed_pricing_recommendations(conn, products)
        seed_forecast_data(conn, products, days_ahead=90)
        seed_conversion_metrics(conn, products, days=180)
        seed_competitor_data(conn, products)
        seed_inventory_trends(conn, products, days=90)
        seed_customer_insights(conn, products)
        seed_marketing_performance(conn, products, days=60)
        seed_seasonal_trends(conn, products)
        seed_profit_analysis(conn, products, days=90)
        
        print("\n🎉 Enhanced Data Seeding Complete!")
        print("\n📊 Data Summary:")
        print("- Products with detailed attributes")
        print("- 180 days of sales trends")
        print("- Comprehensive review sentiment analysis")
        print("- AI-powered pricing recommendations")
        print("- 90-day demand forecasts")
        print("- Conversion rate tracking")
        print("- Competitor analysis")
        print("- Inventory trend monitoring")
        print("- Customer demographic insights")
        print("- Marketing campaign performance")
        print("- Seasonal trend analysis")
        print("- Detailed profit & margin analysis")
        
    except Exception as e:
        print(f"❌ Error during seeding: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    main()