"""
DataWedge Database Generator - Matches Actual DataWedge Schema
Creates .db files compatible with Zebra DataWedge based on real database structure
"""

import sqlite3
import os
import json
from typing import Dict, Any, Optional, List
from datetime import datetime


class DataWedgeDBGenerator:
    """
    Generates DataWedge profile database files matching the exact schema
    used by Zebra DataWedge (analyzed from dwprofile_DWDemo 2.db)
    """
    
    def __init__(self, output_dir: str = None):
        """Initialize the database generator."""
        if output_dir is None:
            output_dir = os.path.join(os.path.dirname(__file__), "..", "data", "generated_profiles")
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def create_profile_db(self, config: Dict[str, Any], db_name: Optional[str] = None) -> str:
        """
        Create a DataWedge profile database file from configuration.
        
        Args:
            config: Configuration dictionary (can be from chatbot or JSON formatter)
            db_name: Optional custom database filename
            
        Returns:
            Path to the created database file
        """
        # Determine profile name
        profile_name = config.get("profile_name") or config.get("PROFILE_NAME", "GeneratedProfile")
        
        # Generate database filename
        if db_name is None:
            # timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            db_name = f"dwprofile_{profile_name}.db"
        
        if not db_name.endswith('.db'):
            db_name += '.db'
        
        db_path = os.path.join(self.output_dir, db_name)
        
        # Remove existing database if present
        if os.path.exists(db_path):
            os.remove(db_path)
        
        # Create database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        try:
            # Create schema matching DataWedge structure
            self._create_schema(cursor)
            
            # Insert profile data
            profile_id = self._insert_profile_data(cursor, config, profile_name)
            
            # Commit changes
            conn.commit()
            
            print(f"✅ Database created: {db_path}")
            return db_path
            
        except Exception as e:
            conn.rollback()
            raise Exception(f"Failed to create database: {e}")
        finally:
            conn.close()
    
    def _create_schema(self, cursor: sqlite3.Cursor):
        """Create the complete DataWedge database schema."""
        
        # Android metadata
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS android_metadata (
                locale text
            )
        ''')
        cursor.execute("INSERT INTO android_metadata (locale) VALUES ('en_US')")

        #ADF rules table

        cursor.execute('''
                       CREATE TABLE IF NOT EXISTS adf_rules (
                       _id integer primary key autoincrement,
                        profile_id integer not null, 
                       plugin_id text not null, 
                       name text not null, 
                       priority integer not null, 
                       enabled boolean not null,
                       alldevices boolean not null, 
                       string text not null, 
                       string_pos integer not null, 
                       string_len integer not null
                       )
                    ''')
        # settings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                _id integer primary key autoincrement,
                param_id text not null, 
                param_value text)
        ''')
        
        # Profiles table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS profiles (
                _id integer primary key autoincrement,
                name text not null,
                dw_enabled boolean not null DEFAULT 1,
                enabled boolean not null DEFAULT 1,
                deletable boolean not null DEFAULT 1,
                editable boolean not null DEFAULT 1
            )
        ''')
        
        # App list table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS applist (
                _id integer primary key autoincrement,
                profile_id integer not null,
                activity text not null,
                packagename text not null,
                FOREIGN KEY (profile_id) REFERENCES profiles(_id)
            )
        ''')
        
        # Info table (database metadata)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS info (
                param_id text primary key,
                param_value text not null
            )
        ''')

        #plugins table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS plugins (
                _id integer,
                plugin_id text not null
            )
        ''')
 
        #token_selection table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS token_selection (
                _id integer,
                profile_id integer not null,
                plugin_id integer not null,
                name text not null,
                priority integer not null,
                enabled boolean not null,
                alldevices boolean not null
                )
        ''')
 
        #plugin_process_token table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS plugin_process_token (
                _id integer ,
                profile_id integer not null,
                plugin_id text,
                device_id text,
                param_id text not null,
                param_value text
                )
        ''')
        
        
        # Insert database version info
        cursor.execute("INSERT INTO info (param_id, param_value) VALUES ('db_version', '26')")
        cursor.execute("INSERT INTO info (param_id, param_value) VALUES ('initial_datawedge_version', '15.0.42')")
        
        # Scanner input plugin table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS plugin_input_scanner (
                _id integer primary key autoincrement,
                profile_id integer not null,
                plugin_id text,
                device_id text,
                param_id text not null,
                param_value text,
                scanner_type text,
                display_name text,
                value_name text,
                FOREIGN KEY (profile_id) REFERENCES profiles(_id)
            )
        ''')

        
        # Intent output plugin table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS plugin_output_intent (
                _id integer primary key autoincrement,
                profile_id integer not null,
                plugin_id text,
                param_id text not null,
                param_value text,
                FOREIGN KEY (profile_id) REFERENCES profiles(_id)
            )
        ''')
        
        # Keystroke output plugin table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS plugin_output_keystroke (
                _id integer primary key autoincrement,
                profile_id integer not null,
                plugin_id text,
                param_id text not null,
                param_value text,
                FOREIGN KEY (profile_id) REFERENCES profiles(_id)
            )
        ''')
        
        # IP output plugin table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS plugin_output_ip (
                _id integer primary key autoincrement,
                profile_id integer not null,
                plugin_id text,
                device_id text,
                param_id text not null,
                param_value text,
                FOREIGN KEY (profile_id) REFERENCES profiles(_id)
            )
        ''')
        
        # BDF (Basic Data Formatting) plugin table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS plugin_process_bdf (
                _id integer primary key autoincrement,
                profile_id integer not null,
                plugin_id text,
                param_id text not null,
                param_value text,
                FOREIGN KEY (profile_id) REFERENCES profiles(_id)
            )
        ''')
        
        # MSR (Magnetic Stripe Reader) input plugin table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS plugin_input_msr (
                _id integer primary key autoincrement,
                profile_id integer not null,
                plugin_id text,
                device_id text,
                param_id text not null,
                param_value text,
                FOREIGN KEY (profile_id) REFERENCES profiles(_id)
            )
        ''')
        
        # RFID input plugin table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS plugin_input_rfid (
                _id integer primary key autoincrement,
                profile_id integer not null,
                plugin_id text,
                device_id text,
                param_id text not null,
                param_value text,
                FOREIGN KEY (profile_id) REFERENCES profiles(_id)
            )
        ''')
        
        # Serial input plugin table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS plugin_input_serial (
                _id integer primary key autoincrement,
                profile_id integer not null,
                plugin_id text,
                device_id text,
                param_id text not null,
                param_value text,
                param_id_ex text,
                FOREIGN KEY (profile_id) REFERENCES profiles(_id)
            )
        ''')
        
        # Voice input plugin table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS plugin_input_voice (
                _id integer primary key autoincrement,
                profile_id integer not null,
                plugin_id text,
                device_id text,
                param_id text not null,
                param_value text,
                FOREIGN KEY (profile_id) REFERENCES profiles(_id)
            )
        ''')
        
        # Workflow input plugin table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS plugin_input_workflow (
                _id integer primary key autoincrement,
                profile_id integer not null,
                plugin_id text,
                device_id text,
                param_id text not null,
                param_value text,
                FOREIGN KEY (profile_id) REFERENCES profiles(_id)
            )
        ''')
        
        # ADF (Advanced Data Formatting) plugin table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS plugin_process_adf (
                _id integer primary key autoincrement,
                profile_id integer not null,
                plugin_id text,
                device_id text,
                param_id text not null,
                param_value text,
                FOREIGN KEY (profile_id) REFERENCES profiles(_id)
            )
        ''')
        
        # SSB (SimulScan) plugin table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS plugin_input_ssb (
                _id integer primary key autoincrement,
                profile_id integer not null,
                plugin_id text,
                device_id text,
                param_id text not null,
                param_value text,
                FOREIGN KEY (profile_id) REFERENCES profiles(_id)
            )
        ''')
    
    def _insert_profile_data(self, cursor: sqlite3.Cursor, config: Dict[str, Any], profile_name: str) -> int:
        """
        Insert profile data into database tables based on configuration.
        
        Args:
            cursor: Database cursor
            config: Configuration dictionary
            profile_name: Name of the profile
            
        Returns:
            profile_id: ID of the inserted profile
        """
        # Insert profile metadata
        profile_enabled = config.get("profile_enabled", config.get("PROFILE_ENABLED", True))
        if isinstance(profile_enabled, str):
            profile_enabled = 1 if profile_enabled.lower() == "true" else 0
        else:
            profile_enabled = 1 if profile_enabled else 0
        
        cursor.execute('''
            INSERT INTO profiles (name, dw_enabled, enabled, deletable, editable)
            VALUES (?, ?, ?, ?, ?)
        ''', (profile_name, 1, profile_enabled, 1, 1))
        
        profile_id = cursor.lastrowid
        
        # Insert app associations
        self._insert_app_associations(cursor, profile_id, config)
        
        # Insert plugin configurations
        self._insert_plugin_configs(cursor, profile_id, config)
        
        return profile_id
    
    def _insert_app_associations(self, cursor: sqlite3.Cursor, profile_id: int, config: Dict[str, Any]):
        """Insert app associations into applist table."""
        
        # Get app list from config (supports both formats)
        apps = config.get("apps", config.get("APP_LIST", []))
        
        if not apps:
            # Default: associate with all apps
            cursor.execute('''
                INSERT INTO applist (profile_id, activity, packagename)
                VALUES (?, ?, ?)
            ''', (profile_id, '*', '*'))
        else:
            for app in apps:
                package_name = app.get("package_name", app.get("PACKAGE_NAME", "*"))
                activities = app.get("activities", app.get("ACTIVITY_LIST", ["*"]))
                
                # Insert each activity
                for activity in activities:
                    cursor.execute('''
                        INSERT INTO applist (profile_id, activity, packagename)
                        VALUES (?, ?, ?)
                    ''', (profile_id, activity, package_name))
    
    def _insert_plugin_configs(self, cursor: sqlite3.Cursor, profile_id: int, config: Dict[str, Any]):
        """Insert all plugin configurations into their respective tables."""
        
        # Get plugins from config (supports both chatbot and JSON formatter formats)
        plugins = config.get("plugins", [])
        
        # If using PLUGIN_CONFIG format (from JSON formatter)
        if "PLUGIN_CONFIG" in config:
            plugin_config = config["PLUGIN_CONFIG"]
            
            # Handle BARCODE plugin
            if "PARAM_LIST" in plugin_config:
                self._insert_barcode_params(cursor, profile_id, plugin_config["PARAM_LIST"])
            
            # Handle INTENT plugin
            if "INTENT" in plugin_config:
                self._insert_intent_params(cursor, profile_id, plugin_config["INTENT"])
            
            # Handle KEYSTROKE plugin
            if "KEYSTROKE" in plugin_config:
                self._insert_keystroke_params(cursor, profile_id, plugin_config["KEYSTROKE"])
            
            # Handle IP plugin
            if "IP" in plugin_config:
                self._insert_ip_params(cursor, profile_id, plugin_config["IP"])
            
            # Handle BDF plugin
            if "BDF" in plugin_config:
                self._insert_bdf_params(cursor, profile_id, plugin_config["BDF"])
        
        # Handle plugins list format (from chatbot)
        for plugin in plugins:
            plugin_name = plugin.get("name", "").upper()
            params = plugin.get("parameters", {})
            
            if plugin_name == "BARCODE":
                self._insert_barcode_params(cursor, profile_id, params)
            elif plugin_name == "INTENT":
                self._insert_intent_params(cursor, profile_id, params)
            elif plugin_name == "KEYSTROKE":
                self._insert_keystroke_params(cursor, profile_id, params)
            elif plugin_name == "IP":
                self._insert_ip_params(cursor, profile_id, params)
            elif plugin_name == "BDF":
                self._insert_bdf_params(cursor, profile_id, params)
            elif plugin_name == "MSR":
                self._insert_msr_params(cursor, profile_id, params)
            elif plugin_name == "RFID":
                self._insert_rfid_params(cursor, profile_id, params)
            elif plugin_name == "SERIAL":
                self._insert_serial_params(cursor, profile_id, params)
            elif plugin_name == "WORKFLOW":
                self._insert_workflow_params(cursor, profile_id, params)
    
    def _insert_barcode_params(self, cursor: sqlite3.Cursor, profile_id: int, params: Dict[str, Any]):
        """Insert barcode scanner parameters into plugin_input_scanner table."""
        
        # Convert boolean strings to "true"/"false"
        def convert_value(val):
            if isinstance(val, bool):
                return "true" if val else "false"
            elif isinstance(val, str) and val.lower() in ["true", "false"]:
                return val.lower()
            return str(val)
        
        # Scanner input enabled (always first)
        scanner_enabled = params.get("scanner_input_enabled", "true")
        cursor.execute('''
            INSERT INTO plugin_input_scanner (profile_id, plugin_id, device_id, param_id, param_value)
            VALUES (?, NULL, '', 'scanner_input_enabled', ?)
        ''', (profile_id, convert_value(scanner_enabled)))
        
        # Scanner selection
        scanner_selection = params.get("scanner_selection", "auto")
        cursor.execute('''
            INSERT INTO plugin_input_scanner (profile_id, plugin_id, device_id, param_id, param_value)
            VALUES (?, NULL, '', 'scanner_selection', ?)
        ''', (profile_id, convert_value(scanner_selection)))
        
        # Scanner type/identifier
        scanner_type = params.get("scanner_selection_by_identifier", "INTERNAL_IMAGER")
        cursor.execute('''
            INSERT INTO plugin_input_scanner (profile_id, plugin_id, device_id, param_id, param_value, scanner_type)
            VALUES (?, NULL, '', 'current-device-id', '1', ?)
        ''', (profile_id, scanner_type))
        
        # Insert decoder parameters
        decoder_params = {
            "decoder_code39": params.get("decoder_code39", "true"),
            "decoder_code128": params.get("decoder_code128", "true"),
            "decoder_ean8": params.get("decoder_ean8", "true"),
            "decoder_ean13": params.get("decoder_ean13", "true"),
            "decoder_upca": params.get("decoder_upca", "true"),
            "decoder_upce": params.get("decoder_upce", "true"),
            "decoder_qrcode": params.get("decoder_qrcode", "true"),
            "decoder_pdf417": params.get("decoder_pdf417", "true"),
            "decoder_datamatrix": params.get("decoder_datamatrix", "true"),
            "decoder_aztec": params.get("decoder_aztec", "false"),
            "decoder_gs1_databar": params.get("decoder_gs1_databar", "false"),
        }
        
        for decoder_id, decoder_value in decoder_params.items():
            cursor.execute('''
                INSERT INTO plugin_input_scanner (profile_id, plugin_id, device_id, param_id, param_value)
                VALUES (?, NULL, '', ?, ?)
            ''', (profile_id, decoder_id, convert_value(decoder_value)))
    
    def _insert_intent_params(self, cursor: sqlite3.Cursor, profile_id: int, params: Dict[str, Any]):
        """Insert intent output parameters into plugin_output_intent table."""
        
        def convert_value(val):
            if isinstance(val, bool):
                return "true" if val else "false"
            return str(val)
        
        # Intent output enabled
        intent_enabled = params.get("intent_output_enabled", "true")
        cursor.execute('''
            INSERT INTO plugin_output_intent (profile_id, plugin_id, param_id, param_value)
            VALUES (?, NULL, 'intent_output_enabled', ?)
        ''', (profile_id, convert_value(intent_enabled)))
        
        # Intent action
        intent_action = params.get("intent_action", "com.example.ACTION")
        cursor.execute('''
            INSERT INTO plugin_output_intent (profile_id, plugin_id, param_id, param_value)
            VALUES (?, NULL, 'intent_action', ?)
        ''', (profile_id, intent_action))
        
        # Intent category
        intent_category = params.get("intent_category", "android.intent.category.DEFAULT")
        cursor.execute('''
            INSERT INTO plugin_output_intent (profile_id, plugin_id, param_id, param_value)
            VALUES (?, NULL, 'intent_category', ?)
        ''', (profile_id, intent_category))
        
        # Intent delivery
        intent_delivery = params.get("intent_delivery", "2")
        cursor.execute('''
            INSERT INTO plugin_output_intent (profile_id, plugin_id, param_id, param_value)
            VALUES (?, NULL, 'intent_delivery', ?)
        ''', (profile_id, convert_value(intent_delivery)))
    
    def _insert_keystroke_params(self, cursor: sqlite3.Cursor, profile_id: int, params: Dict[str, Any]):
        """Insert keystroke output parameters into plugin_output_keystroke table."""
        
        def convert_value(val):
            if isinstance(val, bool):
                return "true" if val else "false"
            return str(val)
        
        # Keystroke enabled (ime_output_enabled in DB)
        keystroke_enabled = params.get("keystroke_output_enabled", "false")
        cursor.execute('''
            INSERT INTO plugin_output_keystroke (profile_id, plugin_id, param_id, param_value)
            VALUES (?, NULL, 'ime_output_enabled', ?)
        ''', (profile_id, convert_value(keystroke_enabled)))
        
        # Action char mapping: NONE=-1, TAB=9, LF=10, CR=13
        action_char_map = {"NONE": "-1", "TAB": "9", "LF": "10", "CR": "13", "-1": "-1"}
        action_char = params.get("keystroke_action_char", "NONE")
        action_char_value = action_char_map.get(action_char, "-1")
        
        cursor.execute('''
            INSERT INTO plugin_output_keystroke (profile_id, plugin_id, param_id, param_value)
            VALUES (?, NULL, 'keystroke_action_char', ?)
        ''', (profile_id, action_char_value))
    
    def _insert_ip_params(self, cursor: sqlite3.Cursor, profile_id: int, params: Dict[str, Any]):
        """Insert IP output parameters into plugin_output_ip table."""
        
        def convert_value(val):
            if isinstance(val, bool):
                return "true" if val else "false"
            return str(val)
        
        # IP output enabled
        ip_enabled = params.get("ip_output_enabled", "false")
        cursor.execute('''
            INSERT INTO plugin_output_ip (profile_id, plugin_id, device_id, param_id, param_value)
            VALUES (?, NULL, NULL, 'ip_output_enabled', ?)
        ''', (profile_id, convert_value(ip_enabled)))
        
        # IP protocol
        ip_protocol = params.get("ip_output_protocol", "TCP")
        cursor.execute('''
            INSERT INTO plugin_output_ip (profile_id, plugin_id, device_id, param_id, param_value)
            VALUES (?, NULL, NULL, 'ip_output_protocol', ?)
        ''', (profile_id, ip_protocol))
        
        # IP address
        ip_address = params.get("ip_output_address", "")
        cursor.execute('''
            INSERT INTO plugin_output_ip (profile_id, plugin_id, device_id, param_id, param_value)
            VALUES (?, NULL, NULL, 'ip_output_address', ?)
        ''', (profile_id, ip_address))
        
        # IP port
        ip_port = params.get("ip_output_port", "8080")
        cursor.execute('''
            INSERT INTO plugin_output_ip (profile_id, plugin_id, device_id, param_id, param_value)
            VALUES (?, NULL, NULL, 'ip_output_port', ?)
        ''', (profile_id, convert_value(ip_port)))
    
    def _insert_bdf_params(self, cursor: sqlite3.Cursor, profile_id: int, params: Dict[str, Any]):
        """Insert BDF (Basic Data Formatting) parameters into plugin_process_bdf table."""
        
        def convert_value(val):
            if isinstance(val, bool):
                return "true" if val else "false"
            return str(val)
        
        # BDF is typically linked to an output plugin (keystroke or intent)
        plugin_id = "plugin_output_keystroke"  # Default
        
        # BDF enabled
        bdf_enabled = params.get("bdf_enabled", "false")
        cursor.execute('''
            INSERT INTO plugin_process_bdf (profile_id, plugin_id, param_id, param_value)
            VALUES (?, ?, 'bdf_enabled', ?)
        ''', (profile_id, plugin_id, convert_value(bdf_enabled)))
        
        if bdf_enabled in ["true", True]:
            # Prefix
            prefix = params.get("bdf_prefix", "")
            cursor.execute('''
                INSERT INTO plugin_process_bdf (profile_id, plugin_id, param_id, param_value)
                VALUES (?, ?, 'bdf_prefix', ?)
            ''', (profile_id, plugin_id, prefix))
            
            # Suffix
            suffix = params.get("bdf_suffix", "")
            cursor.execute('''
                INSERT INTO plugin_process_bdf (profile_id, plugin_id, param_id, param_value)
                VALUES (?, ?, 'bdf_suffix', ?)
            ''', (profile_id, plugin_id, suffix))
            
            # Send data
            send_data = params.get("bdf_send_data", "true")
            cursor.execute('''
                INSERT INTO plugin_process_bdf (profile_id, plugin_id, param_id, param_value)
                VALUES (?, ?, 'bdf_send_data', ?)
            ''', (profile_id, plugin_id, convert_value(send_data)))
    
    def _insert_msr_params(self, cursor: sqlite3.Cursor, profile_id: int, params: Dict[str, Any]):
        """Insert MSR parameters into plugin_input_msr table."""
        
        def convert_value(val):
            if isinstance(val, bool):
                return "true" if val else "false"
            return str(val)
        
        msr_enabled = params.get("msr_input_enabled", "true")
        cursor.execute('''
            INSERT INTO plugin_input_msr (profile_id, plugin_id, device_id, param_id, param_value)
            VALUES (?, NULL, NULL, 'msr_input_enabled', ?)
        ''', (profile_id, convert_value(msr_enabled)))
    
    def _insert_rfid_params(self, cursor: sqlite3.Cursor, profile_id: int, params: Dict[str, Any]):
        """Insert RFID parameters into plugin_input_rfid table."""
        
        def convert_value(val):
            if isinstance(val, bool):
                return "true" if val else "false"
            return str(val)
        
        rfid_enabled = params.get("rfid_input_enabled", "true")
        cursor.execute('''
            INSERT INTO plugin_input_rfid (profile_id, plugin_id, device_id, param_id, param_value)
            VALUES (?, NULL, NULL, 'rfid_input_enabled', ?)
        ''', (profile_id, convert_value(rfid_enabled)))
    
    def _insert_serial_params(self, cursor: sqlite3.Cursor, profile_id: int, params: Dict[str, Any]):
        """Insert Serial parameters into plugin_input_serial table."""
        
        def convert_value(val):
            if isinstance(val, bool):
                return "true" if val else "false"
            return str(val)
        
        serial_enabled = params.get("serial_input_enabled", "true")
        cursor.execute('''
            INSERT INTO plugin_input_serial (profile_id, plugin_id, device_id, param_id, param_value, param_id_ex)
            VALUES (?, NULL, NULL, 'serial_input_enabled', ?, NULL)
        ''', (profile_id, convert_value(serial_enabled)))
    
    def _insert_workflow_params(self, cursor: sqlite3.Cursor, profile_id: int, params: Dict[str, Any]):
        """Insert Workflow Input parameters into plugin_input_workflow table."""
        
        def convert_value(val):
            if isinstance(val, bool):
                return "true" if val else "false"
            return str(val)
        
        # Workflow input enabled
        workflow_enabled = params.get("workflow_input_enabled", "true")
        cursor.execute('''
            INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
            VALUES (?, NULL, NULL, 'workflow_input_enabled', ?)
        ''', (profile_id, convert_value(workflow_enabled)))
        
        # Get workflow type/mode
        workflow_type = params.get("workflow_type", "FREE_FORM_OCR").upper()
        
        # Common parameters across all workflow types
        input_source = params.get("input_source", "CAMERA")
        session_timeout = params.get("session_timeout", "15000")
        illumination = params.get("illumination", "false")
        
        cursor.execute('''
            INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
            VALUES (?, NULL, NULL, 'workflow_input_source', ?)
        ''', (profile_id, input_source))
        
        cursor.execute('''
            INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
            VALUES (?, NULL, NULL, 'workflow_session_timeout', ?)
        ''', (profile_id, convert_value(session_timeout)))
        
        cursor.execute('''
            INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
            VALUES (?, NULL, NULL, 'workflow_illumination_mode', ?)
        ''', (profile_id, convert_value(illumination)))
        
        # Workflow type
        cursor.execute('''
            INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
            VALUES (?, NULL, NULL, 'workflow_type', ?)
        ''', (profile_id, workflow_type))
        
        # Type-specific parameters
        if workflow_type == "FREE_FORM_OCR":
            script = params.get("script", "LATIN")
            output_image = params.get("output_image", "CROPPED")
            zoom = params.get("zoom", "1")
            
            cursor.execute('''
                INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
                VALUES (?, NULL, NULL, 'ocr_script', ?)
            ''', (profile_id, script))
            
            cursor.execute('''
                INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
                VALUES (?, NULL, NULL, 'ocr_output_image', ?)
            ''', (profile_id, output_image))
            
            cursor.execute('''
                INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
                VALUES (?, NULL, NULL, 'ocr_zoom', ?)
            ''', (profile_id, convert_value(zoom)))
        
        elif workflow_type == "PICKLIST_OCR":
            script = params.get("script", "LATIN")
            picklist_mode = params.get("picklist_mode", "OCR_OR_BARCODE")
            text_structure = params.get("text_structure", "SINGLE_LINE")
            output_image = params.get("output_image", "CROPPED")
            ocr_confidence = params.get("ocr_confidence", "75")
            
            cursor.execute('''
                INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
                VALUES (?, NULL, NULL, 'picklist_script', ?)
            ''', (profile_id, script))
            
            cursor.execute('''
                INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
                VALUES (?, NULL, NULL, 'picklist_mode', ?)
            ''', (profile_id, picklist_mode))
            
            cursor.execute('''
                INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
                VALUES (?, NULL, NULL, 'picklist_text_structure', ?)
            ''', (profile_id, text_structure))
            
            cursor.execute('''
                INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
                VALUES (?, NULL, NULL, 'picklist_output_image', ?)
            ''', (profile_id, output_image))
            
            cursor.execute('''
                INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
                VALUES (?, NULL, NULL, 'picklist_ocr_confidence', ?)
            ''', (profile_id, convert_value(ocr_confidence)))
        
        elif workflow_type == "OCR_WEDGE_LICENSE_PLATE":
            region = params.get("region_selection", "US")
            output_image = params.get("output_image", "FULL")
            
            cursor.execute('''
                INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
                VALUES (?, NULL, NULL, 'license_plate_region', ?)
            ''', (profile_id, region))
            
            cursor.execute('''
                INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
                VALUES (?, NULL, NULL, 'license_plate_output_image', ?)
            ''', (profile_id, output_image))
        
        elif workflow_type == "OCR_WEDGE_IDENTIFICATION_DOCUMENT":
            output_image = params.get("output_image", "FULL")
            
            cursor.execute('''
                INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
                VALUES (?, NULL, NULL, 'id_doc_output_image', ?)
            ''', (profile_id, output_image))
        
        elif workflow_type == "OCR_WEDGE_VIN":
            output_image = params.get("output_image", "FULL")
            
            cursor.execute('''
                INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
                VALUES (?, NULL, NULL, 'vin_output_image', ?)
            ''', (profile_id, output_image))
        
        elif workflow_type == "OCR_WEDGE_TIN":
            tin_type = params.get("tin_type", "US_DOT_2")
            output_image = params.get("output_image", "FULL")
            
            cursor.execute('''
                INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
                VALUES (?, NULL, NULL, 'tin_type', ?)
            ''', (profile_id, tin_type))
            
            cursor.execute('''
                INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
                VALUES (?, NULL, NULL, 'tin_output_image', ?)
            ''', (profile_id, output_image))
        
        elif workflow_type == "OCR_WEDGE_SHIPPING_CONTAINER":
            orientation = params.get("orientation", "HORIZONTAL")
            zoom = params.get("zoom", "1")
            output_image = params.get("output_image", "FULL")
            
            cursor.execute('''
                INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
                VALUES (?, NULL, NULL, 'container_orientation', ?)
            ''', (profile_id, orientation))
            
            cursor.execute('''
                INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
                VALUES (?, NULL, NULL, 'container_zoom', ?)
            ''', (profile_id, convert_value(zoom)))
            
            cursor.execute('''
                INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
                VALUES (?, NULL, NULL, 'container_output_image', ?)
            ''', (profile_id, output_image))
        
        elif workflow_type == "OCR_WEDGE_METER":
            meter_type = params.get("meter_type", "ANALOG_DIGITAL_DOT_MATRIX")
            output_image = params.get("output_image", "FULL")
            
            cursor.execute('''
                INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
                VALUES (?, NULL, NULL, 'meter_type', ?)
            ''', (profile_id, meter_type))
            
            cursor.execute('''
                INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
                VALUES (?, NULL, NULL, 'meter_output_image', ?)
            ''', (profile_id, output_image))
        
        elif workflow_type == "IMAGE_CAPTURE_FREE_FORM":
            decode_highlight = params.get("decode_and_highlight_barcodes", "DECODE_AND_HIGHLIGHT")
            
            cursor.execute('''
                INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
                VALUES (?, NULL, NULL, 'image_decode_highlight', ?)
            ''', (profile_id, decode_highlight))
        
        elif workflow_type == "IMAGE_CAPTURE_DOCUMENT":
            barcode_presence = params.get("barcode_presence", "OPTIONAL")
            highlight_mode = params.get("document_highlight_mode", "BORDER_ONLY")
            highlight_color = params.get("document_highlight_color", "#00FF00")
            
            cursor.execute('''
                INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
                VALUES (?, NULL, NULL, 'doc_barcode_presence', ?)
            ''', (profile_id, barcode_presence))
            
            cursor.execute('''
                INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
                VALUES (?, NULL, NULL, 'doc_highlight_mode', ?)
            ''', (profile_id, highlight_mode))
            
            cursor.execute('''
                INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
                VALUES (?, NULL, NULL, 'doc_highlight_color', ?)
            ''', (profile_id, highlight_color))
        
        # Feedback parameters (common to all workflow types)
        decode_audio = params.get("decode_audio_feedback", "true")
        decode_haptic = params.get("decode_haptic_feedback", "true")
        decode_led = params.get("decode_led_notification", "true")
        beep_volume = params.get("beep_volume_channel", "NOTIFICATION")
        
        cursor.execute('''
            INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
            VALUES (?, NULL, NULL, 'workflow_decode_audio_feedback', ?)
        ''', (profile_id, convert_value(decode_audio)))
        
        cursor.execute('''
            INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
            VALUES (?, NULL, NULL, 'workflow_decode_haptic_feedback', ?)
        ''', (profile_id, convert_value(decode_haptic)))
        
        cursor.execute('''
            INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
            VALUES (?, NULL, NULL, 'workflow_decode_led_notification', ?)
        ''', (profile_id, convert_value(decode_led)))
        
        cursor.execute('''
            INSERT INTO plugin_input_workflow (profile_id, plugin_id, device_id, param_id, param_value)
            VALUES (?, NULL, NULL, 'workflow_beep_volume_channel', ?)
        ''', (profile_id, beep_volume))


# Example usage and testing
if __name__ == "__main__":
    print("Testing DataWedge Database Generator...")
    
    # Test configuration (from chatbot format)
    test_config = {
        "profile_name": "TestWarehouseProfile",
        "profile_enabled": True,
        "plugins": [
            {
                "name": "BARCODE",
                "parameters": {
                    "scanner_input_enabled": True,
                    "scanner_selection": "auto",
                    "scanner_selection_by_identifier": "INTERNAL_IMAGER",
                    "decoder_code39": True,
                    "decoder_code128": True,
                    "decoder_ean13": True,
                    "decoder_qrcode": True
                }
            },
            {
                "name": "INTENT",
                "parameters": {
                    "intent_output_enabled": True,
                    "intent_action": "com.warehouse.scanner.SCAN",
                    "intent_category": "android.intent.category.DEFAULT",
                    "intent_delivery": 2
                }
            }
        ],
        "apps": [
            {
                "package_name": "com.warehouse.scanner",
                "activities": ["*"]
            }
        ]
    }
    
    # Create generator
    generator = DataWedgeDBGenerator()
    
    # Generate database
    print("\n📦 Generating database...")
    db_path = generator.create_profile_db(test_config)
    
    print(f"\n✅ Database created successfully!")
    print(f"   Location: {db_path}")
    print(f"   Size: {os.path.getsize(db_path)} bytes")
