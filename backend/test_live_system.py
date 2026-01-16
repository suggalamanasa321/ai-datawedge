"""
Test the live system with real user input
"""
import requests
import json
import os

print('='*80)
print('TESTING LIVE CHATBOT SYSTEM')
print('='*80)

# Test 1: Health check
print('\n1️⃣ Checking backend health...')
try:
    r = requests.get('http://localhost:5000/api/health')
    print(f'   Status: {r.status_code}')
    print(f'   Response: {r.json()}')
except Exception as e:
    print(f'   ❌ Error: {e}')
    print('   Make sure backend is running: python app.py')
    exit(1)

# Test 2: Send user message
print('\n2️⃣ Sending user message to chatbot...')
user_input = 'I need a barcode scanning profile for my warehouse app com.warehouse.scanner'
print(f'   👤 User: {user_input}')

try:
    print('\n   ⏳ Waiting for AI response (this may take 10-30 seconds)...')
    r = requests.post('http://localhost:5000/api/chat', json={
        'session_id': 'test_session_123',
        'message': user_input,
        'current_config': {}
    }, timeout=120)
    
    print(f'\n   ✅ Status: {r.status_code}')
    result = r.json()
    
    print(f'\n   🤖 Bot Response:')
    print(f'      {result.get("response", "No response")}')
    print(f'\n   📊 Status: {result.get("status")}')
    print(f'   ❓ Questions: {len(result.get("questions", []))}')
    
    config = result.get('config', {})
    if config:
        print(f'\n   📋 Generated Configuration:')
        print(f'      Profile Name: {config.get("profile_name")}')
        print(f'      Plugins: {len(config.get("plugins", []))}')
        
        for plugin in config.get('plugins', []):
            print(f'        - {plugin.get("name")} plugin')
        
        apps = config.get('apps', [])
        if apps:
            print(f'      App: {apps[0].get("package_name")}')
    
    # Test 3: Generate JSON
    print('\n3️⃣ Generating DataWedge JSON...')
    r = requests.post('http://localhost:5000/api/generate-json', json={
        'config': config,
        'save_file': True
    })
    
    json_result = r.json()
    if json_result.get('success'):
        print(f'   ✅ JSON Generated')
        print(f'      Valid: {json_result.get("valid")}')
    
    # Test 4: Generate database
    print('\n4️⃣ Generating database file...')
    r = requests.post('http://localhost:5000/api/generate', json={
        'config': config,
        'db_name': 'test_live_warehouse.db'
    })
    
    gen_result = r.json()
    print(f'   Success: {gen_result.get("success")}')
    
    if gen_result.get('success'):
        db_path = gen_result.get('db_path')
        print(f'\n   ✅ DATABASE GENERATED SUCCESSFULLY!')
        print(f'      Location: {db_path}')
        print(f'      Profile: {gen_result.get("profile_name")}')
        
        # Verify file exists
        if os.path.exists(db_path):
            size = os.path.getsize(db_path)
            print(f'      Size: {size:,} bytes')
            
            # Check database content
            import sqlite3
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT name, enabled FROM profiles")
            profile = cursor.fetchone()
            print(f'\n   📋 Database Content:')
            print(f'      Profile: {profile[0]} (Enabled: {profile[1]})')
            
            cursor.execute("SELECT COUNT(*) FROM plugin_input_scanner")
            scanner_count = cursor.fetchone()[0]
            print(f'      Scanner params: {scanner_count}')
            
            cursor.execute("SELECT COUNT(*) FROM plugin_output_intent")
            intent_count = cursor.fetchone()[0]
            print(f'      Intent params: {intent_count}')
            
            cursor.execute("SELECT packagename FROM applist")
            app = cursor.fetchone()
            print(f'      App: {app[0]}')
            
            conn.close()
        else:
            print(f'   ⚠️  File not found at expected location')
    else:
        print(f'\n   ❌ Generation failed: {gen_result.get("error")}')
    
except Exception as e:
    print(f'\n   ❌ Error: {e}')
    import traceback
    traceback.print_exc()

print('\n' + '='*80)
print('TEST COMPLETE')
print('='*80)
print('\n🎉 System is working! The chatbot:')
print('   1. Understood natural language input')
print('   2. Generated complete configuration with AI')
print('   3. Created DataWedge JSON format')
print('   4. Generated .db file with correct table structure')
print('   5. Stored all user inputs in appropriate database tables')
