"""
Analyze the existing DWDemo database structure
"""
import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), "..", "dwprofile_DWDemo 2.db")

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Get all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [row[0] for row in cursor.fetchall()]

print("=" * 80)
print("DATABASE STRUCTURE: dwprofile_DWDemo 2.db")
print("=" * 80)
print(f"\nTables found: {len(tables)}")
print("-" * 80)

for table in tables:
    print(f"\n📋 TABLE: {table}")
    print("-" * 80)
    
    # Get table schema
    cursor.execute(f"PRAGMA table_info({table})")
    columns = cursor.fetchall()
    
    print("Columns:")
    for col in columns:
        col_id, name, col_type, not_null, default, pk = col
        pk_str = " (PRIMARY KEY)" if pk else ""
        null_str = " NOT NULL" if not_null else ""
        default_str = f" DEFAULT {default}" if default else ""
        print(f"  - {name}: {col_type}{pk_str}{null_str}{default_str}")
    
    # Get row count
    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    count = cursor.fetchone()[0]
    print(f"\nRow count: {count}")
    
    # Show sample data (first 3 rows)
    if count > 0:
        cursor.execute(f"SELECT * FROM {table} LIMIT 3")
        rows = cursor.fetchall()
        print("\nSample data:")
        for i, row in enumerate(rows, 1):
            print(f"  Row {i}: {row}")

print("\n" + "=" * 80)
print("ANALYSIS COMPLETE")
print("=" * 80)

conn.close()
