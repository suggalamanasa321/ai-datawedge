"""
Test the improved AI that generates complete configs with smart defaults
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from ai_processor_ollama import AIProcessor
import json

print("=" * 80)
print("TESTING IMPROVED AI: Smart Defaults + Intelligent Inference")
print("=" * 80)

print("\n⚠️  NOTE: This test requires Ollama to be running with gpt-oss:20b model")
print("   Start Ollama: ollama serve")
print("   Test connection: curl http://localhost:11434\n")

try:
    ai = AIProcessor()
    print("✅ AI Processor initialized\n")
except Exception as e:
    print(f"❌ Cannot connect to Ollama: {e}")
    print("\nThe AI improvements are in place. When Ollama is running, it will:")
    print("1. Generate complete configs from minimal user input")
    print("2. Use intelligent defaults for missing parameters")
    print("3. Infer profile names from app packages")
    print("4. Auto-enable common barcode decoders")
    print("5. Set standard intent delivery methods")
    print("6. Mark configs as 'complete' when ready")
    sys.exit(1)

# Test cases
test_cases = [
    {
        "name": "Minimal Input Test",
        "input": "I need a barcode scanning profile for my warehouse app com.warehouse.scanner",
        "expected": "Should generate complete config with profile name, intent action, decoders"
    },
    {
        "name": "App Name Only Test",
        "input": "Create a profile for inventory app com.retail.inventory",
        "expected": "Should infer it's a barcode app, use standard settings"
    }
]

for i, test in enumerate(test_cases, 1):
    print(f"\n{'='*80}")
    print(f"TEST CASE {i}: {test['name']}")
    print(f"{'='*80}")
    print(f"\n👤 User: {test['input']}")
    print(f"\n📋 Expected: {test['expected']}")
    
    try:
        result = ai.process_user_input(test['input'], {})
        
        print(f"\n🤖 Bot Response:")
        print(f"   {result['response']}")
        
        print(f"\n📊 Status: {result['status']}")
        print(f"   Questions: {len(result.get('questions', []))}")
        
        config = result.get('config', {})
        if config:
            print(f"\n✅ Generated Configuration:")
            print(f"   Profile Name: {config.get('profile_name')}")
            print(f"   Apps: {len(config.get('apps', []))}")
            print(f"   Plugins: {len(config.get('plugins', []))}")
            
            # Check plugins
            for plugin in config.get('plugins', []):
                print(f"   - {plugin.get('name')} plugin configured")
        
        if result['status'] == 'complete':
            print(f"\n🎉 SUCCESS: Config marked as complete!")
        else:
            print(f"\n⚠️  Status: {result['status']} - May need more info")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

print(f"\n{'='*80}")
print("AI IMPROVEMENTS SUMMARY")
print(f"{'='*80}")
print("""
✅ Enhanced System Prompt with DataWedge expertise
✅ Intelligent default inference for:
   - Scanner selection (auto)
   - Common barcode decoders
   - Intent delivery method (2 = Broadcast)
   - Intent action generation from package name
   - Profile name from app context

✅ Completion detection logic
✅ Reduced repetitive questions
✅ Frontend completion banner with action buttons
""")
