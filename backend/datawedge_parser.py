"""
DataWedge Parser Module
Handles parsing, validation, and structure of DataWedge configurations
according to the official DataWedge API specifications.
"""

import json
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum


class ConfigMode(Enum):
    """DataWedge configuration modes."""
    CREATE_IF_NOT_EXIST = "CREATE_IF_NOT_EXIST"
    OVERWRITE = "OVERWRITE"
    UPDATE = "UPDATE"


class PluginName(Enum):
    """Available DataWedge plugins."""
    BARCODE = "BARCODE"
    MSR = "MSR"
    RFID = "RFID"
    SERIAL = "SERIAL"
    VOICE = "VOICE"
    WORKFLOW = "WORKFLOW"
    BDF = "BDF"
    ADF = "ADF"
    TOKEN = "TOKEN"
    INTENT = "INTENT"
    KEYSTROKE = "KEYSTROKE"
    IP = "IP"
    DCP = "DCP"
    EKB = "EKB"


@dataclass
class DataWedgeProfile:
    """Represents a complete DataWedge profile configuration."""
    
    profile_name: str
    profile_enabled: bool = True
    config_mode: str = "CREATE_IF_NOT_EXIST"
    reset_config: bool = False
    
    # Plugin configurations
    plugins: List[Dict[str, Any]] = field(default_factory=list)
    
    # App associations
    app_list: List[Dict[str, Any]] = field(default_factory=list)
    
    # DCP configuration
    dcp_config: Optional[Dict[str, Any]] = None
    
    # EKB configuration
    ekb_config: Optional[Dict[str, Any]] = None
    
    def to_intent_bundle(self) -> Dict[str, Any]:
        """
        Convert the profile to a DataWedge intent bundle format.
        
        Returns:
            Dictionary representing the intent bundle structure
        """
        bundle = {
            "PROFILE_NAME": self.profile_name,
            "PROFILE_ENABLED": str(self.profile_enabled).lower(),
            "CONFIG_MODE": self.config_mode
        }
        
        if self.reset_config:
            bundle["RESET_CONFIG"] = "true"
        
        # Add plugin configurations
        if self.plugins:
            bundle["PLUGIN_CONFIG"] = self.plugins
        
        # Add app associations
        if self.app_list:
            bundle["APP_LIST"] = self.app_list
        
        # Add DCP config if present
        if self.dcp_config:
            bundle["DCP"] = self.dcp_config
        
        # Add EKB config if present
        if self.ekb_config:
            bundle["EKB"] = self.ekb_config
        
        return bundle
    
    def validate(self) -> Tuple[bool, List[str]]:
        """
        Validate the profile configuration.
        
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        
        # Check required fields
        if not self.profile_name or self.profile_name.strip() == "":
            errors.append("PROFILE_NAME is required and cannot be empty")
        
        if self.config_mode not in [m.value for m in ConfigMode]:
            errors.append(f"Invalid CONFIG_MODE: {self.config_mode}")
        
        # Validate plugins
        for plugin in self.plugins:
            plugin_errors = self._validate_plugin(plugin)
            errors.extend(plugin_errors)
        
        # Validate app list
        for app in self.app_list:
            if "PACKAGE_NAME" not in app:
                errors.append("APP_LIST entry missing PACKAGE_NAME")
            if "ACTIVITY_LIST" not in app:
                errors.append("APP_LIST entry missing ACTIVITY_LIST")
        
        return len(errors) == 0, errors
    
    def _validate_plugin(self, plugin: Dict[str, Any]) -> List[str]:
        """Validate a single plugin configuration."""
        errors = []
        
        if "PLUGIN_NAME" not in plugin:
            errors.append("Plugin missing PLUGIN_NAME")
            return errors
        
        plugin_name = plugin["PLUGIN_NAME"]
        
        # Validate plugin name
        valid_plugins = [p.value for p in PluginName]
        if plugin_name not in valid_plugins:
            errors.append(f"Invalid PLUGIN_NAME: {plugin_name}")
        
        # Check for PARAM_LIST
        if "PARAM_LIST" not in plugin:
            errors.append(f"Plugin {plugin_name} missing PARAM_LIST")
        
        return errors


class DataWedgeParser:
    """
    Parser class for DataWedge configurations.
    Handles conversion between user-friendly format and DataWedge API format.
    """
    
    def __init__(self):
        """Initialize the parser with DataWedge schema knowledge."""
        self.schema = self._load_schema()
    
    def _load_schema(self) -> Dict[str, Any]:
        """
        Load the DataWedge parameter schema.
        This defines all valid parameters and their constraints.
        """
        # This would ideally load from datawedge_schema.json
        # For now, returning a basic structure
        return {
            "plugins": {
                "BARCODE": {
                    "scanner_input_enabled": {"type": "bool", "default": "true"},
                    "scanner_selection": {"type": "string", "options": ["auto", "0-n"]},
                    "scanner_selection_by_identifier": {
                        "type": "string",
                        "options": ["AUTO", "INTERNAL_IMAGER", "INTERNAL_LASER", 
                                   "INTERNAL_CAMERA", "SERIAL_SSI", "BLUETOOTH_SSI", 
                                   "BLUETOOTH_RS6000", "BLUETOOTH_DS2278", 
                                   "BLUETOOTH_DS3678", "USB_SSI_DS3608"]
                    },
                    "decoder_code39": {"type": "bool", "default": "true"},
                    "decoder_code128": {"type": "bool", "default": "true"},
                    # Add more as needed
                },
                "INTENT": {
                    "intent_output_enabled": {"type": "bool", "default": "true"},
                    "intent_action": {"type": "string", "required": True},
                    "intent_category": {"type": "string", "default": "android.intent.category.DEFAULT"},
                    "intent_delivery": {
                        "type": "int",
                        "options": [0, 1, 2, 3],
                        "descriptions": ["Start Activity", "Start Service", "Broadcast", "Start Foreground Service"]
                    }
                },
                "KEYSTROKE": {
                    "keystroke_output_enabled": {"type": "bool", "default": "true"},
                    "keystroke_action_char": {
                        "type": "string",
                        "options": ["NONE", "TAB", "LF", "CR"]
                    }
                },
                "IP": {
                    "ip_output_enabled": {"type": "bool", "default": "true"},
                    "ip_output_protocol": {"type": "string", "options": ["TCP", "UDP"]},
                    "ip_output_address": {"type": "string", "format": "ip_address"},
                    "ip_output_port": {"type": "int", "range": [1, 65535]}
                }
            }
        }
    
    def parse_user_config(self, user_config: Dict[str, Any]) -> DataWedgeProfile:
        """
        Parse a user-friendly configuration into a DataWedgeProfile.
        
        Args:
            user_config: User-provided configuration dictionary
            
        Returns:
            DataWedgeProfile object
        """
        profile = DataWedgeProfile(
            profile_name=user_config.get("profile_name", "UserProfile"),
            profile_enabled=user_config.get("profile_enabled", True),
            config_mode=user_config.get("config_mode", "CREATE_IF_NOT_EXIST"),
            reset_config=user_config.get("reset_config", False)
        )
        
        # Parse plugins
        if "plugins" in user_config:
            for plugin_config in user_config["plugins"]:
                plugin_bundle = self._create_plugin_bundle(plugin_config)
                profile.plugins.append(plugin_bundle)
        
        # Parse app associations
        if "apps" in user_config:
            for app in user_config["apps"]:
                app_bundle = {
                    "PACKAGE_NAME": app.get("package_name", "*"),
                    "ACTIVITY_LIST": app.get("activities", ["*"])
                }
                profile.app_list.append(app_bundle)
        
        # Parse DCP config
        if "dcp" in user_config:
            profile.dcp_config = self._create_dcp_bundle(user_config["dcp"])
        
        # Parse EKB config
        if "ekb" in user_config:
            profile.ekb_config = self._create_ekb_bundle(user_config["ekb"])
        
        return profile
    
    def _create_plugin_bundle(self, plugin_config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a plugin configuration bundle.
        
        Args:
            plugin_config: Plugin configuration dictionary
            
        Returns:
            Properly formatted plugin bundle
        """
        plugin_name = plugin_config.get("name", "").upper()
        
        bundle = {
            "PLUGIN_NAME": plugin_name,
            "RESET_CONFIG": str(plugin_config.get("reset_config", True)).lower()
        }
        
        # Add output plugin name if applicable (for BDF, ADF, TOKEN)
        if "output_plugin" in plugin_config:
            bundle["OUTPUT_PLUGIN_NAME"] = plugin_config["output_plugin"].upper()
        
        # Create PARAM_LIST
        params = {}
        for key, value in plugin_config.get("parameters", {}).items():
            # Convert value to string format expected by DataWedge
            if isinstance(value, bool):
                params[key] = str(value).lower()
            elif isinstance(value, (int, float)):
                params[key] = str(value)
            else:
                params[key] = value
        
        bundle["PARAM_LIST"] = params
        
        return bundle
    
    def _create_dcp_bundle(self, dcp_config: Dict[str, Any]) -> Dict[str, Any]:
        """Create DCP (Data Capture Plus) configuration bundle."""
        return {
            "RESET_CONFIG": str(dcp_config.get("reset_config", True)).lower(),
            "PARAM_LIST": {
                "dcp_input_enabled": str(dcp_config.get("enabled", True)).lower(),
                "dcp_dock_button_on": dcp_config.get("dock_button", "BOTH"),
                "dcp_start_in": dcp_config.get("start_mode", "FULLSCREEN"),
                "dcp_highest_pos": str(dcp_config.get("highest_pos", 80)),
                "dcp_lowest_pos": str(dcp_config.get("lowest_pos", 20)),
                "dcp_drag_detect_time": str(dcp_config.get("drag_detect", 500))
            }
        }
    
    def _create_ekb_bundle(self, ekb_config: Dict[str, Any]) -> Dict[str, Any]:
        """Create EKB (Enterprise Keyboard) configuration bundle."""
        bundle = {
            "RESET_CONFIG": str(ekb_config.get("reset_config", False)).lower(),
            "PARAM_LIST": {
                "ekb_enabled": str(ekb_config.get("enabled", True)).lower()
            }
        }
        
        # Add layout if specified
        if "layout" in ekb_config:
            bundle["PARAM_LIST"]["ekb_layout"] = {
                "layout_group": ekb_config["layout"]["group"],
                "layout_name": ekb_config["layout"]["name"]
            }
        
        return bundle
    
    def get_required_parameters(self, plugin_name: str) -> List[str]:
        """
        Get list of required parameters for a plugin.
        
        Args:
            plugin_name: Name of the plugin
            
        Returns:
            List of required parameter names
        """
        if plugin_name not in self.schema.get("plugins", {}):
            return []
        
        plugin_schema = self.schema["plugins"][plugin_name]
        required = []
        
        for param, config in plugin_schema.items():
            if config.get("required", False):
                required.append(param)
        
        return required
    
    def get_parameter_options(self, plugin_name: str, parameter_name: str) -> Optional[List[Any]]:
        """
        Get valid options for a parameter.
        
        Args:
            plugin_name: Name of the plugin
            parameter_name: Name of the parameter
            
        Returns:
            List of valid options or None if parameter allows any value
        """
        if plugin_name not in self.schema.get("plugins", {}):
            return None
        
        plugin_schema = self.schema["plugins"][plugin_name]
        if parameter_name not in plugin_schema:
            return None
        
        return plugin_schema[parameter_name].get("options")
    
    def validate_parameter_value(self, plugin_name: str, parameter_name: str, 
                                 value: Any) -> Tuple[bool, Optional[str]]:
        """
        Validate a parameter value against the schema.
        
        Args:
            plugin_name: Name of the plugin
            parameter_name: Name of the parameter
            value: Value to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if plugin_name not in self.schema.get("plugins", {}):
            return False, f"Unknown plugin: {plugin_name}"
        
        plugin_schema = self.schema["plugins"][plugin_name]
        if parameter_name not in plugin_schema:
            return False, f"Unknown parameter: {parameter_name} for plugin {plugin_name}"
        
        param_config = plugin_schema[parameter_name]
        param_type = param_config.get("type")
        
        # Type validation
        if param_type == "bool":
            if not isinstance(value, bool) and value not in ["true", "false"]:
                return False, f"{parameter_name} must be a boolean"
        
        elif param_type == "int":
            try:
                int_val = int(value)
                if "range" in param_config:
                    min_val, max_val = param_config["range"]
                    if not (min_val <= int_val <= max_val):
                        return False, f"{parameter_name} must be between {min_val} and {max_val}"
            except (ValueError, TypeError):
                return False, f"{parameter_name} must be an integer"
        
        # Options validation
        if "options" in param_config:
            if value not in param_config["options"]:
                return False, f"{parameter_name} must be one of: {param_config['options']}"
        
        return True, None
    
    def get_parameter_description(self, plugin_name: str, parameter_name: str) -> Optional[str]:
        """Get a human-readable description of a parameter."""
        descriptions = {
            "scanner_input_enabled": "Enable or disable scanner input",
            "scanner_selection_by_identifier": "Select which scanner to use",
            "intent_action": "The action string for the intent",
            "intent_delivery": "How to deliver the intent (0=Activity, 1=Service, 2=Broadcast)",
            "ip_output_address": "IP address to send data to",
            "ip_output_port": "Port number to send data to"
        }
        return descriptions.get(parameter_name)


def create_barcode_profile(profile_name: str, package_name: str, 
                           intent_action: str) -> DataWedgeProfile:
    """
    Convenience function to create a basic barcode scanning profile.
    
    Args:
        profile_name: Name for the profile
        package_name: Package name of the app to associate
        intent_action: Intent action for output
        
    Returns:
        Configured DataWedgeProfile
    """
    profile = DataWedgeProfile(profile_name=profile_name)
    
    # Add barcode input
    barcode_plugin = {
        "PLUGIN_NAME": "BARCODE",
        "RESET_CONFIG": "true",
        "PARAM_LIST": {
            "scanner_input_enabled": "true",
            "scanner_selection": "auto"
        }
    }
    profile.plugins.append(barcode_plugin)
    
    # Add intent output
    intent_plugin = {
        "PLUGIN_NAME": "INTENT",
        "RESET_CONFIG": "true",
        "PARAM_LIST": {
            "intent_output_enabled": "true",
            "intent_action": intent_action,
            "intent_category": "android.intent.category.DEFAULT",
            "intent_delivery": "2"
        }
    }
    profile.plugins.append(intent_plugin)
    
    # Add app association
    app_bundle = {
        "PACKAGE_NAME": package_name,
        "ACTIVITY_LIST": ["*"]
    }
    profile.app_list.append(app_bundle)
    
    return profile
