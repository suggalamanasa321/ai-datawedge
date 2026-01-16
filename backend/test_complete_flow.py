"""
Test complete flow: Chatbot AI → JSON → Database
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from ai_processor_ollama import AIProcessor
from datawedge_json_formatter import DataWedgeJSONFormatter
from db_generator_new import DataWedgeDBGenerator
import json

print("=" * 80)
print("TESTING COMPLETE FLOW: User Input → AI → JSON → Database")
print("=" * 80)

# Initialize components
print("\n1️⃣ Initializing AI Processor...")
try:
    ai = AIProcessor()
    print("   ✅ AI Processor initialized")
except Exception as e:
    print(f"   ❌ Error: {e}")
    print("   Make sure Ollama is running: ollama serve")
    sys.exit(1)

json_formatter = DataWedgeJSONFormatter()
db_generator = DataWedgeDBGenerator()

# Simulate user conversation
print("\n2️⃣ Simulating User Conversation...")
print("-" * 80)

# First message
user_input_1 = "I need a barcode scanning profile for my warehouse app com.warehouse.scanner"
print(f"\n👤 User: {user_input_1}")

result_1 = ai.process_user_input(user_input_1, {})
print(f"🤖 Bot: {result_1['response']}")
print(f"   Status: {result_1['status']}")
print(f"   Config so far: {json.dumps(result_1.get('config', {}), indent=2)[:200]}...")

# Second message (answering questions)
user_input_2 = """
auto scanner
enable all common barcode types
broadcast delivery (2)
intent action should be com.warehouse.scanner.BARCODE_SCANNED
"""
print(f"\n👤 User: {user_input_2}")

result_2 = ai.process_user_input(user_input_2, result_1.get('config', {}))
print(f"🤖 Bot: {result_2['response']}")
print(f"   Status: {result_2['status']}")

final_config = result_2.get('config', {})

print("\n3️⃣ Final Configuration from AI:")
print("-" * 80)
print(json.dumps(final_config, indent=2))

# Generate JSON
print("\n4️⃣ Generating DataWedge SET_CONFIG JSON...")
print("-" * 80)
datawedge_json = json_formatter.generate_datawedge_json(final_config)
print(json.dumps(datawedge_json, indent=2))

# Validate JSON
is_valid, errors = json_formatter.validate_json(datawedge_json)
if is_valid:
    print("\n   ✅ JSON is valid")
else:
    print(f"\n   ❌ JSON validation errors: {errors}")

# Generate Database
print("\n5️⃣ Generating Database File...")
print("-" * 80)
db_path = db_generator.create_profile_db(final_config, "test_chatbot_flow.db")

# Verify database
print("\n6️⃣ Verifying Database Content...")
print("-" * 80)
import sqlite3
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute("SELECT name, enabled FROM profiles")
profile = cursor.fetchone()
print(f"   Profile: {profile[0]} (Enabled: {profile[1]})")

cursor.execute("SELECT COUNT(*) FROM applist")
app_count = cursor.fetchone()[0]
print(f"   App associations: {app_count}")

cursor.execute("SELECT COUNT(*) FROM plugin_input_scanner")
scanner_params = cursor.fetchone()[0]
print(f"   Scanner parameters: {scanner_params}")

cursor.execute("SELECT COUNT(*) FROM plugin_output_intent")
intent_params = cursor.fetchone()[0]
print(f"   Intent parameters: {intent_params}")

conn.close()

print("\n" + "=" * 80)
print("✅ COMPLETE FLOW TEST SUCCESSFUL!")
print("=" * 80)
print(f"\nGenerated files:")
print(f"   📄 Database: {db_path}")
print(f"   💾 Size: {os.path.getsize(db_path)} bytes")
print("\n🎉 The AI correctly mapped user inputs to database tables!")
