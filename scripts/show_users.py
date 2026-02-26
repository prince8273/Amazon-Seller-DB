import sqlite3
from tabulate import tabulate

DB_PATH = "seller_database.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

print("\n" + "="*120)
print("🔐 COMPLETE USER LOGIN CREDENTIALS")
print("="*120 + "\n")

# Get all users with their details
query = """
SELECT 
    s.store_name,
    u.email,
    'password123' as password,
    t.plan,
    t.max_products,
    t.max_users,
    s.rating,
    s.total_sales,
    s.total_products,
    s.total_orders
FROM sellers s
JOIN users u ON s.user_id = u.id
JOIN tenants t ON s.tenant_id = t.id
ORDER BY 
    CASE t.plan 
        WHEN 'enterprise' THEN 1
        WHEN 'pro' THEN 2
        WHEN 'basic' THEN 3
    END,
    s.store_name;
"""

cursor.execute(query)
results = cursor.fetchall()

headers = ["Store Name", "Email", "Password", "Plan", "Max Products", "Max Users", "Rating", "Total Sales", "Products", "Orders"]

print(tabulate(results, headers=headers, tablefmt="grid"))

print("\n" + "="*120)
print("📊 SUMMARY")
print("="*120)

# Count by plan
cursor.execute("SELECT plan, COUNT(*) FROM tenants GROUP BY plan ORDER BY plan")
plan_counts = cursor.fetchall()

print("\n📋 Sellers by Plan:")
for plan, count in plan_counts:
    print(f"  • {plan.upper()}: {count} sellers")

# Total stats
cursor.execute("SELECT COUNT(*) FROM products")
total_products = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM sales_records")
total_sales = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM reviews")
total_reviews = cursor.fetchone()[0]

print(f"\n📈 Database Statistics:")
print(f"  • Total Products: {total_products}")
print(f"  • Total Sales Records: {total_sales}")
print(f"  • Total Reviews: {total_reviews}")

print("\n" + "="*120)
print("🎯 QUICK LOGIN EXAMPLES")
print("="*120 + "\n")

print("Enterprise Account:")
cursor.execute("SELECT u.email FROM users u JOIN tenants t ON u.tenant_id = t.id WHERE t.plan = 'enterprise' LIMIT 1")
enterprise_email = cursor.fetchone()[0]
print(f"  Email: {enterprise_email}")
print(f"  Password: password123")
print(f"  Limits: Unlimited products & users\n")

print("Pro Account:")
cursor.execute("SELECT u.email FROM users u JOIN tenants t ON u.tenant_id = t.id WHERE t.plan = 'pro' LIMIT 1")
pro_email = cursor.fetchone()[0]
print(f"  Email: {pro_email}")
print(f"  Password: password123")
print(f"  Limits: 1000 products, 10 users\n")

print("Basic Account:")
cursor.execute("SELECT u.email FROM users u JOIN tenants t ON u.tenant_id = t.id WHERE t.plan = 'basic' LIMIT 1")
basic_email = cursor.fetchone()[0]
print(f"  Email: {basic_email}")
print(f"  Password: password123")
print(f"  Limits: 100 products, 2 users\n")

print("Demo Account:")
print(f"  Email: demo@example.com")
print(f"  Password: demo123")
print(f"  Limits: 100 products, 2 users\n")

print("="*120)
print("📍 Database Location: seller_database.db")
print("="*120 + "\n")

conn.close()
