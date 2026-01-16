"""
Enhanced Database Generator Module
Creates DataWedge profile database files matching EXACT Zebra DataWedge schema
Based on analysis of dwprofile_DWDemo 2.db
"""

import sqlite3
import os
import json
from typing import Dict, Any, Optional, List
from datetime import datetime


class DataWedgeDBGenerator:
    """
    Generates DataWedge profile database files (.db format).
    Matches the exact schema used by Zebra DataWedge 15.0
    """
    
    def __init__(self, output_dir: str = None):
        """Initialize the database generator."""
        if output_dir is None:
            output_dir = os.path.join(os.path.dirname(__file__), "..", "data", "generated_profiles")
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def create_profile_db_from_json(self, json_config: Dict[str, Any], 
                                     db_name: Optional[str] = None) -> str:
        """
        Create DataWedge profile database from JSON configuration.
        
        Args:
            json_config: DataWedge JSON configuration (SET_CONFIG format)
            db_name: Optional custom database filename
            
        Returns:
            Path to the created database file
        """
        # Generate database filename
        if db_name is None:
            profile_name = json_config.get("PROFILE_NAME", "profile")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            db_name = f"dwprofile_{profile_name}_{timestamp}.db"
        
        if not db_name.endswith('.db'):
            db_name += '.db'
        
        db_path = os.path.join(self.output_dir, db_name)
        
        # Remove existing database if present
        if os.path.exists(db_path):
            os.remove(db_path)
        
        # Create database and tables
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        try:
            # Create the exact DataWedge schema
            self._create_datawedge_schema(cursor)
            
            # Insert profile data
            profile_id = self._insert_profile_data(cursor, json_config)
            
            # Commit changes
            conn.commit()
            
            print(f"✅ Database created: {db_path}")
            print(f"   Profile ID: {profile_id}")
            
            return db_path
            
        except Exception as e:
            conn.rollback()
            raise Exception(f"Failed to create database: {e}")
        finally:
            conn.close()
    
    def _create_datawedge_schema(self, cursor: sqlite3.Cursor):
        """Create the exact DataWedge profile database schema."""
        
        # android_metadata table
        cursor.execute('''
            CREATE TABLE android_metadata (
                locale TEXT
            )
        ''')
        cursor.execute("INSERT INTO android_metadata VALUES ('en_US')")
        
        # profiles table (main profile information)
        cursor.execute('''
            CREATE TABLE profiles (
                _id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                dw_enabled INTEGER NOT NULL,
                enabled INTEGER NOT NULL,
                deletable INTEGER NOT NULL,
                editable INTEGER NOT NULL
            )
        ''')
        
        # applist table (app associations)
        cursor.execute('''
            CREATE TABLE applist (
                _id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER NOT NULL,
                activity TEXT NOT NULL,
                packagename TEXT NOT NULL,
                FOREIGN KEY (profile_id) REFERENCES profiles(_id)
            )
        ''')
        
        # info table (database metadata)
        cursor.execute('''
            CREATE TABLE info (
                param_id TEXT PRIMARY KEY,
                param_value TEXT NOT NULL
            )
        ''')
        
        # Insert database version info
        cursor.execute("INSERT INTO info VALUES ('db_version', '26')")
        cursor.execute("INSERT INTO info VALUES ('prev_db_version', '26')")
        cursor.execute("INSERT INTO info VALUES ('initial_datawedge_version', '15.0.42')")
        cursor.execute("INSERT INTO info VALUES ('current_datawedge_version', '15.0.42')")
        
        # plugin_input_scanner table
        cursor.execute('''
            CREATE TABLE plugin_input_scanner (
                _id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER NOT NULL,
                plugin_id TEXT,
                device_id TEXT,
                param_id TEXT NOT NULL,
                param_value TEXT,
                scanner_type TEXT,
                display_name TEXT,
                value_name TEXT,
                FOREIGN KEY (profile_id) REFERENCES profiles(_id)
            )
        ''')
        
        # plugin_output_intent table
        cursor.execute('''
            CREATE TABLE plugin_output_intent (
                _id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER NOT NULL,
                plugin_id TEXT,
                param_id TEXT NOT NULL,
                param_value TEXT,
                FOREIGN KEY (profile_id) REFERENCES profiles(_id)
            )
        ''')
        
        # plugin_output_keystroke table
        cursor.execute('''
            CREATE TABLE plugin_output_keystroke (
                _id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER NOT NULL,
                plugin_id TEXT,
                param_id TEXT NOT NULL,
                param_value TEXT,
                FOREIGN KEY (profile_id) REFERENCES profiles(_id)
            )
        ''')
        
        # plugin_output_ip table
        cursor.execute('''
            CREATE TABLE plugin_output_ip (
                _id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER NOT NULL,
                plugin_id TEXT,
                device_id TEXT,
                param_id TEXT NOT NULL,
                param_value TEXT,
                FOREIGN KEY (profile_id) REFERENCES profiles(_id)
            )
        ''')
        
        # plugin_process_bdf table (Basic Data Formatting)
        cursor.execute('''
            CREATE TABLE plugin_process_bdf (
                _id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER NOT NULL,
                plugin_id TEXT,
                param_id TEXT NOT NULL,
                param_value TEXT,
                FOREIGN KEY (profile_id) REFERENCES profiles(_id)
            )
        ''')
        
        # plugin_input_rfid table
        cursor.execute('''
            CREATE TABLE plugin_input_rfid (
                _id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER NOT NULL,
                plugin_id TEXT,
                device_id TEXT,
                param_id TEXT NOT NULL,
                param_value TEXT,
                FOREIGN KEY (profile_id) REFERENCES profiles(_id)
            )
        ''')
        
        # plugin_input_msr table (Magnetic Stripe Reader)
        cursor.execute('''
            CREATE TABLE plugin_input_msr (
                _id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER NOT NULL,
                plugin_id TEXT,
                device_id TEXT,
                param_id TEXT NOT NULL,
                param_value TEXT,
                FOREIGN KEY (profile_id) REFERENCES profiles(_id)
            )
        ''')
        
        # plugin_input_serial table
        cursor.execute('''
            CREATE TABLE plugin_input_serial (
                _id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER NOT NULL,
                plugin_id TEXT,
                device_id TEXT,
                param_id TEXT NOT NULL,
                param_value TEXT,
                param_id_ex TEXT,
                FOREIGN KEY (profile_id) REFERENCES profiles(_id)
            )
        ''')
        
        # plugin_input_voice table
        cursor.execute('''
            CREATE TABLE plugin_input_voice (
                _id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER NOT NULL,
                plugin_id TEXT,
                device_id TEXT,
                param_id TEXT NOT NULL,
                param_value TEXT,
                FOREIGN KEY (profile_id) REFERENCES profiles(_id)
            )
        ''')
        
        # plugin_input_workflow table
        cursor.execute('''
            CREATE TABLE plugin_input_workflow (
                _id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER NOT NULL,
                plugin_id TEXT,
                device_id TEXT,
                param_id TEXT NOT NULL,
                param_value TEXT,
                FOREIGN KEY (profile_id) REFERENCES profiles(_id)
            )
        ''')
        
        # plugin_process_adf table (Advanced Data Formatting)
        cursor.execute('''
            CREATE TABLE plugin_process_adf (
                _id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER NOT NULL,
                plugin_id TEXT,
                device_id TEXT,
                param_id TEXT NOT NULL,
                param_value TEXT,
                FOREIGN KEY (profile_id) REFERENCES profiles(_id)
            )
        ''')
    
    def _insert_profile_data(self, cursor: sqlite3.Cursor, json_config: Dict[str, Any]) -> int:
        """
        Insert profile data from JSON configuration into database.
        
        Args:
            cursor: Database cursor
            json_config: DataWedge JSON configuration
            
        Returns:
            Profile ID
        """
        profile_name = json_config.get("PROFILE_NAME", "GeneratedProfile")
        profile_enabled = json_config.get("PROFILE_ENABLED", "true")
        
        # Convert string boolean to integer
        enabled_int = 1 if str(profile_enabled).lower() == "true" else 0
        
        # Insert into profiles table
        cursor.execute('''
            INSERT INTO profiles (name, dw_enabled, enabled, deletable, editable)
            VALUES (?, ?, ?, ?, ?)
        ''', (profile_name, 1, enabled_int, 1, 1))
        
        profile_id = cursor.lastrowid
        
        # Insert app associations
        app_list = json_config.get("APP_LIST", [])
        if app_list:
            for app in app_list:
                package_name = app.get("PACKAGE_NAME", "*")
                activities = app.get("ACTIVITY_LIST", ["*"])
                
                for activity in activities:
                    cursor.execute('''
                        INSERT INTO applist (profile_id, activity, packagename)
                        VALUES (?, ?, ?)
                    ''', (profile_id, activity, package_name))
        
        # Process plugin configurations
        plugin_config = json_config.get("PLUGIN_CONFIG", {})
        
        # Insert BARCODE plugin parameters
        if "PARAM_LIST" in plugin_config:
            self._insert_barcode_params(cursor, profile_id, plugin_config["PARAM_LIST"])
        
        # Insert INTENT plugin parameters
        if "INTENT" in plugin_config:
            self._insert_intent_params(cursor, profile_id, plugin_config["INTENT"])
        
        # Insert KEYSTROKE plugin parameters
        if "KEYSTROKE" in plugin_config:
            self._insert_keystroke_params(cursor, profile_id, plugin_config["KEYSTROKE"])
        
        # Insert IP plugin parameters
        if "IP" in plugin_config:
            self._insert_ip_params(cursor, profile_id, plugin_config["IP"])
        
        # Insert BDF plugin parameters
        if "BDF" in plugin_config:
            self._insert_bdf_params(cursor, profile_id, plugin_config["BDF"])
        
        return profile_id
    
    def _insert_barcode_params(self, cursor: sqlite3.Cursor, profile_id: int, params: Dict[str, str]):
        """Insert barcode scanner parameters."""
        for param_id, param_value in params.items():
            cursor.execute('''
                INSERT INTO plugin_input_scanner (profile_id, param_id, param_value)
                VALUES (?, ?, ?)
            ''', (profile_id, param_id, str(param_value)))
    
    def _insert_intent_params(self, cursor: sqlite3.Cursor, profile_id: int, params: Dict[str, str]):
        """Insert intent output parameters."""
        for param_id, param_value in params.items():
            if param_id not in ["PLUGIN_NAME", "RESET_CONFIG"]:
                cursor.execute('''
                    INSERT INTO plugin_output_intent (profile_id, param_id, param_value)
                    VALUES (?, ?, ?)
                ''', (profile_id, param_id, str(param_value)))
    
    def _insert_keystroke_params(self, cursor: sqlite3.Cursor, profile_id: int, params: Dict[str, str]):
        """Insert keystroke output parameters."""
        for param_id, param_value in params.items():
            if param_id not in ["PLUGIN_NAME", "RESET_CONFIG"]:
                cursor.execute('''
                    INSERT INTO plugin_output_keystroke (profile_id, param_id, param_value)
                    VALUES (?, ?, ?)
                ''', (profile_id, param_id, str(param_value)))
    
    def _insert_ip_params(self, cursor: sqlite3.Cursor, profile_id: int, params: Dict[str, str]):
        """Insert IP output parameters."""
        for param_id, param_value in params.items():
            if param_id not in ["PLUGIN_NAME", "RESET_CONFIG"]:
                cursor.execute('''
                    INSERT INTO plugin_output_ip (profile_id, param_id, param_value, device_id)
                    VALUES (?, ?, ?, ?)
                ''', (profile_id, param_id, str(param_value), ''))
    
    def _insert_bdf_params(self, cursor: sqlite3.Cursor, profile_id: int, params: Dict[str, str]):
        """Insert Basic Data Formatting parameters."""
        # BDF parameters are associated with output plugins
        plugin_id = 'plugin_output_keystroke'  # Default association
        
        for param_id, param_value in params.items():
            if param_id not in ["PLUGIN_NAME", "RESET_CONFIG"]:
                cursor.execute('''
                    INSERT INTO plugin_process_bdf (profile_id, plugin_id, param_id, param_value)
                    VALUES (?, ?, ?, ?)
                ''', (profile_id, plugin_id, param_id, str(param_value)))
    
    def get_profile_summary(self, db_path: str) -> Dict[str, Any]:
        """Get summary information about a profile database."""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        try:
            # Get profile info
            cursor.execute("SELECT _id, name, enabled FROM profiles LIMIT 1")
            profile = cursor.fetchone()
            
            if not profile:
                return {"error": "No profile found"}
            
            profile_id, profile_name, enabled = profile
            
            # Get app associations
            cursor.execute("SELECT packagename, activity FROM applist WHERE profile_id = ?", (profile_id,))
            apps = [{"package": row[0], "activity": row[1]} for row in cursor.fetchall()]
            
            # Count parameters
            tables = [
                'plugin_input_scanner',
                'plugin_output_intent',
                'plugin_output_keystroke',
                'plugin_output_ip',
                'plugin_process_bdf'
            ]
            
            param_counts = {}
            for table in tables:
                cursor.execute(f"SELECT COUNT(*) FROM {table} WHERE profile_id = ?", (profile_id,))
                count = cursor.fetchone()[0]
                param_counts[table] = count
            
            return {
                "profile_name": profile_name,
                "enabled": bool(enabled),
                "apps": apps,
                "parameter_counts": param_counts,
                "total_parameters": sum(param_counts.values())
            }
            
        finally:
            conn.close()
    
    def export_db_to_json(self, db_path: str) -> Dict[str, Any]:
        """Export database back to JSON format."""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        try:
            # Get profile info
            cursor.execute("SELECT name, enabled FROM profiles LIMIT 1")
            profile = cursor.fetchone()
            
            if not profile:
                raise Exception("No profile found in database")
            
            profile_name, enabled = profile
            profile_id = 1  # Assuming first profile
            
            json_config = {
                "PROFILE_NAME": profile_name,
                "PROFILE_ENABLED": "true" if enabled else "false",
                "CONFIG_MODE": "CREATE_IF_NOT_EXIST",
                "PLUGIN_CONFIG": {},
                "APP_LIST": []
            }
            
            # Export app associations
            cursor.execute("SELECT packagename, activity FROM applist WHERE profile_id = ?", (profile_id,))
            apps_dict = {}
            for package, activity in cursor.fetchall():
                if package not in apps_dict:
                    apps_dict[package] = []
                apps_dict[package].append(activity)
            
            for package, activities in apps_dict.items():
                json_config["APP_LIST"].append({
                    "PACKAGE_NAME": package,
                    "ACTIVITY_LIST": activities
                })
            
            # Export scanner parameters
            cursor.execute("SELECT param_id, param_value FROM plugin_input_scanner WHERE profile_id = ?", (profile_id,))
            barcode_params = {row[0]: row[1] for row in cursor.fetchall()}
            if barcode_params:
                json_config["PLUGIN_CONFIG"]["PARAM_LIST"] = barcode_params
            
            # Export intent parameters
            cursor.execute("SELECT param_id, param_value FROM plugin_output_intent WHERE profile_id = ?", (profile_id,))
            intent_params = {row[0]: row[1] for row in cursor.fetchall()}
            if intent_params:
                intent_params["PLUGIN_NAME"] = "INTENT"
                intent_params["RESET_CONFIG"] = "false"
                json_config["PLUGIN_CONFIG"]["INTENT"] = intent_params
            
            return json_config
            
        finally:
            conn.close()


# Example usage and testing
if __name__ == "__main__":
    print("Testing Enhanced DataWedge DB Generator...")
    
    # Sample JSON configuration
    sample_json = {
        "PROFILE_NAME": "TestProfile",
        "PROFILE_ENABLED": "true",
        "CONFIG_MODE": "CREATE_IF_NOT_EXIST",
        "PLUGIN_CONFIG": {
            "PARAM_LIST": {
                "scanner_input_enabled": "true",
                "scanner_selection": "auto",
                "decoder_code128": "true",
                "decoder_ean13": "true"
            },
            "INTENT": {
                "PLUGIN_NAME": "INTENT",
                "RESET_CONFIG": "false",
                "intent_output_enabled": "true",
                "intent_action": "com.test.SCAN",
                "intent_delivery": "2"
            }
        },
        "APP_LIST": [
            {
                "PACKAGE_NAME": "com.test.app",
                "ACTIVITY_LIST": ["*"]
            }
        ]
    }
    
    # Create generator
    generator = DataWedgeDBGenerator()
    
    # Generate database
    print("\n📄 Generating database from JSON...")
    db_path = generator.create_profile_db_from_json(sample_json)
    
    # Get summary
    print("\n📊 Profile Summary:")
    summary = generator.get_profile_summary(db_path)
    print(json.dumps(summary, indent=2))
