"""
Migration script to transfer data from SQLite to PostgreSQL
Run this after setting up your PostgreSQL database on Vercel/Supabase
"""
import sqlite3
import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Source: SQLite database
SQLITE_DB = "seller_database.db"

# Target: PostgreSQL (from environment variable)
POSTGRES_URL = os.getenv("DATABASE_URL")

if not POSTGRES_URL:
    print("❌ ERROR: DATABASE_URL environment variable not set!")
    print("Set it to your PostgreSQL connection string:")
    print('  export DATABASE_URL="postgresql://user:password@host:5432/database"')
    exit(1)

# Fix Vercel Postgres URL format (postgres:// -> postgresql://)
if POSTGRES_URL.startswith("postgres://"):
    POSTGRES_URL = POSTGRES_URL.replace("postgres://", "postgresql://", 1)

def migrate_data():
    print("=" * 70)
    print("MIGRATING FROM SQLITE TO POSTGRESQL")
    print("=" * 70)
    
    # Connect to SQLite
    print("\n1. Connecting to SQLite...")
    sqlite_conn = sqlite3.connect(SQLITE_DB)
    sqlite_conn.row_factory = sqlite3.Row
    sqlite_cursor = sqlite_conn.cursor()
    
    # Connect to PostgreSQL
    print("2. Connecting to PostgreSQL...")
    pg_engine = create_engine(POSTGRES_URL)
    
    # Get list of tables
    sqlite_cursor.execute("""
        SELECT name FROM sqlite_master 
        WHERE type='table' AND name NOT LIKE 'sqlite_%'
        ORDER BY name
    """)
    tables = [row[0] for row in sqlite_cursor.fetchall()]
    
    print(f"\n3. Found {len(tables)} tables to migrate:")
    for table in tables:
        print(f"   - {table}")
    
    # Migrate each table
    print("\n4. Migrating data...")
    with pg_engine.connect() as pg_conn:
        for table in tables:
            print(f"\n   Migrating {table}...", end=" ")
            
            # Get all rows from SQLite
            sqlite_cursor.execute(f"SELECT * FROM {table}")
            rows = sqlite_cursor.fetchall()
            
            if not rows:
                print("(empty)")
                continue
            
            # Get column names
            columns = [description[0] for description in sqlite_cursor.description]
            
            # Clear existing data in PostgreSQL
            pg_conn.execute(text(f"DELETE FROM {table}"))
            
            # Insert data
            placeholders = ", ".join([f":{col}" for col in columns])
            insert_sql = f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({placeholders})"
            
            for row in rows:
                row_dict = dict(zip(columns, row))
                pg_conn.execute(text(insert_sql), row_dict)
            
            pg_conn.commit()
            print(f"✅ {len(rows)} rows")
    
    sqlite_conn.close()
    
    # Verify migration
    print("\n5. Verifying migration...")
    with pg_engine.connect() as pg_conn:
        for table in tables:
            result = pg_conn.execute(text(f"SELECT COUNT(*) FROM {table}"))
            count = result.scalar()
            print(f"   {table}: {count} rows")
    
    print("\n" + "=" * 70)
    print("✅ MIGRATION COMPLETE!")
    print("=" * 70)
    print("\nNext steps:")
    print("1. Test your API endpoints locally with PostgreSQL")
    print("2. Push code to GitHub")
    print("3. Deploy to Vercel")
    print("4. Add DATABASE_URL to Vercel environment variables")

if __name__ == "__main__":
    try:
        migrate_data()
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure PostgreSQL database is created")
        print("2. Check DATABASE_URL is correct")
        print("3. Ensure tables exist in PostgreSQL (run schema.sql first)")
