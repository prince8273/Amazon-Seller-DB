"""
Test PostgreSQL Connection and Data
"""
import os
import psycopg2
from psycopg2.extras import RealDictCursor

VERCEL_DATABASE_URL = os.getenv("VERCEL_DATABASE_URL", "")

def test_postgres_data():
    print("🔍 TESTING POSTGRESQL DATA")
    print("=" * 40)
    
    if not VERCEL_DATABASE_URL:
        print("❌ VERCEL_DATABASE_URL not set!")
        return
    
    try:
        conn = psycopg2.connect(VERCEL_DATABASE_URL)
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        # Test 1: Check tenants
        cursor.execute("SELECT COUNT(*) as count FROM tenants")
        tenant_count = cursor.fetchone()['count']
        print(f"✅ Tenants: {tenant_count} records")
        
        # Test 2: Check Prince's tenant
        cursor.execute("SELECT * FROM tenants WHERE contact_email LIKE %s", ('%princesingh%',))
        prince_tenant = cursor.fetchone()
        if prince_tenant:
            print(f"✅ Prince's Tenant: {prince_tenant['name']} (ID: {prince_tenant['id']})")
            tenant_id = prince_tenant['id']
        else:
            print("❌ Prince's tenant not found")
            return
        
        # Test 3: Check users
        cursor.execute("SELECT COUNT(*) as count FROM users WHERE tenant_id = %s", (tenant_id,))
        user_count = cursor.fetchone()['count']
        print(f"✅ Users for Prince: {user_count} records")
        
        # Test 4: Check products
        cursor.execute("SELECT COUNT(*) as count FROM products WHERE tenant_id = %s", (tenant_id,))
        product_count = cursor.fetchone()['count']
        print(f"✅ Products for Prince: {product_count} records")
        
        # Test 5: Check sales
        cursor.execute("SELECT COUNT(*) as count FROM sales_records WHERE tenant_id = %s", (tenant_id,))
        sales_count = cursor.fetchone()['count']
        print(f"✅ Sales for Prince: {sales_count} records")
        
        # Test 6: Sample product
        cursor.execute("SELECT name, price FROM products WHERE tenant_id = %s LIMIT 3", (tenant_id,))
        products = cursor.fetchall()
        print(f"\n📦 Sample Products:")
        for product in products:
            print(f"  - {product['name']}: ${product['price']}")
        
        conn.close()
        print(f"\n🎉 PostgreSQL connection and data verified!")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_postgres_data()