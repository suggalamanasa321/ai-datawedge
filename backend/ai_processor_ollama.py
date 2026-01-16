"""
AI Processor Module - LangChain + Ollama Implementation
Handles natural language processing using local Ollama LLM
"""

import os
import json
from typing import Dict, List, Optional, Any, Tuple
from langchain_community.llms import Ollama


class AIProcessor:
    """
    AI processor using LangChain with Ollama (gpt-oss:20b)
    Processes user input to understand DataWedge configuration requirements
    """
    
    def __init__(self, base_url: str = None, model: str = None):
        """
        Initialize the AI processor with Ollama
        
        Args:
            base_url: Ollama server URL (default: http://localhost:11434)
            model: Model name (default: gpt-oss:20b)
        """
        self.base_url = base_url or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.model = model or os.getenv("OLLAMA_MODEL", "gpt-oss:20b")
        self.conversation_history: List[Dict[str, str]] = []
        
        # Initialize Ollama LLM
        try:
            self.llm = Ollama(
                model=self.model,
                base_url=self.base_url,
                temperature=0.7,
                top_p=0.9,
                num_ctx=4096
            )
            # Test connection
            self.llm.invoke("test")
        except Exception as e:
            raise RuntimeError(
                f"Failed to connect to Ollama at {self.base_url}. "
                f"Make sure Ollama is running and model '{self.model}' is installed.\n"
                f"Install model: ollama pull {self.model}\n"
                f"Error: {e}"
            ) from e
        
        # DataWedge parameters schema
        self.datawedge_schema = self._load_datawedge_schema()
    
    def _load_datawedge_schema(self) -> Dict:
        """Load DataWedge schema from file"""
        try:
            schema_path = os.path.join(os.path.dirname(__file__), "..", "data", "datawedge_schema.json")
            with open(schema_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Warning: Could not load DataWedge schema: {e}")
            return {}
    
    def process_user_input(self, user_input: str, current_config: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Process user input and generate DataWedge configuration guidance
        
        Args:
            user_input: User's natural language input
            current_config: Current configuration being built
            
        Returns:
            Dictionary containing:
            - response: Natural language response to user
            - config: Updated DataWedge configuration
            - questions: List of clarifying questions if needed
            - status: 'complete', 'needs_info', or 'error'
        """
        # Add user message to history
        self.conversation_history.append({
            "role": "user",
            "content": user_input
        })

        for i in user_input:
            print(i)


        # Initialize config if not provided
        if current_config is None:
            current_config = {}
        
        # Create system prompt
        system_prompt = self._build_system_prompt()
        
        # Build conversation context
        conversation_context = self._build_conversation_context()
        
        # Create full prompt with current config context
        config_context = ""
        if current_config:
            config_context = f"\n\nCurrent Configuration Built So Far:\n{json.dumps(current_config, indent=2)}"
        
        # Create full prompt with intelligent inference instructions
        full_prompt = f"""{system_prompt}

Conversation History:
{conversation_context}
{config_context}

Current User Input: {user_input}

TASK: Generate a COMPLETE DataWedge configuration using intelligent inference.

INSTRUCTIONS:
1. Analyze the user input and extract ALL explicit information
2. Use your DataWedge expertise to infer missing parameters with smart defaults
3. Generate a COMPLETE, ready-to-use configuration
4. Only mark status as "needs_info" if CRITICAL information is truly missing

INFERENCE GUIDELINES:
- If app package is mentioned → use it for package_name AND generate intent_action from it
- If profile name not mentioned → generate from app name or package
- Always use "auto" for scanner_selection unless specifically stated otherwise
- Always enable common decoders (code39, code128, ean13, upca, qrcode) unless specified
- Always use intent_delivery=2 (Broadcast) for Android apps unless specified
- Always use intent_category="android.intent.category.DEFAULT"
- If output method not specified and it's an Android app → use INTENT output
- If "warehouse", "inventory", "retail" mentioned → it's a standard barcode scanning app

EXAMPLE INFERENCE:
Input: "profile for warehouse app com.warehouse.scanner"
YOU MUST GENERATE:
{{
  "profile_name": "WarehouseScanner",
  "package_name": "com.warehouse.scanner",
  "plugins": [BARCODE with auto + common decoders, INTENT with generated action],
  "apps": [{{"package_name": "com.warehouse.scanner", "activities": ["*"]}}]
}}

CRITICAL: Generate the COMPLETE config now. Don't ask questions that you can answer with domain knowledge.

OUTPUT: JSON with:
- "response": Brief acknowledgment + "Your profile is ready! Click 'Generate DB' to download the .db file."
- "config": COMPLETE configuration object (all fields populated)
- "questions": [] (empty unless TRULY critical info missing)
- "status": "complete" (unless package_name is completely unknown)

Respond ONLY with valid JSON, no markdown, no additional text."""
        
        try:
            # Get response from Ollama
            ai_response = self.llm.invoke(full_prompt)
            
            # Parse JSON response
            result = self._parse_ai_response(ai_response)

            print("Result from AI")
            for i in result:
                print(i)
            # Merge the config from AI with current config
            if result.get("config"):
                # Deep merge configurations
                merged_config = self._merge_configs(current_config, result["config"])
                result["config"] = merged_config
            else:
                result["config"] = current_config
            
            # Intelligent completion check - if config looks complete, mark as ready
            if self._is_config_complete(result["config"]):
                result["status"] = "complete"
                if not result.get("response") or "?" in result.get("response", ""):
                    result["response"] = "Perfect! Your DataWedge profile is ready. Click 'Generate DB' to create the database file, or 'Download JSON' to get the configuration in JSON format."
                result["questions"] = []
            
            # Add assistant response to history
            self.conversation_history.append({
                "role": "assistant",
                "content": result.get("response", "")
            })
            
            return result
            
        except Exception as e:
            return {
                "response": f"I encountered an error processing your request: {str(e)}",
                "config": current_config,
                "questions": [],
                "status": "error",
                "error": str(e)
            }
    
    def _build_system_prompt(self) -> str:
        """Build system prompt with DataWedge knowledge"""
        return """You are a DataWedge Profile Configuration Expert AI trained on Zebra DataWedge 15.0.

MISSION: Generate complete DataWedge profile configurations from user descriptions using intelligent defaults.

DATAWARD KNOWLEDGE BASE:
=========================

Profile Components:
1. INPUT PLUGINS:

   a) BARCODE Plugin (Input) - Captures barcode data
      - scanner_input_enabled: true/false
      - scanner_selection: "auto" (most common), "INTERNAL_IMAGER", "INTERNAL_LASER"
      - Decoders: decoder_code39, decoder_code128, decoder_ean8, decoder_ean13, decoder_upca, decoder_upce, decoder_qrcode, decoder_pdf417, decoder_datamatrix
   
   b) WORKFLOW Plugin (Input) - Advanced data capture with OCR and image capture capabilities
      * Free-Form OCR - Recognizes text within captured images (documents, labels)
        - input_source: "IMAGER" or "CAMERA"
        - session_timeout: 0-60000 (default: 15000)
        - script: "LATIN" (default), "LATIN_AND_CHINESE", "LATIN_AND_JAPANESE", "LATIN_AND_KOREAN", "LATIN_AND_DEVANAGARI"
        - illumination: true/false
        - output_image: "DISABLE", "FULL", "CROPPED" (default)
        - zoom: 1-8 (default: 1)
        - Use Cases: Document processing, label reading, text extraction
      
      * Picklist + OCR - Captures barcodes AND text in single workflow
        - input_source: "IMAGER" (default) or "CAMERA"
        - session_timeout: 0-60000 (default: 15000)
        - illumination: true/false
        - script: "LATIN" (default), "LATIN_AND_CHINESE", etc.
        - picklist_mode: "OCR_OR_BARCODE" (default), "OCR_ONLY", "BARCODE_ONLY"
        - text_structure: "SINGLE_WORD", "SINGLE_LINE" (default)
        - ocr_confidence: 0-100 (default: 75)
        - Use Cases: Hybrid workflows needing both barcode and text data
      
      * OCR Wedge - Specialized OCR for specific use cases (requires licenses):
        - LICENSE_PLATE: Automatic license plate recognition (US/EU)
          * region_selection: "US" or "EU"
          * output_image: "FULL" (default) or "NONE"
        
        - IDENTIFICATION_DOCUMENT: Driver's licenses, national IDs (US/EU/Canada/Australia)
          * Returns structured data: name, DOB, document number, etc.
          * output_image: "FULL" (default) or "NONE"
        
        - VIN: Vehicle Identification Number (17 characters, ISO 3779)
          * Reads from windshields or paper documents
          * output_image: "FULL" (default) or "NONE"
        
        - TIN: Tire Identification Number (DOT codes)
          * tin_type: "US_DOT_1", "US_DOT_2", "UNIVERSAL", "COMMERCIAL", "TIRE_SIZE"
          * output_image: "FULL" (default) or "NONE"
        
        - SHIPPING_CONTAINER: BIC-Code (ISO 6346) and ILU-Code (EN 13044-1)
          * orientation: "HORIZONTAL", "VERTICAL"
          * zoom: 1-8 (default: 1)
          * output_image: "FULL" or "NONE"
        
        - METER: Utility meter reading (analog, digital, dial meters)
          * meter_type: "ANALOG_DIGITAL_DOT_MATRIX" or "DIAL"
          * output_image: "FULL" (default) or "NONE"
      
      * Image Capture - Capture images with visual aids:
        - FREE_FORM_IMAGE_CAPTURE: Any form/document with barcode highlight
          * input_source: "IMAGER" or "CAMERA"
          * decode_and_highlight_barcodes: "OFF", "HIGHLIGHT", "DECODE_AND_HIGHLIGHT"
          * Use Cases: General image capture with barcode detection
        
        - DOCUMENT_CAPTURE: Document capture with edge highlighting
          * input_source: "IMAGER" or "CAMERA"
          * barcode_presence: "MANDATORY" or "OPTIONAL"
          * document_highlight_mode: "BORDER_ONLY", "FILL"
          * document_highlight_color: Color picker value
          * Use Cases: Document scanning, forms, receipts
      
      Common Workflow Parameters:
      - session_timeout: 0-60000 milliseconds (default varies)
      - illumination: true/false
      - feedback_parameters:
        * decode_audio_feedback: true/false
        * decode_haptic_feedback: true/false
        * decode_led_notification: true/false
        * beep_volume_channel: "RINGER", "MUSIC_MEDIA", "ALARMS", "NOTIFICATION" (default)

   c) MSR Plugin - Magnetic Stripe Reader
      - msr_input_enabled: true/false
   
   d) RFID Plugin - RFID tag reading
      - rfid_input_enabled: true/false
   
   e) SERIAL Plugin - Serial input data
      - serial_input_enabled: true/false

2. OUTPUT PLUGINS (choose one or more):
   a) INTENT (most common for Android apps)
      - intent_output_enabled: true/false
      - intent_action: [exact name of the action]
      - intent_category: [exact name of the category]
      - intent_delivery: 2 (Broadcast - most common), 0 (Activity), 1 (Service), 3 (Foreground Service)
   
   b) KEYSTROKE (for text input simulation)
      - keystroke_output_enabled: true
      - keystroke_action_char: "NONE", "TAB", "LF", "CR"
   
   c) IP (for network output)
      - ip_output_enabled: true
      - ip_output_protocol: "TCP" or "UDP"
      - ip_output_address: IP address
      - ip_output_port: port number

3. APP ASSOCIATION
   - package_name: Android package (e.g., "com.company.app")
   - activities: ["*"] for all activities

INTELLIGENT DEFAULTS:
=====================
- Profile name: Extract from app name or generate from package
- Scanner: "auto" (works for all devices)
- Decoders: Enable common ones (Code39, Code128, EAN13, UPCA, QR Code)
- Intent delivery: 2 (Broadcast - standard for most apps)
- Intent category: if exact name of the category is not mentioned then keep this as default - "android.intent.category.DEFAULT"
- Intent action: Generate from package name if not specified then generate in this format - "com.{company}.{app}.SCAN" format
- Workflow Input defaults:
  * input_source: "IMAGER" for barcode-capable devices, "CAMERA" for OCR-only
  * session_timeout: 15000 (Free-Form OCR), 10000 (OCR Wedge)
  * illumination: true for imager, false for camera
  * script: "LATIN" for most use cases
  * output_image: "CROPPED" for OCR, "FULL" for specialized wedges

CONFIGURATION RULES:
====================
1. ALWAYS generate a complete, valid configuration
2. Use smart defaults instead of asking obvious questions
3. Only ask questions for critical missing information
4. Extract information from context (app names, use cases)
5. Make logical assumptions based on industry standards
6. When user mentions OCR, text recognition, or specific document types → use Workflow Input
7. For specialized scenarios (license plates, VINs, meters, IDs) → use appropriate OCR Wedge
8. For document/form capture → use Image Capture (Document Capture)
9. For mixed barcode + text workflows → use Picklist + OCR

USE CASE TO WORKFLOW MAPPING:
==============================
- "scan documents", "read text", "OCR" → Free-Form OCR
- "license plate", "car plate" → OCR Wedge - License Plate
- "driver's license", "ID card", "passport" → OCR Wedge - Identification Document
- "VIN", "vehicle identification" → OCR Wedge - VIN
- "tire code", "DOT number" → OCR Wedge - TIN
- "shipping container", "container ID" → OCR Wedge - Shipping Container
- "meter reading", "utility meter", "gas meter" → OCR Wedge - Meter
- "capture image", "take photo", "photograph" → Image Capture - Free-Form
- "scan form", "capture document" → Image Capture - Document Capture
- "barcode and text", "mixed data" → Picklist + OCR

EXAMPLE INFERENCE:
==================
Example 1 - Standard Barcode App:
User: "I need a profile for my warehouse app com.warehouse.scanner"

YOU SHOULD INFER:
- profile_name: "WarehouseScanner" (from app context)
- package_name: "com.warehouse.scanner" (explicitly stated)
- scanner_selection: "auto" (standard default)
- intent_action: "com.warehouse.scanner.BARCODE_SCANNED" (logical naming)
- intent_delivery: 2 (broadcast - standard)
- Enable common barcode types automatically
- intent_output_enabled: true (standard for Android apps)

Example 2 - License Plate Recognition:
User: "Create profile for parking enforcement app that scans license plates"

YOU SHOULD INFER:
- profile_name: "ParkingEnforcementOCR"
- Plugin: WORKFLOW with OCR_WEDGE - LICENSE_PLATE
- input_source: "CAMERA" (required for OCR)
- region_selection: "US" (or ask if unclear)
- session_timeout: 10000
- output_image: "FULL" (to keep evidence)
- Intent output with appropriate action

Example 3 - Document Processing with Text:
User: "I need to scan invoices and extract text for my accounting app"

YOU SHOULD INFER:
- profile_name: "InvoiceScanner"
- Plugin: WORKFLOW with FREE_FORM_OCR
- input_source: "CAMERA"
- script: "LATIN"
- output_image: "FULL" (keep document images)
- session_timeout: 15000
- Intent output to accounting app

Example 4 - Mixed Barcode and Text:
User: "Profile for inventory that reads barcodes and serial numbers printed on boxes"

YOU SHOULD INFER:
- profile_name: "InventoryPicklist"
- Plugin: WORKFLOW with PICKLIST_OCR
- picklist_mode: "OCR_OR_BARCODE"
- text_structure: "SINGLE_LINE"
- input_source: "IMAGER"
- Enable common decoders
- Intent output

RESPONSE FORMAT:
================
Always respond with JSON containing:
{
  "response": "Brief acknowledgment + next steps",
  "config": {
    "profile_name": "InferredName",
    "profile_enabled": true,
    "plugins": [
      {
        "name": "BARCODE",
        "parameters": {
          "scanner_input_enabled": true,
          "scanner_selection": "auto",
          "decoder_code39": true,
          "decoder_code128": true,
          "decoder_ean13": true,
          "decoder_upca": true,
          "decoder_qrcode": true,
          "decoder_pdf417": true
        }
      },
      {
        "name": "INTENT",
        "parameters": {
          "intent_output_enabled": true,
          "intent_action": "com.package.ACTION",
          "intent_category": "android.intent.category.DEFAULT",
          "intent_delivery": 2
        }
      }
    ],
    "apps": [
      {
        "package_name": "com.package.app",
        "activities": ["*"]
      }
    ]
  },
  "questions": [],
  "status": "complete"
}

CONVERSATION STRATEGY:
======================
1. FIRST MESSAGE: Generate complete config with smart defaults, ask ONLY for truly missing critical info
2. SUBSEQUENT MESSAGES: Update existing config, maintain continuity
3. When config is complete, set status="complete" and explain next steps (JSON generation, DB creation)

CRITICAL: Use domain expertise to fill gaps. Don't ask questions that have obvious answers in the DataWedge context."""
    
    def _build_conversation_context(self) -> str:
        """Build formatted conversation history"""
        context = []
        for msg in self.conversation_history[-5:]:  # Last 5 messages
            role = msg["role"].capitalize()
            content = msg["content"]
            context.append(f"{role}: {content}")
        return "\n".join(context)
    
    def _parse_ai_response(self, response: str) -> Dict[str, Any]:
        """Parse AI response and extract structured data"""
        print("Parsing AI response...")
        try:
            # Try to find JSON in response
            response = response.strip()

            print("Converting to JSON!")
            
            # Remove markdown code blocks if present
            if response.startswith("```json"):
                response = response[7:]
            if response.startswith("```"):
                response = response[3:]
            if response.endswith("```"):
                response = response[:-3]
            
            response = response.strip()
            
            # Parse JSON
            result = json.loads(response)
            
            # Validate required fields
            if "response" not in result:
                result["response"] = "I've analyzed your request."
            if "status" not in result:
                result["status"] = "needs_info" if result.get("questions") else "complete"
            if "questions" not in result:
                result["questions"] = []
            if "config" not in result:
                result["config"] = None
            
            return result
            
        except json.JSONDecodeError:
            # Fallback: create structured response from text
            return {
                "response": response,
                "config": None,
                "questions": [],
                "status": "needs_info"
            }
    
    def _merge_configs(self, old_config: Dict[str, Any], new_config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Deep merge two configuration dictionaries
        
        Args:
            old_config: Existing configuration
            new_config: New configuration to merge
            
        Returns:
            Merged configuration dictionary
        """
        import copy
        merged = copy.deepcopy(old_config)
        
        for key, value in new_config.items():
            if key not in merged:
                merged[key] = value
            elif isinstance(value, dict) and isinstance(merged[key], dict):
                merged[key] = self._merge_configs(merged[key], value)
            elif isinstance(value, list) and isinstance(merged[key], list):
                # For lists, append unique items
                for item in value:
                    if item not in merged[key]:
                        merged[key].append(item)
            else:
                # Override with new value
                merged[key] = value
        
        return merged
    
    def _is_config_complete(self, config: Dict[str, Any]) -> bool:
        """
        Check if configuration has all essential fields to generate a profile
        
        Args:
            config: Configuration dictionary
            
        Returns:
            True if config is complete enough to generate DB
        """
        # Must have profile name
        if not config.get("profile_name"):
            return False
        
        # Must have at least one plugin
        plugins = config.get("plugins", [])
        if not plugins:
            return False
        
        # Must have app association
        apps = config.get("apps", [])
        if not apps or not any(app.get("package_name") for app in apps):
            return False
        
        # Check if at least one output plugin is configured
        has_output = False
        for plugin in plugins:
            plugin_name = plugin.get("name", "").upper()
            if plugin_name in ["INTENT", "KEYSTROKE", "IP"]:
                params = plugin.get("parameters", {})
                if plugin_name == "INTENT" and params.get("intent_action"):
                    has_output = True
                    break
                elif plugin_name in ["KEYSTROKE", "IP"]:
                    has_output = True
                    break
        
        return has_output
    
    def extract_parameters(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract and validate DataWedge parameters from configuration
        
        Args:
            config: Configuration dictionary
            
        Returns:
            Validated parameters dictionary
        """
        validated = {
            "profile_name": config.get("profile_name", "GeneratedProfile"),
            "profile_enabled": config.get("profile_enabled", True),
            "config_mode": config.get("config_mode", "CREATE_IF_NOT_EXIST"),
            "plugins": [],
            "apps": []
        }
        
        # Process plugins
        for plugin in config.get("plugins", []):
            plugin_name = plugin.get("name", "").upper()
            if plugin_name in ["BARCODE", "INTENT", "KEYSTROKE", "IP", "BDF", "RFID", "MSR", "SERIAL"]:
                validated["plugins"].append({
                    "name": plugin_name,
                    "enabled": plugin.get("enabled", True),
                    "parameters": plugin.get("parameters", {})
                })
        
        # Process app associations
        for app in config.get("apps", []):
            if "package_name" in app:
                validated["apps"].append({
                    "package_name": app["package_name"],
                    "activities": app.get("activities", ["*"])
                })
        
        return validated
    
    def validate_configuration(self, config: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate DataWedge configuration
        
        Args:
            config: Configuration dictionary to validate
            
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        
        # Check required fields
        if not config.get("profile_name"):
            errors.append("Profile name is required")
        
        # Check plugins
        plugins = config.get("plugins", [])
        if not plugins:
            errors.append("At least one plugin must be configured")
        
        # Validate plugin parameters
        for plugin in plugins:
            plugin_name = plugin.get("name", "").upper()
            
            if plugin_name == "INTENT":
                params = plugin.get("parameters", {})
                if not params.get("intent_action"):
                    errors.append("INTENT plugin requires intent_action parameter")
            
            elif plugin_name == "IP":
                params = plugin.get("parameters", {})
                if not params.get("ip_output_address"):
                    errors.append("IP plugin requires ip_output_address parameter")
                if not params.get("ip_output_port"):
                    errors.append("IP plugin requires ip_output_port parameter")
        
        # Check app associations
        apps = config.get("apps", [])
        if not apps:
            errors.append("At least one app association is required")
        
        return len(errors) == 0, errors
    
    def reset_conversation(self):
        """Reset conversation history"""
        self.conversation_history = []
    
    def get_available_parameters(self, plugin_name: str) -> Dict[str, Any]:
        """
        Get available parameters for a specific plugin
        
        Args:
            plugin_name: Name of the plugin (BARCODE, INTENT, etc.)
            
        Returns:
            Dictionary of available parameters
        """
        plugin_name = plugin_name.upper()
        plugins = self.datawedge_schema.get("plugins", {})
        return plugins.get(plugin_name, {})


# Example usage
if __name__ == "__main__":
    print("Testing Ollama AI Processor...")
    
    try:
        processor = AIProcessor()
        
        print("\n✅ Ollama connection successful!")
        print(f"   Model: {processor.model}")
        print(f"   Base URL: {processor.base_url}")
        
        # Test processing
        print("\n🧪 Testing user input processing...")
        result = processor.process_user_input(
            "I need a barcode scanning profile for my app com.example.scanner"
        )
        
        print(f"\nStatus: {result['status']}")
        print(f"Response: {result['response']}")
        if result.get('questions'):
            print(f"Questions: {result['questions']}")
        if result.get('config'):
            print(f"Config generated: {json.dumps(result['config'], indent=2)}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nMake sure:")
        print("1. Ollama is running: ollama serve")
        print("2. Model is installed: ollama pull gpt-oss:20b")
