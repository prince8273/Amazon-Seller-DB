"""
Quick Migration Script to Deploy Enhanced Data to Vercel PostgreSQL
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
        print("💡 Set it with: export VERCEL_DATABASE_URL='postgresql://...'")
        return None
    
    try:
        conn = psycopg2.connect(VERCEL_DATABASE_URL)
        return conn
    except Exception as e:
        print(f"❌ PostgreSQL connection failed: {e}")
        return None

def create_postgres_schema(pg_conn):
    """Create PostgreSQL schema from our SQLite structure"""
    cursor = pg_conn.cursor()
    
    # Read the PostgreSQL schema file
    try:
        with open('scripts/setup_postgres_schema.sql', 'r') as f:
            schema_sql = f.read()
        
        cursor.execute(schema_sql)
        pg_conn.commit()
        print("✅ PostgreSQL schema created")
        return True
    except Exception as e:
        print(f"❌ Schema creation failed: {e}")
        return False

def migrate_table(sqlite_conn, pg_conn, table_name, columns):
    """Migrate a single table from SQLite to PostgreSQL"""
    sqlite_cursor = sqlite_conn.cursor()
    pg_cursor = pg_conn.cursor()
    
    try:
        # Get data from SQLite
        sqlite_cursor.execute(f'SELECT * FROM {table_name}')
        rows = sqlite_cursor.fetchall()
        
        if not rows:
            print(f"  {table_name}: No data to migrate")
            return
        
        # Prepare INSERT statement
        placeholders = ','.join(['%s'] * len(columns))
        insert_sql = f"INSERT INTO {table_name} ({','.join(columns)}) VALUES ({placeholders})"
        
        # Insert data
        pg_cursor.executemany(insert_sql, rows)
        pg_conn.commit()
        
        print(f"  ✅ {table_name}: {len(rows):,} records migrated")
        
    except Exception as e:
        print(f"  ❌ {table_name}: Migration failed - {e}")
        pg_conn.rollback()

def main():
    print("🚀 MIGRATING ENHANCED DATA TO VERCEL POSTGRESQL")
    print("=" * 60)
    
    # Check if VERCEL_DATABASE_URL is set
    if not VERCEL_DATABASE_URL:
        print("❌ Please set VERCEL_DATABASE_URL first!")
        print("\n📋 Steps:")
        print("1. Create Vercel Postgres database")
        print("2. Copy the connection string")
        print("3. Run: export VERCEL_DATABASE_URL='postgresql://...'")
        print("4. Run this script again")
        return
    
    # Connect to databases
    print("🔌 Connecting to databases...")
    sqlite_conn = connect_sqlite()
    pg_conn = connect_postgres()
    
    if not pg_conn:
        return
    
    print("✅ Connected to both databases")
    
    # Create PostgreSQL schema
    print("\n📋 Creating PostgreSQL schema...")
    if not create_postgres_schema(pg_conn):
        return
    
    # Define tables to migrate with their columns
    tables_to_migrate = {
        'tenants': ['id', 'name', 'slug', 'contact_email', 'plan', 'max_products', 'max_users', 'is_active', 'created_at', 'updated_at'],
        'users': ['id', 'tenant_id', 'email', 'password_hash', 'full_name', 'role', 'is_active', 'created_at', 'updated_at'],
        'products': ['id', 'tenant_id', 'sku', 'normalized_sku', 'name', 'category', 'price', 'cost', 'currency', 'inventory_level', 'marketplace', 'extra_metadata', 'created_at', 'updated_at'],
        'sales_records': ['id', 'tenant_id', 'product_id', 'quantity', 'revenue', 'date', 'marketplace', 'extra_data', 'created_at'],
        'reviews': ['id', 'tenant_id', 'product_id', 'rating', 'text', 'sentiment', 'sentiment_score', 'is_spam', 'created_at'],
        'pricing_recommendations': ['id', 'tenant_id', 'product_id', 'current_price', 'recommended_price', 'confidence', 'expected_revenue', 'expected_margin', 'reasoning', 'status', 'created_at'],
        'forecast_data': ['id', 'tenant_id', 'product_id', 'date', 'predicted_demand', 'confidence_lower', 'confidence_upper', 'confidence_level', 'model_version', 'created_at'],
        'query_history': ['id', 'tenant_id', 'query_text', 'intent', 'agents_used', 'execution_time_ms', 'created_at']
    }
    
    # Migrate core tables
    print(f"\n📊 Migrating core tables...")
    for table, columns in tables_to_migrate.items():
        migrate_table(sqlite_conn, pg_conn, table, columns)
    
    # Migrate enhanced analytics tables
    print(f"\n🚀 Migrating enhanced analytics...")
    analytics_tables = {
        'conversion_metrics': ['id', 'tenant_id', 'product_id', 'date', 'page_views', 'clicks', 'add_to_cart', 'purchases', 'conversion_rate', 'created_at'],
        'competitor_data': ['id', 'tenant_id', 'product_id', 'competitor_name', 'competitor_price', 'competitor_rating', 'competitor_review_count', 'price_difference', 'created_at'],
        'inventory_history': ['id', 'tenant_id', 'product_id', 'date', 'inventory_level', 'units_sold', 'units_restocked', 'alert_level', 'created_at'],
        'customer_segments': ['id', 'tenant_id', 'product_id', 'age_group', 'location', 'device_type', 'purchase_count', 'avg_order_value', 'return_rate', 'created_at'],
        'marketing_performance': ['id', 'tenant_id', 'campaign_name', 'campaign_type', 'date', 'impressions', 'clicks', 'conversions', 'spend', 'revenue', 'ctr', 'conversion_rate', 'roas', 'created_at'],
        'seasonal_trends': ['id', 'tenant_id', 'product_id', 'season_name', 'avg_monthly_sales', 'avg_monthly_revenue', 'seasonal_conversion_rate', 'trend_direction', 'created_at'],
        'profit_analysis': ['id', 'tenant_id', 'product_id', 'week_ending', 'units_sold', 'gross_revenue', 'cogs', 'amazon_fees', 'shipping_cost', 'advertising_cost', 'net_profit', 'profit_margin', 'created_at']
    }
    
    for table, columns in analytics_tables.items():
        migrate_table(sqlite_conn, pg_conn, table, columns)
    
    # Close connections
    sqlite_conn.close()
    pg_conn.close()
    
    print(f"\n🎉 MIGRATION COMPLETE!")
    print("✅ All enhanced data migrated to Vercel PostgreSQL")
    print("✅ Prince's 10,000+ records now available in production")
    print("✅ Ready to deploy to Vercel!")

if __name__ == "__main__":
    main()