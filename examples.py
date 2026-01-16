"""
Example: How to use the DataWedge Parser programmatically
"""

from backend.datawedge_parser import DataWedgeParser, create_barcode_profile
from backend.db_generator import DataWedgeDBGenerator

def example_1_simple_profile():
    """Example 1: Create a simple barcode profile."""
    print("\n" + "="*60)
    print("Example 1: Simple Barcode Profile")
    print("="*60)
    
    # Use the helper function
    profile = create_barcode_profile(
        profile_name="SimpleScanProfile",
        package_name="com.mycompany.scanapp",
        intent_action="com.mycompany.scanapp.SCAN"
    )
    
    # Validate
    is_valid, errors = profile.validate()
    print(f"Valid: {is_valid}")
    if errors:
        print(f"Errors: {errors}")
    
    # Generate database
    generator = DataWedgeDBGenerator()
    bundle = profile.to_intent_bundle()
    db_path = generator.create_profile_db(bundle)
    
    print(f"✅ Database created: {db_path}")
    return db_path


def example_2_custom_configuration():
    """Example 2: Custom configuration with multiple plugins."""
    print("\n" + "="*60)
    print("Example 2: Custom Configuration")
    print("="*60)
    
    parser = DataWedgeParser()
    
    # Define custom configuration
    config = {
        "profile_name": "CustomProfile",
        "profile_enabled": True,
        "config_mode": "CREATE_IF_NOT_EXIST",
        "plugins": [
            {
                "name": "BARCODE",
                "parameters": {
                    "scanner_input_enabled": True,
                    "scanner_selection_by_identifier": "INTERNAL_IMAGER",
                    "decoder_code39": True,
                    "decoder_code128": True,
                    "decoder_qrcode": True
                }
            },
            {
                "name": "BDF",
                "output_plugin": "INTENT",
                "parameters": {
                    "bdf_enabled": True,
                    "bdf_prefix": "SCAN-",
                    "bdf_suffix": "-END"
                }
            },
            {
                "name": "INTENT",
                "parameters": {
                    "intent_output_enabled": True,
                    "intent_action": "com.custom.BARCODE_SCAN",
                    "intent_category": "android.intent.category.DEFAULT",
                    "intent_delivery": 2
                }
            }
        ],
        "apps": [
            {
                "package_name": "com.custom.app",
                "activities": ["*"]
            }
        ]
    }
    
    # Parse and create profile
    profile = parser.parse_user_config(config)
    
    # Validate
    is_valid, errors = profile.validate()
    print(f"Valid: {is_valid}")
    
    # Generate
    generator = DataWedgeDBGenerator()
    bundle = profile.to_intent_bundle()
    db_path = generator.create_profile_db(bundle)
    
    print(f"✅ Database created: {db_path}")
    
    # Get summary
    summary = generator.get_profile_summary(db_path)
    print(f"\nProfile Summary:")
    print(f"  - Name: {summary['profile_name']}")
    print(f"  - Plugins: {summary['plugin_count']}")
    print(f"  - Apps: {summary['app_count']}")
    print(f"  - Size: {summary['db_size']} bytes")
    
    return db_path


def example_3_keystroke_output():
    """Example 3: Profile with keystroke output."""
    print("\n" + "="*60)
    print("Example 3: Keystroke Output Profile")
    print("="*60)
    
    parser = DataWedgeParser()
    
    config = {
        "profile_name": "KeystrokeProfile",
        "profile_enabled": True,
        "plugins": [
            {
                "name": "BARCODE",
                "parameters": {
                    "scanner_input_enabled": True,
                    "scanner_selection": "auto"
                }
            },
            {
                "name": "KEYSTROKE",
                "parameters": {
                    "keystroke_output_enabled": True,
                    "keystroke_action_char": "TAB",
                    "keystroke_character_delay": 10
                }
            }
        ]
    }
    
    profile = parser.parse_user_config(config)
    
    # Generate
    generator = DataWedgeDBGenerator()
    bundle = profile.to_intent_bundle()
    db_path = generator.create_profile_db(bundle)
    
    print(f"✅ Database created: {db_path}")
    
    # Export to JSON
    json_path = generator.export_to_json(db_path)
    print(f"📄 JSON exported: {json_path}")
    
    return db_path, json_path


def example_4_ip_output():
    """Example 4: Profile with IP output."""
    print("\n" + "="*60)
    print("Example 4: IP Output Profile")
    print("="*60)
    
    parser = DataWedgeParser()
    
    config = {
        "profile_name": "IPOutputProfile",
        "profile_enabled": True,
        "plugins": [
            {
                "name": "BARCODE",
                "parameters": {
                    "scanner_input_enabled": True
                }
            },
            {
                "name": "IP",
                "parameters": {
                    "ip_output_enabled": True,
                    "ip_output_protocol": "TCP",
                    "ip_output_address": "192.168.1.100",
                    "ip_output_port": 5555
                }
            }
        ]
    }
    
    profile = parser.parse_user_config(config)
    
    # Validate
    is_valid, errors = profile.validate()
    print(f"Valid: {is_valid}")
    
    # Generate
    generator = DataWedgeDBGenerator()
    bundle = profile.to_intent_bundle()
    db_path = generator.create_profile_db(bundle, "ip_output_profile.db")
    
    print(f"✅ Database created: {db_path}")
    return db_path


def example_5_multiple_apps():
    """Example 5: Profile associated with multiple apps."""
    print("\n" + "="*60)
    print("Example 5: Multiple App Associations")
    print("="*60)
    
    parser = DataWedgeParser()
    
    config = {
        "profile_name": "MultiAppProfile",
        "profile_enabled": True,
        "plugins": [
            {
                "name": "BARCODE",
                "parameters": {
                    "scanner_input_enabled": True
                }
            },
            {
                "name": "INTENT",
                "parameters": {
                    "intent_output_enabled": True,
                    "intent_action": "com.shared.SCAN",
                    "intent_delivery": 2
                }
            }
        ],
        "apps": [
            {
                "package_name": "com.company.app1",
                "activities": ["*"]
            },
            {
                "package_name": "com.company.app2",
                "activities": ["com.company.app2.MainActivity"]
            },
            {
                "package_name": "com.company.app3",
                "activities": ["*"]
            }
        ]
    }
    
    profile = parser.parse_user_config(config)
    
    # Generate
    generator = DataWedgeDBGenerator()
    bundle = profile.to_intent_bundle()
    db_path = generator.create_profile_db(bundle)
    
    print(f"✅ Database created: {db_path}")
    print(f"   Associated with {len(config['apps'])} apps")
    
    return db_path


if __name__ == "__main__":
    print("\n" + "🚀 DataWedge Profile Examples" + "\n")
    print("These examples demonstrate how to create DataWedge profiles programmatically.")
    
    try:
        # Run all examples
        example_1_simple_profile()
        example_2_custom_configuration()
        example_3_keystroke_output()
        example_4_ip_output()
        example_5_multiple_apps()
        
        print("\n" + "="*60)
        print("✅ All examples completed successfully!")
        print("="*60)
        print("\nCheck the 'data/generated_profiles/' directory for the generated files.")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
