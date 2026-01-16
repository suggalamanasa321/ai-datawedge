"""
Database Generator Module
Creates DataWedge profile database files compatible with DataWedge format.
"""

import sqlite3
import os
import json
from typing import Dict, Any, Optional
from datetime import datetime
import hashlib


class DataWedgeDBGenerator:
    """
    Generates DataWedge profile database files (.db format).
    These databases match the structure of DataWedge profile databases.
    """
    
    def __init__(self, output_dir: str = "./data/generated_profiles"):
        """
        Initialize the database generator.
        
        Args:
            output_dir: Directory to save generated database files
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def create_profile_db(self, profile_config: Dict[str, Any], 
                          db_name: Optional[str] = None) -> str:
        """
        Create a DataWedge profile database file.
        
        Args:
            profile_config: Complete profile configuration dictionary
            db_name: Optional custom database filename
            
        Returns:
            Path to the created database file
        """
        # Generate database filename
        if db_name is None:
            profile_name = profile_config.get("PROFILE_NAME", "profile")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            db_name = f"dwprofile_{profile_name}_{timestamp}.db"
        
        db_path = os.path.join(self.output_dir, db_name)
        
        # Remove existing database if present
        if os.path.exists(db_path):
            os.remove(db_path)
        
        # Create database and tables
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Create the profile schema
        self._create_schema(cursor)
        
        # Insert profile data
        self._insert_profile_data(cursor, profile_config)
        
        # Commit and close
        conn.commit()
        conn.close()
        
        return db_path
    
    def _create_schema(self, cursor: sqlite3.Cursor):
        """Create the DataWedge profile database schema."""
        
        # Profile metadata table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS profile_meta (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_name TEXT NOT NULL UNIQUE,
                profile_enabled INTEGER DEFAULT 1,
                config_mode TEXT DEFAULT 'CREATE_IF_NOT_EXIST',
                created_timestamp TEXT,
                modified_timestamp TEXT,
                version TEXT DEFAULT '1.0'
            )
        ''')
        
        # Plugins configuration table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS plugin_config (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER,
                plugin_name TEXT NOT NULL,
                reset_config INTEGER DEFAULT 0,
                output_plugin_name TEXT,
                config_json TEXT,
                FOREIGN KEY (profile_id) REFERENCES profile_meta(id)
            )
        ''')
        
        # Plugin parameters table (detailed parameter storage)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS plugin_parameters (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                plugin_config_id INTEGER,
                parameter_name TEXT NOT NULL,
                parameter_value TEXT,
                parameter_type TEXT DEFAULT 'string',
                FOREIGN KEY (plugin_config_id) REFERENCES plugin_config(id)
            )
        ''')
        
        # Application associations table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS app_associations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER,
                package_name TEXT NOT NULL,
                activity_list TEXT,
                FOREIGN KEY (profile_id) REFERENCES profile_meta(id)
            )
        ''')
        
        # DCP configuration table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS dcp_config (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER,
                config_json TEXT,
                FOREIGN KEY (profile_id) REFERENCES profile_meta(id)
            )
        ''')
        
        # EKB configuration table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ekb_config (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER,
                config_json TEXT,
                FOREIGN KEY (profile_id) REFERENCES profile_meta(id)
            )
        ''')
        
        # Configuration history table (for tracking changes)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS config_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER,
                change_timestamp TEXT,
                change_description TEXT,
                config_snapshot TEXT,
                FOREIGN KEY (profile_id) REFERENCES profile_meta(id)
            )
        ''')
    
    def _insert_profile_data(self, cursor: sqlite3.Cursor, 
                            profile_config: Dict[str, Any]):
        """Insert profile configuration data into the database."""
        
        timestamp = datetime.now().isoformat()
        
        # Insert profile metadata
        profile_name = profile_config.get("PROFILE_NAME", "UnnamedProfile")
        profile_enabled = 1 if profile_config.get("PROFILE_ENABLED", "true") == "true" else 0
        config_mode = profile_config.get("CONFIG_MODE", "CREATE_IF_NOT_EXIST")
        
        cursor.execute('''
            INSERT INTO profile_meta (profile_name, profile_enabled, config_mode, 
                                     created_timestamp, modified_timestamp)
            VALUES (?, ?, ?, ?, ?)
        ''', (profile_name, profile_enabled, config_mode, timestamp, timestamp))
        
        profile_id = cursor.lastrowid
        
        # Insert plugin configurations
        if "PLUGIN_CONFIG" in profile_config:
            plugins = profile_config["PLUGIN_CONFIG"]
            if not isinstance(plugins, list):
                plugins = [plugins]
            
            for plugin in plugins:
                self._insert_plugin(cursor, profile_id, plugin)
        
        # Insert app associations
        if "APP_LIST" in profile_config:
            apps = profile_config["APP_LIST"]
            for app in apps:
                package_name = app.get("PACKAGE_NAME", "*")
                activity_list = json.dumps(app.get("ACTIVITY_LIST", ["*"]))
                
                cursor.execute('''
                    INSERT INTO app_associations (profile_id, package_name, activity_list)
                    VALUES (?, ?, ?)
                ''', (profile_id, package_name, activity_list))
        
        # Insert DCP config if present
        if "DCP" in profile_config:
            dcp_json = json.dumps(profile_config["DCP"])
            cursor.execute('''
                INSERT INTO dcp_config (profile_id, config_json)
                VALUES (?, ?)
            ''', (profile_id, dcp_json))
        
        # Insert EKB config if present
        if "EKB" in profile_config:
            ekb_json = json.dumps(profile_config["EKB"])
            cursor.execute('''
                INSERT INTO ekb_config (profile_id, config_json)
                VALUES (?, ?)
            ''', (profile_id, ekb_json))
        
        # Insert initial history entry
        config_snapshot = json.dumps(profile_config, indent=2)
        cursor.execute('''
            INSERT INTO config_history (profile_id, change_timestamp, 
                                       change_description, config_snapshot)
            VALUES (?, ?, ?, ?)
        ''', (profile_id, timestamp, "Profile created", config_snapshot))
    
    def _insert_plugin(self, cursor: sqlite3.Cursor, profile_id: int, 
                      plugin_config: Dict[str, Any]):
        """Insert a plugin configuration."""
        
        plugin_name = plugin_config.get("PLUGIN_NAME", "UNKNOWN")
        reset_config = 1 if plugin_config.get("RESET_CONFIG", "false") == "true" else 0
        output_plugin = plugin_config.get("OUTPUT_PLUGIN_NAME")
        config_json = json.dumps(plugin_config)
        
        cursor.execute('''
            INSERT INTO plugin_config (profile_id, plugin_name, reset_config, 
                                     output_plugin_name, config_json)
            VALUES (?, ?, ?, ?, ?)
        ''', (profile_id, plugin_name, reset_config, output_plugin, config_json))
        
        plugin_config_id = cursor.lastrowid
        
        # Insert individual parameters
        param_list = plugin_config.get("PARAM_LIST", {})
        if isinstance(param_list, dict):
            for param_name, param_value in param_list.items():
                param_type = self._infer_param_type(param_value)
                param_value_str = str(param_value) if not isinstance(param_value, str) else param_value
                
                cursor.execute('''
                    INSERT INTO plugin_parameters (plugin_config_id, parameter_name, 
                                                  parameter_value, parameter_type)
                    VALUES (?, ?, ?, ?)
                ''', (plugin_config_id, param_name, param_value_str, param_type))
    
    def _infer_param_type(self, value: Any) -> str:
        """Infer the parameter type from its value."""
        if isinstance(value, bool) or value in ["true", "false"]:
            return "boolean"
        elif isinstance(value, int) or (isinstance(value, str) and value.isdigit()):
            return "integer"
        elif isinstance(value, float):
            return "float"
        elif isinstance(value, dict):
            return "object"
        elif isinstance(value, list):
            return "array"
        else:
            return "string"
    
    def read_profile_from_db(self, db_path: str) -> Dict[str, Any]:
        """
        Read a profile configuration from a database file.
        
        Args:
            db_path: Path to the database file
            
        Returns:
            Profile configuration dictionary
        """
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Read profile metadata
        cursor.execute('SELECT * FROM profile_meta LIMIT 1')
        profile_row = cursor.fetchone()
        
        if not profile_row:
            conn.close()
            return {}
        
        profile_config = {
            "PROFILE_NAME": profile_row["profile_name"],
            "PROFILE_ENABLED": "true" if profile_row["profile_enabled"] else "false",
            "CONFIG_MODE": profile_row["config_mode"]
        }
        
        profile_id = profile_row["id"]
        
        # Read plugins
        cursor.execute('SELECT * FROM plugin_config WHERE profile_id = ?', (profile_id,))
        plugins = []
        for plugin_row in cursor.fetchall():
            plugin = json.loads(plugin_row["config_json"])
            plugins.append(plugin)
        
        if plugins:
            profile_config["PLUGIN_CONFIG"] = plugins
        
        # Read app associations
        cursor.execute('SELECT * FROM app_associations WHERE profile_id = ?', (profile_id,))
        apps = []
        for app_row in cursor.fetchall():
            app = {
                "PACKAGE_NAME": app_row["package_name"],
                "ACTIVITY_LIST": json.loads(app_row["activity_list"])
            }
            apps.append(app)
        
        if apps:
            profile_config["APP_LIST"] = apps
        
        # Read DCP config
        cursor.execute('SELECT * FROM dcp_config WHERE profile_id = ?', (profile_id,))
        dcp_row = cursor.fetchone()
        if dcp_row:
            profile_config["DCP"] = json.loads(dcp_row["config_json"])
        
        # Read EKB config
        cursor.execute('SELECT * FROM ekb_config WHERE profile_id = ?', (profile_id,))
        ekb_row = cursor.fetchone()
        if ekb_row:
            profile_config["EKB"] = json.loads(ekb_row["config_json"])
        
        conn.close()
        return profile_config
    
    def get_profile_summary(self, db_path: str) -> Dict[str, Any]:
        """
        Get a summary of a profile without loading all details.
        
        Args:
            db_path: Path to the database file
            
        Returns:
            Summary dictionary with key information
        """
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Get profile info
        cursor.execute('SELECT * FROM profile_meta LIMIT 1')
        profile = cursor.fetchone()
        
        if not profile:
            conn.close()
            return {}
        
        profile_id = profile["id"]
        
        # Count plugins
        cursor.execute('SELECT COUNT(*) as count FROM plugin_config WHERE profile_id = ?', 
                      (profile_id,))
        plugin_count = cursor.fetchone()["count"]
        
        # Count apps
        cursor.execute('SELECT COUNT(*) as count FROM app_associations WHERE profile_id = ?', 
                      (profile_id,))
        app_count = cursor.fetchone()["count"]
        
        summary = {
            "profile_name": profile["profile_name"],
            "enabled": bool(profile["profile_enabled"]),
            "config_mode": profile["config_mode"],
            "created": profile["created_timestamp"],
            "modified": profile["modified_timestamp"],
            "plugin_count": plugin_count,
            "app_count": app_count,
            "db_path": db_path,
            "db_size": os.path.getsize(db_path) if os.path.exists(db_path) else 0
        }
        
        conn.close()
        return summary
    
    def export_to_json(self, db_path: str, output_path: Optional[str] = None) -> str:
        """
        Export a database profile to JSON format.
        
        Args:
            db_path: Path to the database file
            output_path: Optional path for JSON output
            
        Returns:
            Path to the exported JSON file
        """
        profile_config = self.read_profile_from_db(db_path)
        
        if output_path is None:
            base_name = os.path.splitext(os.path.basename(db_path))[0]
            output_path = os.path.join(self.output_dir, f"{base_name}.json")
        
        with open(output_path, 'w') as f:
            json.dump(profile_config, f, indent=2)
        
        return output_path
    
    def import_from_json(self, json_path: str, db_name: Optional[str] = None) -> str:
        """
        Import a profile from JSON format and create a database.
        
        Args:
            json_path: Path to the JSON file
            db_name: Optional database filename
            
        Returns:
            Path to the created database file
        """
        with open(json_path, 'r') as f:
            profile_config = json.load(f)
        
        return self.create_profile_db(profile_config, db_name)


def generate_profile_hash(profile_config: Dict[str, Any]) -> str:
    """
    Generate a unique hash for a profile configuration.
    Useful for detecting changes or duplicates.
    
    Args:
        profile_config: Profile configuration dictionary
        
    Returns:
        SHA256 hash string
    """
    config_str = json.dumps(profile_config, sort_keys=True)
    return hashlib.sha256(config_str.encode()).hexdigest()
