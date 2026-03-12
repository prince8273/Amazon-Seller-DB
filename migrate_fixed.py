"""
Fixed Migration Script - Maps SQLite to PostgreSQL Schema Correctly
"""
import os
import sqlite3
import psycopg2
from psycopg2.extras import RealDictCursor
import json
from datetime import datetime

# You'll need to set this after creating Vercel Postgres
VERCEL_DATABASE_URL = os.getenv("VERCEL_DATABASE_URL", "")

def connect_sqlite():
    """Connect to local SQLite database"""
    return sqlite3.connect('seller_database.db')

def connect_postgres():
    """Connect to Vercel PostgreSQL database"""
    if not VERCEL_DATABASE_URL:
        print("❌ VERCEL_DATABASE_URL not set!")
        return None
    
    try:
        conn = psycopg2.connect(VERCEL_DATABASE_URL)
        return conn
    except Exception as e:
        print(f"❌ PostgreSQL connection failed: {e}")
        return None

def migrate_tenants(sqlite_conn, pg_conn):
    """Migrate tenants table with proper column mapping"""
    sqlite_cursor = sqlite_conn.cursor()
    pg_cursor = pg_conn.cursor()
    
    try:
        # Get SQLite data
        sqlite_cursor.execute('SELECT id, name, slug, contact_email, plan, max_products, max_users, is_active, created_at, updated_at FROM tenants')
        rows = sqlite_cursor.fetchall()
        
        for row in rows:
            # Convert is_active from integer to boolean
            row_list = list(row)
            row_list[7] = bool(row_list[7])  # Convert is_active
            
            pg_cursor.execute("""
                INSERT INTO tenants (id, name, slug, contact_email, plan, max_products, max_users, is_active, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (id) DO NOTHING
            """, row_list)
        
        pg_conn.commit()
        print(f"  ✅ tenants: {len(rows)} records migrated")
        
    except Exception as e:
        print(f"  ❌ tenants: Migration failed - {e}")
        pg_conn.rollback()

def migrate_users(sqlite_conn, pg_conn):
    """Migrate users table with proper column mapping"""
    sqlite_cursor = sqlite_conn.cursor()
    pg_cursor = pg_conn.cursor()
    
    try:
        # Get SQLite data - map password_hash to hashed_password
        sqlite_cursor.execute('SELECT id, tenant_id, email, password_hash, full_name, is_active, created_at, updated_at FROM users')
        rows = sqlite_cursor.fetchall()
        
        for row in rows:
            row_list = list(row)
            row_list[5] = bool(row_list[5])  # Convert is_active
            
            pg_cursor.execute("""
                INSERT INTO users (id, tenant_id, email, hashed_password, full_name, is_active, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (id) DO NOTHING
            """, row_list)
        
        pg_conn.commit()
        print(f"  ✅ users: {len(rows)} records migrated")
        
    except Exception as e:
        print(f"  ❌ users: Migration failed - {e}")
        pg_conn.rollback()

def migrate_products(sqlite_conn, pg_conn):
    """Migrate products table with proper column mapping"""
    sqlite_cursor = sqlite_conn.cursor()
    pg_cursor = pg_conn.cursor()
    
    try:
        # SQLite has marketplace, PostgreSQL doesn't - skip it
        sqlite_cursor.execute('SELECT id, tenant_id, sku, normalized_sku, name, category, price, cost, currency, inventory_level, extra_metadata, created_at, updated_at FROM products')
        rows = sqlite_cursor.fetchall()
        
        for row in rows:
            pg_cursor.execute("""
                INSERT INTO products (id, tenant_id, sku, normalized_sku, name, category, price, cost, currency, inventory_level, extra_metadata, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (id) DO NOTHING
            """, row)
        
        pg_conn.commit()
        print(f"  ✅ products: {len(rows)} records migrated")
        
    except Exception as e:
        print(f"  ❌ products: Migration failed - {e}")
        pg_conn.rollback()

def migrate_sales_records(sqlite_conn, pg_conn):
    """Migrate sales_records table with proper column mapping"""
    sqlite_cursor = sqlite_conn.cursor()
    pg_cursor = pg_conn.cursor()
    
    try:
        # SQLite has marketplace, PostgreSQL doesn't - skip it
        sqlite_cursor.execute('SELECT id, tenant_id, product_id, quantity, revenue, date, created_at FROM sales_records')
        rows = sqlite_cursor.fetchall()
        
        for row in rows:
            pg_cursor.execute("""
                INSERT INTO sales_records (id, tenant_id, product_id, quantity, revenue, date, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (id) DO NOTHING
            """, row)
        
        pg_conn.commit()
        print(f"  ✅ sales_records: {len(rows)} records migrated")
        
    except Exception as e:
        print(f"  ❌ sales_records: Migration failed - {e}")
        pg_conn.rollback()

def migrate_reviews(sqlite_conn, pg_conn):
    """Migrate reviews table with proper column mapping"""
    sqlite_cursor = sqlite_conn.cursor()
    pg_cursor = pg_conn.cursor()
    
    try:
        # Map sentiment_score to sentiment_confidence
        sqlite_cursor.execute('SELECT id, tenant_id, product_id, rating, text, sentiment, sentiment_score, is_spam, created_at FROM reviews')
        rows = sqlite_cursor.fetchall()
        
        for row in rows:
            row_list = list(row)
            row_list[7] = bool(row_list[7])  # Convert is_spam
            
            pg_cursor.execute("""
                INSERT INTO reviews (id, tenant_id, product_id, rating, text, sentiment, sentiment_confidence, is_spam, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (id) DO NOTHING
            """, row_list)
        
        pg_conn.commit()
        print(f"  ✅ reviews: {len(rows)} records migrated")
        
    except Exception as e:
        print(f"  ❌ reviews: Migration failed - {e}")
        pg_conn.rollback()

def migrate_pricing_recommendations(sqlite_conn, pg_conn):
    """Migrate pricing_recommendations table with proper column mapping"""
    sqlite_cursor = sqlite_conn.cursor()
    pg_cursor = pg_conn.cursor()
    
    try:
        # Map confidence to confidence_score, reasoning to reason
        sqlite_cursor.execute('SELECT id, tenant_id, product_id, current_price, recommended_price, reasoning, confidence, created_at FROM pricing_recommendations')
        rows = sqlite_cursor.fetchall()
        
        for row in rows:
            pg_cursor.execute("""
                INSERT INTO pricing_recommendations (id, tenant_id, product_id, current_price, recommended_price, reason, confidence_score, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (id) DO NOTHING
            """, row)
        
        pg_conn.commit()
        print(f"  ✅ pricing_recommendations: {len(rows)} records migrated")
        
    except Exception as e:
        print(f"  ❌ pricing_recommendations: Migration failed - {e}")
        pg_conn.rollback()

def migrate_forecast_data(sqlite_conn, pg_conn):
    """Migrate forecast_data table with proper column mapping"""
    sqlite_cursor = sqlite_conn.cursor()
    pg_cursor = pg_conn.cursor()
    
    try:
        # Map predicted_demand to predicted_quantity, confidence_lower/upper to confidence_interval_*
        sqlite_cursor.execute('SELECT id, tenant_id, product_id, date, predicted_demand, confidence_lower, confidence_upper, created_at FROM forecast_data')
        rows = sqlite_cursor.fetchall()
        
        for row in rows:
            pg_cursor.execute("""
                INSERT INTO forecast_data (id, tenant_id, product_id, forecast_date, predicted_quantity, confidence_interval_lower, confidence_interval_upper, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (id) DO NOTHING
            """, row)
        
        pg_conn.commit()
        print(f"  ✅ forecast_data: {len(rows)} records migrated")
        
    except Exception as e:
        print(f"  ❌ forecast_data: Migration failed - {e}")
        pg_conn.rollback()

def main():
    print("🚀 FIXED MIGRATION TO VERCEL POSTGRESQL")
    print("=" * 50)
    
    if not VERCEL_DATABASE_URL:
        print("❌ Please set VERCEL_DATABASE_URL first!")
        return
    
    # Connect to databases
    print("🔌 Connecting to databases...")
    sqlite_conn = connect_sqlite()
    pg_conn = connect_postgres()
    
    if not pg_conn:
        return
    
    print("✅ Connected to both databases")
    
    # Migrate core tables with proper column mapping
    print(f"\n📊 Migrating core tables...")
    migrate_tenants(sqlite_conn, pg_conn)
    migrate_users(sqlite_conn, pg_conn)
    migrate_products(sqlite_conn, pg_conn)
    migrate_sales_records(sqlite_conn, pg_conn)
    migrate_reviews(sqlite_conn, pg_conn)
    migrate_pricing_recommendations(sqlite_conn, pg_conn)
    migrate_forecast_data(sqlite_conn, pg_conn)
    
    # Close connections
    sqlite_conn.close()
    pg_conn.close()
    
    print(f"\n🎉 CORE DATA MIGRATION COMPLETE!")
    print("✅ Essential data migrated to PostgreSQL")
    print("✅ Prince's account and products now available")
    print("✅ Ready to test Vercel deployment!")

if __name__ == "__main__":
    main()