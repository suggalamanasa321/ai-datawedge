"""
Test Suite for DataWedge Profile Chatbot
Run with: python -m pytest tests/ -v
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from datawedge_parser import DataWedgeParser, DataWedgeProfile, create_barcode_profile
from db_generator import DataWedgeDBGenerator
import json
import tempfile


class TestDataWedgeParser:
    """Test cases for DataWedge parser functionality."""
    
    def test_create_basic_profile(self):
        """Test creating a basic profile."""
        parser = DataWedgeParser()
        
        config = {
            "profile_name": "TestProfile",
            "profile_enabled": True,
            "plugins": [
                {
                    "name": "BARCODE",
                    "parameters": {
                        "scanner_input_enabled": True,
                        "scanner_selection": "auto"
                    }
                }
            ]
        }
        
        profile = parser.parse_user_config(config)
        
        assert profile.profile_name == "TestProfile"
        assert profile.profile_enabled == True
        assert len(profile.plugins) == 1
        assert profile.plugins[0]["PLUGIN_NAME"] == "BARCODE"
    
    def test_profile_validation(self):
        """Test profile validation."""
        profile = DataWedgeProfile(profile_name="ValidProfile")
        
        # Add valid barcode plugin
        profile.plugins.append({
            "PLUGIN_NAME": "BARCODE",
            "PARAM_LIST": {"scanner_input_enabled": "true"}
        })
        
        is_valid, errors = profile.validate()
        assert is_valid == True
        assert len(errors) == 0
    
    def test_invalid_profile(self):
        """Test validation with invalid profile."""
        profile = DataWedgeProfile(profile_name="")  # Empty name
        
        is_valid, errors = profile.validate()
        assert is_valid == False
        assert len(errors) > 0
    
    def test_intent_bundle_conversion(self):
        """Test conversion to intent bundle format."""
        profile = DataWedgeProfile(
            profile_name="TestBundle",
            profile_enabled=True
        )
        
        profile.plugins.append({
            "PLUGIN_NAME": "INTENT",
            "PARAM_LIST": {
                "intent_output_enabled": "true",
                "intent_action": "com.test.ACTION"
            }
        })
        
        bundle = profile.to_intent_bundle()
        
        assert bundle["PROFILE_NAME"] == "TestBundle"
        assert bundle["PROFILE_ENABLED"] == "true"
        assert "PLUGIN_CONFIG" in bundle
        assert len(bundle["PLUGIN_CONFIG"]) == 1
    
    def test_create_barcode_profile_helper(self):
        """Test the helper function for creating barcode profiles."""
        profile = create_barcode_profile(
            profile_name="QuickProfile",
            package_name="com.test.app",
            intent_action="com.test.SCAN"
        )
        
        assert profile.profile_name == "QuickProfile"
        assert len(profile.plugins) == 2  # BARCODE + INTENT
        assert len(profile.app_list) == 1
        assert profile.app_list[0]["PACKAGE_NAME"] == "com.test.app"


class TestDatabaseGenerator:
    """Test cases for database generation."""
    
    def test_create_database(self):
        """Test creating a database file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            generator = DataWedgeDBGenerator(output_dir=tmpdir)
            
            config = {
                "PROFILE_NAME": "TestDBProfile",
                "PROFILE_ENABLED": "true",
                "CONFIG_MODE": "CREATE_IF_NOT_EXIST",
                "PLUGIN_CONFIG": [{
                    "PLUGIN_NAME": "BARCODE",
                    "RESET_CONFIG": "true",
                    "PARAM_LIST": {
                        "scanner_input_enabled": "true"
                    }
                }]
            }
            
            db_path = generator.create_profile_db(config, "test_profile.db")
            
            assert os.path.exists(db_path)
            assert db_path.endswith(".db")
    
    def test_read_from_database(self):
        """Test reading a profile from database."""
        with tempfile.TemporaryDirectory() as tmpdir:
            generator = DataWedgeDBGenerator(output_dir=tmpdir)
            
            original_config = {
                "PROFILE_NAME": "ReadTestProfile",
                "PROFILE_ENABLED": "true",
                "PLUGIN_CONFIG": [{
                    "PLUGIN_NAME": "INTENT",
                    "PARAM_LIST": {
                        "intent_output_enabled": "true",
                        "intent_action": "com.test.ACTION"
                    }
                }]
            }
            
            db_path = generator.create_profile_db(original_config)
            read_config = generator.read_profile_from_db(db_path)
            
            assert read_config["PROFILE_NAME"] == "ReadTestProfile"
            assert "PLUGIN_CONFIG" in read_config
    
    def test_profile_summary(self):
        """Test getting profile summary."""
        with tempfile.TemporaryDirectory() as tmpdir:
            generator = DataWedgeDBGenerator(output_dir=tmpdir)
            
            config = {
                "PROFILE_NAME": "SummaryProfile",
                "PLUGIN_CONFIG": [{
                    "PLUGIN_NAME": "BARCODE",
                    "PARAM_LIST": {}
                }],
                "APP_LIST": [{
                    "PACKAGE_NAME": "com.test.app",
                    "ACTIVITY_LIST": ["*"]
                }]
            }
            
            db_path = generator.create_profile_db(config)
            summary = generator.get_profile_summary(db_path)
            
            assert summary["profile_name"] == "SummaryProfile"
            assert summary["plugin_count"] == 1
            assert summary["app_count"] == 1
            assert summary["db_size"] > 0
    
    def test_json_export_import(self):
        """Test exporting to JSON and importing back."""
        with tempfile.TemporaryDirectory() as tmpdir:
            generator = DataWedgeDBGenerator(output_dir=tmpdir)
            
            config = {
                "PROFILE_NAME": "ExportImportProfile",
                "PLUGIN_CONFIG": [{
                    "PLUGIN_NAME": "KEYSTROKE",
                    "PARAM_LIST": {
                        "keystroke_output_enabled": "true"
                    }
                }]
            }
            
            # Create database
            db_path = generator.create_profile_db(config)
            
            # Export to JSON
            json_path = generator.export_to_json(db_path)
            assert os.path.exists(json_path)
            
            # Import from JSON
            new_db_path = generator.import_from_json(json_path, "imported_profile.db")
            assert os.path.exists(new_db_path)
            
            # Verify content
            imported_config = generator.read_profile_from_db(new_db_path)
            assert imported_config["PROFILE_NAME"] == "ExportImportProfile"


class TestCompleteWorkflow:
    """Integration tests for complete workflows."""
    
    def test_end_to_end_profile_creation(self):
        """Test complete profile creation workflow."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Step 1: Parse user config
            parser = DataWedgeParser()
            user_config = {
                "profile_name": "E2EProfile",
                "profile_enabled": True,
                "plugins": [
                    {
                        "name": "BARCODE",
                        "parameters": {
                            "scanner_input_enabled": True,
                            "scanner_selection_by_identifier": "INTERNAL_IMAGER"
                        }
                    },
                    {
                        "name": "INTENT",
                        "parameters": {
                            "intent_output_enabled": True,
                            "intent_action": "com.e2e.test.SCAN",
                            "intent_delivery": 2
                        }
                    }
                ],
                "apps": [
                    {
                        "package_name": "com.e2e.testapp",
                        "activities": ["*"]
                    }
                ]
            }
            
            profile = parser.parse_user_config(user_config)
            
            # Step 2: Validate
            is_valid, errors = profile.validate()
            assert is_valid == True, f"Validation errors: {errors}"
            
            # Step 3: Generate database
            generator = DataWedgeDBGenerator(output_dir=tmpdir)
            bundle = profile.to_intent_bundle()
            db_path = generator.create_profile_db(bundle)
            
            assert os.path.exists(db_path)
            
            # Step 4: Verify database content
            read_config = generator.read_profile_from_db(db_path)
            assert read_config["PROFILE_NAME"] == "E2EProfile"
            assert len(read_config["PLUGIN_CONFIG"]) == 2
            assert len(read_config["APP_LIST"]) == 1
            
            # Step 5: Get summary
            summary = generator.get_profile_summary(db_path)
            assert summary["profile_name"] == "E2EProfile"
            assert summary["plugin_count"] == 2
            assert summary["app_count"] == 1


def run_manual_test():
    """Manual test function for development."""
    print("Running manual tests...")
    
    # Test 1: Create a simple profile
    print("\n1. Creating simple barcode profile...")
    profile = create_barcode_profile(
        profile_name="ManualTestProfile",
        package_name="com.manual.test",
        intent_action="com.manual.test.SCAN"
    )
    print(f"   Created profile: {profile.profile_name}")
    print(f"   Plugins: {len(profile.plugins)}")
    print(f"   Apps: {len(profile.app_list)}")
    
    # Test 2: Validate it
    print("\n2. Validating profile...")
    is_valid, errors = profile.validate()
    print(f"   Valid: {is_valid}")
    if errors:
        print(f"   Errors: {errors}")
    
    # Test 3: Generate database
    print("\n3. Generating database...")
    generator = DataWedgeDBGenerator()
    bundle = profile.to_intent_bundle()
    db_path = generator.create_profile_db(bundle, "manual_test.db")
    print(f"   Database created: {db_path}")
    
    # Test 4: Read it back
    print("\n4. Reading database...")
    read_config = generator.read_profile_from_db(db_path)
    print(f"   Read profile: {read_config.get('PROFILE_NAME')}")
    
    # Test 5: Export to JSON
    print("\n5. Exporting to JSON...")
    json_path = generator.export_to_json(db_path)
    print(f"   JSON exported: {json_path}")
    
    print("\n✅ All manual tests passed!")


if __name__ == "__main__":
    run_manual_test()
