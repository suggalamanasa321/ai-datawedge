"""
Main Flask Application
Provides REST API for the DataWedge Profile Chatbot
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import json
from dotenv import load_dotenv
from typing import Dict, Any

from ai_processor_ollama import AIProcessor
from datawedge_parser import DataWedgeParser, DataWedgeProfile
from db_generator_new import DataWedgeDBGenerator
from datawedge_json_formatter import DataWedgeJSONFormatter

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Initialize components
ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
ollama_model = os.getenv("OLLAMA_MODEL", "gpt-oss:20b")
ai_processor = AIProcessor(base_url=ollama_base_url, model=ollama_model)
parser = DataWedgeParser()
db_generator = DataWedgeDBGenerator()
json_formatter = DataWedgeJSONFormatter()

# Session storage (in production, use Redis or database)
sessions = {}


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "ai_provider": "ollama",
        "ai_model": ollama_model
    })


@app.route('/api/chat', methods=['POST'])
def chat():
    """
    Main chat endpoint for processing user messages.
    
    Expected JSON:
    {
        "session_id": "unique_session_id",
        "message": "user message",
        "current_config": {...}
    }
    
    Returns:
    {
        "response": "bot response",
        "understood": {...},
        "missing": [...],
        "questions": [...],
        "ready": false,
        "config": {...}
    }
    """
    try:
        data = request.json
        print("shreeraksha checking data:")
        print(data)
        session_id = data.get('session_id', 'default')
        message = data.get('message', '')
        current_config = data.get('current_config', {})
        
        # Get or create session-specific AI processor
        if session_id not in sessions:
            sessions[session_id] = {
                "ai_processor": AIProcessor(base_url=ollama_base_url, model=ollama_model),
                "config": {}
            }
        
        session = sessions[session_id]
        session_ai = session["ai_processor"]
        
        # Update session config
        session["config"].update(current_config)
        
        # Process the message
        response = session_ai.process_user_input(message, session["config"])
        
        # Update session config with new understood parameters
        if "understood" in response:
            session["config"].update(response["understood"])
            response["current_config"] = session["config"]
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({
            "error": str(e),
            "response": "I apologize, but I encountered an error processing your request. Please try again."
        }), 500


@app.route('/api/validate', methods=['POST'])
def validate_config():
    """
    Validate a configuration.
    
    Expected JSON:
    {
        "config": {...}
    }
    
    Returns:
    {
        "valid": true/false,
        "errors": [...],
        "warnings": [...]
    }
    """
    try:
        data = request.json
        config = data.get('config', {})
        
        # Parse into DataWedgeProfile
        profile = parser.parse_user_config(config)
        
        # Validate
        is_valid, errors = profile.validate()
        
        # Use AI for additional validation
        ai_validation = ai_processor.validate_configuration(profile.to_intent_bundle())
        
        return jsonify({
            "valid": is_valid and ai_validation.get("valid", True),
            "errors": errors + ai_validation.get("errors", []),
            "warnings": ai_validation.get("warnings", [])
        })
    
    except Exception as e:
        return jsonify({
            "valid": False,
            "errors": [str(e)]
        }), 500


@app.route('/api/generate', methods=['POST'])
def generate_profile():
    """
    Generate a DataWedge profile database file (.db format).
    
    Expected JSON:
    {
        "config": {...},
        "db_name": "optional_name.db"
    }
    
    Returns:
    {
        "success": true,
        "db_path": "path/to/file.db",
        "profile_name": "ProfileName",
        "json_config": {...},
        "download_url": "/api/download/file.db"
    }
    """
    try:
        data = request.json
        config = data.get('config', {})
        db_name = data.get('db_name')
        
        if not config:
            return jsonify({
                "success": False,
                "error": "No configuration provided"
            }), 400
        
        # Generate DataWedge JSON format first (for validation and preview)
        datawedge_json = json_formatter.generate_datawedge_json(config)
        
        # Validate JSON structure
        is_valid, errors = json_formatter.validate_json(datawedge_json)
        if not is_valid:
            return jsonify({
                "success": False,
                "errors": errors,
                "json_config": datawedge_json
            }), 400
        
        # Generate database file from config
        db_path = db_generator.create_profile_db(config, db_name)
        
        # Get profile name
        profile_name = config.get("profile_name", config.get("PROFILE_NAME", "GeneratedProfile"))
        
        # Get database statistics
        import sqlite3
        import os
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Count records in each table
        cursor.execute("SELECT COUNT(*) FROM profiles")
        profile_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM applist")
        app_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM plugin_input_scanner")
        scanner_params = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM plugin_output_intent")
        intent_params = cursor.fetchone()[0]
        
        conn.close()
        
        summary = {
            "db_size": os.path.getsize(db_path),
            "tables_populated": {
                "profiles": profile_count,
                "applist": app_count,
                "scanner_parameters": scanner_params,
                "intent_parameters": intent_params
            }
        }
        
        return jsonify({
            "success": True,
            "db_path": db_path,
            "profile_name": profile_name,
            "summary": summary,
            "json_config": datawedge_json,
            "download_url": f"/api/download/{os.path.basename(db_path)}"
        })
    
    except Exception as e:
        import traceback
        print(f"Error generating profile: {traceback.format_exc()}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/download/<filename>', methods=['GET'])
def download_file(filename):
    """Download a generated database file."""
    try:
        # Sanitize filename to prevent directory traversal
        filename = os.path.basename(filename)
        file_path = os.path.join(db_generator.output_dir, filename)
        
        print(f"Download request for: {filename}")
        print(f"Looking in directory: {db_generator.output_dir}")
        print(f"Full path: {file_path}")
        print(f"File exists: {os.path.exists(file_path)}")
        
        if os.path.exists(file_path):
            return send_file(
                file_path, 
                as_attachment=True, 
                download_name=filename,
                mimetype='application/x-sqlite3'
            )
        else:
            # List files in directory for debugging
            files = os.listdir(db_generator.output_dir) if os.path.exists(db_generator.output_dir) else []
            print(f"Files in directory: {files}")
            return jsonify({
                "error": "File not found",
                "requested": filename,
                "directory": db_generator.output_dir,
                "available_files": files
            }), 404
    except Exception as e:
        import traceback
        print(f"Download error: {traceback.format_exc()}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/export-json/<filename>', methods=['GET'])
def export_to_json(filename):
    """Export a database profile to JSON format."""
    try:
        db_path = os.path.join(db_generator.output_dir, filename)
        if not os.path.exists(db_path):
            return jsonify({"error": "Database file not found"}), 404
        
        json_path = db_generator.export_to_json(db_path)
        return send_file(json_path, as_attachment=True, 
                        download_name=os.path.basename(json_path))
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/import-json', methods=['POST'])
def import_from_json():
    """Import a profile from JSON file."""
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        
        # Save uploaded file temporarily
        temp_path = os.path.join(db_generator.output_dir, "temp_import.json")
        file.save(temp_path)
        
        # Import and create database
        db_path = db_generator.import_from_json(temp_path)
        
        # Clean up temp file
        os.remove(temp_path)
        
        summary = db_generator.get_profile_summary(db_path)
        
        return jsonify({
            "success": True,
            "db_path": db_path,
            "summary": summary,
            "download_url": f"/api/download/{os.path.basename(db_path)}"
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/reset-session/<session_id>', methods=['POST'])
def reset_session(session_id):
    """Reset a chat session."""
    if session_id in sessions:
        sessions[session_id]["ai_processor"].reset_conversation()
        sessions[session_id]["config"] = {}
    return jsonify({"success": True})


@app.route('/api/parameters/<plugin_name>', methods=['GET'])
def get_plugin_parameters(plugin_name):
    """Get available parameters for a plugin."""
    try:
        required = parser.get_required_parameters(plugin_name)
        
        return jsonify({
            "plugin_name": plugin_name,
            "required_parameters": required,
            "schema": parser.schema.get("plugins", {}).get(plugin_name, {})
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/generate-json', methods=['POST'])
def generate_json():
    """
    Generate DataWedge API-compatible JSON from configuration.
    
    Expected JSON:
    {
        "config": {...},
        "save_file": true/false,
        "filename": "optional_name.json"
    }
    
    Returns:
    {
        "success": true,
        "json_structure": {...},
        "filepath": "path/to/file.json" (if save_file=true),
        "download_url": "/api/download-json/file.json" (if save_file=true)
    }
    """
    try:
        data = request.json
        config = data.get('config', {})
        save_file = data.get('save_file', True)
        filename = data.get('filename')
        
        # Validate config has required fields
        if not config:
            return jsonify({
                "success": False,
                "error": "No configuration provided"
            }), 400
        
        # Generate DataWedge JSON structure
        datawedge_json = json_formatter.generate_datawedge_json(config)
        
        # Validate the generated JSON
        is_valid, errors = json_formatter.validate_json(datawedge_json)
        if not is_valid:
            return jsonify({
                "success": False,
                "errors": errors,
                "json_structure": datawedge_json
            }), 400
        
        response = {
            "success": True,
            "json_structure": datawedge_json,
            "valid": is_valid
        }
        
        # Save to file if requested
        if save_file:
            filepath = json_formatter.save_json_file(datawedge_json, filename=filename)
            response["filepath"] = filepath
            response["download_url"] = f"/api/download-json/{os.path.basename(filepath)}"
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/download-json/<filename>', methods=['GET'])
def download_json(filename):
    """Download a generated JSON configuration file."""
    try:
        json_dir = os.path.join(os.path.dirname(__file__), "..", "data", "generated_profiles")
        file_path = os.path.join(json_dir, filename)
        
        if os.path.exists(file_path):
            return send_file(
                file_path, 
                as_attachment=True, 
                download_name=filename,
                mimetype='application/json'
            )
        else:
            return jsonify({"error": "File not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/examples', methods=['GET'])
def get_examples():
    """Get example configurations."""
    examples = {
        "basic_barcode": {
            "profile_name": "BasicBarcodeProfile",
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
                    "name": "INTENT",
                    "parameters": {
                        "intent_output_enabled": True,
                        "intent_action": "com.example.SCAN_ACTION",
                        "intent_delivery": 2
                    }
                }
            ],
            "apps": [
                {
                    "package_name": "com.example.myapp",
                    "activities": ["*"]
                }
            ]
        },
        "keystroke_output": {
            "profile_name": "KeystrokeProfile",
            "profile_enabled": True,
            "plugins": [
                {
                    "name": "BARCODE",
                    "parameters": {
                        "scanner_input_enabled": True
                    }
                },
                {
                    "name": "KEYSTROKE",
                    "parameters": {
                        "keystroke_output_enabled": True,
                        "keystroke_action_char": "TAB"
                    }
                }
            ]
        }
    }
    return jsonify(examples)


if __name__ == '__main__':
    port = int(os.getenv('FLASK_PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    
    print(f"\n{'='*60}")
    print(f"DataWedge Profile Chatbot Server")
    print(f"{'='*60}")
    print(f"AI Provider: Ollama (Local)")
    print(f"AI Model: {ollama_model}")
    print(f"Ollama URL: {ollama_base_url}")
    print(f"Server running on: http://localhost:{port}")
    print(f"Health check: http://localhost:{port}/api/health")
    print(f"{'='*60}\n")
    
    app.run(host='0.0.0.0', port=port, debug=debug)
