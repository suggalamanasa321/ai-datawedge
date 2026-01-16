"""
DataWedge JSON Formatter Module
Converts chatbot configuration to DataWedge API-compatible JSON format
Based on Zebra DataWedge 15.0 API documentation
"""

import json
import os
from typing import Dict, Any, List, Optional
from datetime import datetime


class DataWedgeJSONFormatter:
    """
    Formats configuration data into DataWedge API-compatible JSON structure
    Following Zebra DataWedge SET_CONFIG API format
    """
    
    def __init__(self):
        """Initialize the JSON formatter"""
        self.default_decoders = [
            "decoder_code39", "decoder_code128", "decoder_ean8", "decoder_ean13",
            "decoder_upca", "decoder_upce", "decoder_qrcode", "decoder_pdf417",
            "decoder_datamatrix", "decoder_aztec", "decoder_gs1_databar"
        ]
    
    def generate_datawedge_json(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate complete DataWedge SET_CONFIG JSON structure
        
        Args:
            config: Configuration dictionary from AI processor
            
        Returns:
            DataWedge API-compatible JSON structure
        """
        profile_name = config.get("profile_name", "GeneratedProfile")
        
        # Build the SET_CONFIG structure
        datawedge_json = {
            "PROFILE_NAME": profile_name,
            "PROFILE_ENABLED": config.get("profile_enabled", "true"),
            "CONFIG_MODE": config.get("config_mode", "CREATE_IF_NOT_EXIST")
        }
        
        # Add plugin configurations
        plugin_config = self._build_plugin_config(config)
        if plugin_config:
            datawedge_json["PLUGIN_CONFIG"] = plugin_config
        
        # Add app associations
        app_associations = self._build_app_associations(config)
        if app_associations:
            datawedge_json["APP_LIST"] = app_associations
        
        return datawedge_json
    
    def _build_plugin_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Build PLUGIN_CONFIG section of DataWedge JSON
        
        Args:
            config: Configuration dictionary
            
        Returns:
            Dictionary containing all plugin configurations
        """
        plugin_config = {}
        plugins = config.get("plugins", [])
        
        for plugin in plugins:
            plugin_name = plugin.get("name", "").upper()
            
            if plugin_name == "BARCODE":
                plugin_config["PLUGIN_NAME"] = "BARCODE"
                plugin_config["PARAM_LIST"] = self._build_barcode_params(plugin)
            
            elif plugin_name == "INTENT":
                if "INTENT" not in plugin_config:
                    plugin_config["INTENT"] = {}
                plugin_config["INTENT"] = self._build_intent_params(plugin)
            
            elif plugin_name == "KEYSTROKE":
                if "KEYSTROKE" not in plugin_config:
                    plugin_config["KEYSTROKE"] = {}
                plugin_config["KEYSTROKE"] = self._build_keystroke_params(plugin)
            
            elif plugin_name == "IP":
                if "IP" not in plugin_config:
                    plugin_config["IP"] = {}
                plugin_config["IP"] = self._build_ip_params(plugin)
            
            elif plugin_name == "BDF":
                if "BDF" not in plugin_config:
                    plugin_config["BDF"] = {}
                plugin_config["BDF"] = self._build_bdf_params(plugin)
        
        return plugin_config
    
    def _build_barcode_params(self, plugin: Dict[str, Any]) -> Dict[str, Any]:
        """Build BARCODE plugin parameters"""
        params = plugin.get("parameters", {})
        
        barcode_params = {
            "scanner_input_enabled": params.get("scanner_input_enabled", "true"),
            "scanner_selection": params.get("scanner_selection", "auto"),
        }
        
        # Add scanner selection by identifier if specified
        if "scanner_selection_by_identifier" in params:
            barcode_params["scanner_selection_by_identifier"] = params["scanner_selection_by_identifier"]
        
        # Add decoder settings
        decoder_params = self._build_decoder_params(params)
        barcode_params.update(decoder_params)
        
        # Add additional barcode settings
        if "aim_type" in params:
            barcode_params["aim_type"] = params["aim_type"]
        
        if "decode_audio_feedback_uri" in params:
            barcode_params["decode_audio_feedback_uri"] = params["decode_audio_feedback_uri"]
        
        if "decode_haptic_feedback" in params:
            barcode_params["decode_haptic_feedback"] = params["decode_haptic_feedback"]
        
        if "beam_timer" in params:
            barcode_params["beam_timer"] = str(params["beam_timer"])
        
        if "illumination_mode" in params:
            barcode_params["illumination_mode"] = params["illumination_mode"]
        
        return barcode_params
    
    def _build_decoder_params(self, params: Dict[str, Any]) -> Dict[str, str]:
        """Build decoder enable/disable parameters"""
        decoder_params = {}
        
        # Check if specific decoders are mentioned
        specific_decoders_found = False
        for decoder in self.default_decoders:
            if decoder in params:
                decoder_params[decoder] = "true" if params[decoder] else "false"
                specific_decoders_found = True
        
        # If no specific decoders mentioned, enable common ones by default
        if not specific_decoders_found:
            decoder_params["decoder_code39"] = "true"
            decoder_params["decoder_code128"] = "true"
            decoder_params["decoder_ean8"] = "true"
            decoder_params["decoder_ean13"] = "true"
            decoder_params["decoder_upca"] = "true"
            decoder_params["decoder_upce"] = "true"
            decoder_params["decoder_qrcode"] = "true"
            decoder_params["decoder_pdf417"] = "true"
            decoder_params["decoder_datamatrix"] = "true"
        
        return decoder_params
    
    def _build_intent_params(self, plugin: Dict[str, Any]) -> Dict[str, str]:
        """Build INTENT output plugin parameters"""
        params = plugin.get("parameters", {})
        
        intent_params = {
            "PLUGIN_NAME": "INTENT",
            "RESET_CONFIG": "false",
            "intent_output_enabled": params.get("intent_output_enabled", "true"),
            "intent_action": params.get("intent_action", "com.zebra.dwdemo.ACTION"),
            "intent_category": params.get("intent_category", "android.intent.category.DEFAULT"),
            "intent_delivery": str(params.get("intent_delivery", 2))  # 2 = Broadcast
        }
        
        return intent_params
    
    def _build_keystroke_params(self, plugin: Dict[str, Any]) -> Dict[str, str]:
        """Build KEYSTROKE output plugin parameters"""
        params = plugin.get("parameters", {})
        
        keystroke_params = {
            "PLUGIN_NAME": "KEYSTROKE",
            "RESET_CONFIG": "false",
            "keystroke_output_enabled": params.get("keystroke_output_enabled", "true"),
            "keystroke_action_char": params.get("keystroke_action_char", "NONE"),
            "keystroke_character_delay": str(params.get("keystroke_character_delay", 0))
        }
        
        if "keystroke_delay_multibyte_chars_only" in params:
            keystroke_params["keystroke_delay_multibyte_chars_only"] = params["keystroke_delay_multibyte_chars_only"]
        
        return keystroke_params
    
    def _build_ip_params(self, plugin: Dict[str, Any]) -> Dict[str, str]:
        """Build IP output plugin parameters"""
        params = plugin.get("parameters", {})
        
        ip_params = {
            "PLUGIN_NAME": "IP",
            "RESET_CONFIG": "false",
            "ip_output_enabled": params.get("ip_output_enabled", "true"),
            "ip_output_protocol": params.get("ip_output_protocol", "TCP"),
            "ip_output_address": params.get("ip_output_address", ""),
            "ip_output_port": str(params.get("ip_output_port", 8080))
        }
        
        return ip_params
    
    def _build_bdf_params(self, plugin: Dict[str, Any]) -> Dict[str, str]:
        """Build BDF (Basic Data Formatting) plugin parameters"""
        params = plugin.get("parameters", {})
        
        bdf_params = {
            "PLUGIN_NAME": "BDF",
            "RESET_CONFIG": "false",
            "bdf_enabled": params.get("bdf_enabled", "false")
        }
        
        if params.get("bdf_enabled", False):
            bdf_params["bdf_prefix"] = params.get("bdf_prefix", "")
            bdf_params["bdf_suffix"] = params.get("bdf_suffix", "")
            bdf_params["bdf_send_data"] = params.get("bdf_send_data", "true")
            bdf_params["bdf_send_enter"] = params.get("bdf_send_enter", "false")
            bdf_params["bdf_send_tab"] = params.get("bdf_send_tab", "false")
        
        return bdf_params
    
    def _build_app_associations(self, config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Build APP_LIST section for app associations
        
        Args:
            config: Configuration dictionary
            
        Returns:
            List of app association dictionaries
        """
        app_list = []
        apps = config.get("apps", [])
        
        for app in apps:
            package_name = app.get("package_name", "*")
            activities = app.get("activities", ["*"])
            
            app_entry = {
                "PACKAGE_NAME": package_name,
                "ACTIVITY_LIST": activities
            }
            
            app_list.append(app_entry)
        
        # If no apps specified, associate with all apps
        if not app_list:
            app_list.append({
                "PACKAGE_NAME": "*",
                "ACTIVITY_LIST": ["*"]
            })
        
        return app_list
    
    def save_json_file(self, datawedge_json: Dict[str, Any], output_dir: str = None, filename: str = None) -> str:
        """
        Save DataWedge JSON to file
        
        Args:
            datawedge_json: DataWedge JSON structure
            output_dir: Output directory (default: ../data/generated_profiles/)
            filename: Filename (default: profile_name.json)
            
        Returns:
            Path to saved file
        """
        # Determine output directory
        if output_dir is None:
            output_dir = os.path.join(os.path.dirname(__file__), "..", "data", "generated_profiles")
        
        # Create directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        # Determine filename
        if filename is None:
            profile_name = datawedge_json.get("PROFILE_NAME", "profile")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{profile_name}_{timestamp}.json"
        
        # Full file path
        filepath = os.path.join(output_dir, filename)
        
        # Save JSON file
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(datawedge_json, f, indent=2, ensure_ascii=False)
        
        return filepath
    
    def generate_and_save(self, config: Dict[str, Any], output_dir: str = None, filename: str = None) -> tuple:
        """
        Generate DataWedge JSON and save to file
        
        Args:
            config: Configuration from AI processor
            output_dir: Output directory
            filename: Output filename
            
        Returns:
            Tuple of (json_structure, filepath)
        """
        datawedge_json = self.generate_datawedge_json(config)
        filepath = self.save_json_file(datawedge_json, output_dir, filename)
        
        return datawedge_json, filepath
    
    def validate_json(self, datawedge_json: Dict[str, Any]) -> tuple:
        """
        Validate DataWedge JSON structure
        
        Args:
            datawedge_json: JSON structure to validate
            
        Returns:
            Tuple of (is_valid, errors_list)
        """
        errors = []
        
        # Check required fields
        if "PROFILE_NAME" not in datawedge_json:
            errors.append("Missing required field: PROFILE_NAME")
        
        if "PROFILE_ENABLED" not in datawedge_json:
            errors.append("Missing required field: PROFILE_ENABLED")
        
        # Check plugin config
        if "PLUGIN_CONFIG" not in datawedge_json:
            errors.append("Missing PLUGIN_CONFIG section")
        
        # Check app associations
        if "APP_LIST" not in datawedge_json:
            errors.append("Missing APP_LIST section")
        else:
            app_list = datawedge_json["APP_LIST"]
            if not isinstance(app_list, list) or len(app_list) == 0:
                errors.append("APP_LIST must be a non-empty list")
            else:
                for app in app_list:
                    if "PACKAGE_NAME" not in app:
                        errors.append("Each app in APP_LIST must have PACKAGE_NAME")
                    if "ACTIVITY_LIST" not in app:
                        errors.append("Each app in APP_LIST must have ACTIVITY_LIST")
        
        return len(errors) == 0, errors


# Example usage and testing
if __name__ == "__main__":
    print("Testing DataWedge JSON Formatter...")
    
    # Sample configuration from chatbot
    sample_config = {
        "profile_name": "WarehouseScanner",
        "profile_enabled": True,
        "config_mode": "CREATE_IF_NOT_EXIST",
        "plugins": [
            {
                "name": "BARCODE",
                "enabled": True,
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
                "enabled": True,
                "parameters": {
                    "intent_output_enabled": True,
                    "intent_action": "com.warehouse.scanner.SCAN",
                    "intent_category": "android.intent.category.DEFAULT",
                    "intent_delivery": 2
                }
            },
            {
                "name": "BDF",
                "enabled": False,
                "parameters": {
                    "bdf_enabled": False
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
    
    # Create formatter
    formatter = DataWedgeJSONFormatter()
    
    # Generate DataWedge JSON
    print("\n📄 Generating DataWedge JSON...")
    datawedge_json = formatter.generate_datawedge_json(sample_config)
    
    print("\n✅ Generated JSON:")
    print(json.dumps(datawedge_json, indent=2))
    
    # Validate
    print("\n🔍 Validating JSON...")
    is_valid, errors = formatter.validate_json(datawedge_json)
    if is_valid:
        print("✅ JSON is valid!")
    else:
        print("❌ Validation errors:")
        for error in errors:
            print(f"  - {error}")
    
    # Save to file
    print("\n💾 Saving JSON file...")
    filepath = formatter.save_json_file(datawedge_json)
    print(f"✅ Saved to: {filepath}")
