import sqlite3

DB_PATH = "seller_database.db"

def verify_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("=" * 60)
    print("DATABASE VERIFICATION FOR QUERY INTELLIGENCE FEATURE")
    print("=" * 60)
    
    # Check tenants
    cursor.execute("SELECT COUNT(*) FROM tenants")
    tenant_count = cursor.fetchone()[0]
    print(f"\n✅ Tenants: {tenant_count} rows")
    
    cursor.execute("SELECT id, name, plan FROM tenants LIMIT 5")
    print("\nSample Tenants:")
    for row in cursor.fetchall():
        print(f"  - {row[0][:8]}... | {row[1]} | Plan: {row[2]}")
    
    # Check users
    cursor.execute("SELECT COUNT(*) FROM users")
    user_count = cursor.fetchone()[0]
    print(f"\n✅ Users: {user_count} rows")
    
    # Check products (CRITICAL)
    cursor.execute("SELECT COUNT(*) FROM products")
    product_count = cursor.fetchone()[0]
    print(f"\n⭐ Products: {product_count} rows (CRITICAL)")
    
    cursor.execute("SELECT tenant_id, COUNT(*) as count FROM products GROUP BY tenant_id LIMIT 5")
    print("\nProducts per Tenant:")
    for row in cursor.fetchall():
        print(f"  - Tenant {row[0][:8]}...: {row[1]} products")
    
    # Check sales_records (CRITICAL)
    cursor.execute("SELECT COUNT(*) FROM sales_records")
    sales_count = cursor.fetchone()[0]
    print(f"\n⭐ Sales Records: {sales_count} rows (CRITICAL)")
    
    cursor.execute("SELECT tenant_id, COUNT(*) as count FROM sales_records GROUP BY tenant_id LIMIT 5")
    print("\nSales per Tenant:")
    for row in cursor.fetchall():
        print(f"  - Tenant {row[0][:8]}...: {row[1]} sales")
    
    # Check reviews (CRITICAL)
    cursor.execute("SELECT COUNT(*) FROM reviews")
    review_count = cursor.fetchone()[0]
    print(f"\n⭐ Reviews: {review_count} rows (CRITICAL)")
    
    cursor.execute("SELECT tenant_id, COUNT(*) as count FROM reviews GROUP BY tenant_id LIMIT 5")
    print("\nReviews per Tenant:")
    for row in cursor.fetchall():
        print(f"  - Tenant {row[0][:8]}...: {row[1]} reviews")
    
    # Check sentiment distribution
    cursor.execute("SELECT sentiment, COUNT(*) FROM reviews GROUP BY sentiment")
    print("\nSentiment Distribution:")
    for row in cursor.fetchall():
        print(f"  - {row[0]}: {row[1]} reviews")
    
    # Check optional tables
    print("\n" + "=" * 60)
    print("OPTIONAL TABLES (Enhanced Features)")
    print("=" * 60)
    
    cursor.execute("SELECT COUNT(*) FROM price_history")
    print(f"\n✅ Price History: {cursor.fetchone()[0]} rows")
    
    cursor.execute("SELECT COUNT(*) FROM forecast_data")
    print(f"✅ Forecast Data: {cursor.fetchone()[0]} rows")
    
    cursor.execute("SELECT COUNT(*) FROM competitor_prices")
    print(f"✅ Competitor Prices: {cursor.fetchone()[0]} rows")
    
    cursor.execute("SELECT COUNT(*) FROM pricing_recommendations")
    print(f"✅ Pricing Recommendations: {cursor.fetchone()[0]} rows")
    
    cursor.execute("SELECT COUNT(*) FROM sentiment_themes")
    print(f"✅ Sentiment Themes: {cursor.fetchone()[0]} rows")
    
    cursor.execute("SELECT COUNT(*) FROM query_history")
    print(f"✅ Query History: {cursor.fetchone()[0]} rows")
    
    # Test query for first tenant
    print("\n" + "=" * 60)
    print("TEST QUERY: Top Selling Products (First Tenant)")
    print("=" * 60)
    
    cursor.execute("SELECT id FROM tenants LIMIT 1")
    first_tenant = cursor.fetchone()[0]
    
    cursor.execute("""
        SELECT p.name, SUM(sr.quantity) as total_sold, SUM(sr.revenue) as total_revenue
        FROM sales_records sr
        JOIN products p ON sr.product_id = p.id
        WHERE sr.tenant_id = ?
        GROUP BY sr.product_id, p.name
        ORDER BY total_sold DESC
        LIMIT 5
    """, (first_tenant,))
    
    print(f"\nTenant: {first_tenant[:8]}...")
    print("\nTop 5 Products:")
    for i, row in enumerate(cursor.fetchall(), 1):
        print(f"  {i}. {row[0]}")
        print(f"     Sold: {row[1]} units | Revenue: ${row[2]:.2f}")
    
    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    status = "✅ READY" if (product_count > 0 and sales_count > 0 and review_count > 0) else "❌ MISSING DATA"
    
    print(f"\nQuery Intelligence Feature: {status}")
    print(f"\nRequired Data:")
    print(f"  ✅ Tenants: {tenant_count}")
    print(f"  ✅ Users: {user_count}")
    print(f"  {'✅' if product_count >= 10 else '⚠️'} Products: {product_count} (min: 10)")
    print(f"  {'✅' if sales_count >= 100 else '⚠️'} Sales: {sales_count} (min: 100)")
    print(f"  {'✅' if review_count >= 50 else '⚠️'} Reviews: {review_count} (min: 50)")
    
    print("\n" + "=" * 60)
    
    conn.close()

if __name__ == "__main__":
    verify_database()
