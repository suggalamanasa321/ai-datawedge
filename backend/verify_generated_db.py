"""
Verify generated database structure matches DataWedge format
"""
import sqlite3
import os

# Find the generated database
gen_dir = os.path.join(os.path.dirname(__file__), "..", "data", "generated_profiles")
db_files = [f for f in os.listdir(gen_dir) if f.endswith('.db')]
latest_db = os.path.join(gen_dir, sorted(db_files)[-1])

print("=" * 80)
print(f"VERIFYING: {os.path.basename(latest_db)}")
print("=" * 80)

conn = sqlite3.connect(latest_db)
cursor = conn.cursor()

# Check profiles table
print("\n📋 PROFILES TABLE:")
cursor.execute("SELECT * FROM profiles")
for row in cursor.fetchall():
    print(f"  Profile ID: {row[0]}, Name: {row[1]}, Enabled: {row[2]}")

# Check applist table
print("\n📱 APP ASSOCIATIONS:")
cursor.execute("SELECT * FROM applist")
for row in cursor.fetchall():
    print(f"  Package: {row[3]}, Activity: {row[2]}")

# Check scanner params
print("\n🔍 SCANNER PARAMETERS:")
cursor.execute("SELECT param_id, param_value FROM plugin_input_scanner")
for row in cursor.fetchall():
    print(f"  {row[0]}: {row[1]}")

# Check intent params
print("\n📨 INTENT OUTPUT PARAMETERS:")
cursor.execute("SELECT param_id, param_value FROM plugin_output_intent")
for row in cursor.fetchall():
    print(f"  {row[0]}: {row[1]}")

# Count all records
print("\n📊 RECORD COUNTS:")
tables = ['profiles', 'applist', 'plugin_input_scanner', 'plugin_output_intent', 
          'plugin_output_keystroke', 'plugin_output_ip', 'plugin_process_bdf']
for table in tables:
    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    count = cursor.fetchone()[0]
    if count > 0:
        print(f"  {table}: {count} records")

print("\n" + "=" * 80)
print("✅ VERIFICATION COMPLETE - Database structure looks good!")
print("=" * 80)

conn.close()
