# DataWedge Profile Chatbot - Complete Project Documentation

**Version:** 1.0  
**Date:** December 9, 2025  
**Technology Stack:** Python, Flask, LangChain, Ollama, HTML5, CSS3, JavaScript

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [Project Overview](#project-overview)
3. [System Architecture](#system-architecture)
4. [Technology Stack](#technology-stack)
5. [Installation Guide](#installation-guide)
6. [Component Details](#component-details)
7. [API Documentation](#api-documentation)
8. [Database Schema](#database-schema)
9. [User Guide](#user-guide)
10. [Development Guide](#development-guide)
11. [Troubleshooting](#troubleshooting)
12. [Future Enhancements](#future-enhancements)

---

## Executive Summary

### Purpose
The DataWedge Profile Chatbot is an intelligent conversational interface that simplifies the creation of DataWedge configuration profiles for Zebra mobile devices. Instead of manually configuring complex settings through traditional interfaces, users can describe their requirements in natural language, and the system automatically generates the appropriate configuration files.

### Key Features
- **Natural Language Interface**: Conversational AI-powered chatbot
- **Intelligent Configuration**: Automated DataWedge profile generation
- **Local AI Processing**: Uses Ollama (gpt-oss:20b) - no cloud APIs required
- **Real-time Validation**: Immediate feedback on configuration correctness
- **Database Generation**: Creates SQLite `.db` files compatible with Zebra devices
- **Session Management**: Maintains context across conversations
- **Responsive Design**: Works on desktop, tablet, and mobile devices

### Benefits
- **Time Savings**: Reduces configuration time from hours to minutes
- **Error Reduction**: AI-assisted validation prevents common mistakes
- **No Expertise Required**: Users don't need deep DataWedge knowledge
- **Privacy**: All processing happens locally, no data sent to cloud
- **Cost Effective**: No API costs, runs entirely on local hardware

---

## Project Overview

### What is DataWedge?
DataWedge is a configuration utility provided by Zebra Technologies for their mobile computers (scanners, RFID readers, etc.). It enables data capture from various input sources and delivery to Android applications through different output methods.

### Problem Statement
Traditional DataWedge configuration requires:
- Deep understanding of plugin architecture
- Manual XML/configuration file editing
- Knowledge of Android intent systems
- Trial-and-error testing on actual devices
- Complex parameter relationships

### Solution
This project provides an AI-powered chatbot that:
1. Understands user requirements in plain English
2. Asks clarifying questions when needed
3. Builds complete, validated configurations
4. Generates deployment-ready database files
5. Provides immediate feedback and validation

---

## System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                           │
│                    (Web Browser - Frontend)                      │
│  ┌────────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│  │  Chat Window   │  │   Config     │  │   Validation     │   │
│  │                │  │   Preview    │  │   Display        │   │
│  └────────────────┘  └──────────────┘  └──────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              ↕ HTTP/JSON API
┌─────────────────────────────────────────────────────────────────┐
│                        BACKEND SERVER                            │
│                      (Python Flask API)                          │
│  ┌────────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│  │  API Routes    │  │   Session    │  │   Validation     │   │
│  │  /api/chat     │  │   Manager    │  │   Engine         │   │
│  │  /api/generate │  │              │  │                  │   │
│  └────────────────┘  └──────────────┘  └──────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              ↕
┌─────────────────────────────────────────────────────────────────┐
│                      PROCESSING LAYER                            │
│  ┌────────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│  │  AI Processor  │  │  DataWedge   │  │  Database        │   │
│  │  (LangChain)   │  │  Parser      │  │  Generator       │   │
│  └────────────────┘  └──────────────┘  └──────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              ↕
┌─────────────────────────────────────────────────────────────────┐
│                          AI ENGINE                               │
│                    (Ollama + gpt-oss:20b)                       │
│                   Local LLM Inference Engine                     │
└─────────────────────────────────────────────────────────────────┘
```

### Data Flow

```
User Input
    ↓
Frontend (chat.js)
    ↓ POST /api/chat
Backend (app.py)
    ↓
AI Processor (ai_processor_ollama.py)
    ↓
Ollama LLM (gpt-oss:20b)
    ↓ AI Response (JSON)
AI Processor (parse & merge config)
    ↓
Backend (validate & return)
    ↓ JSON Response
Frontend (display & update UI)
    ↓
User sees response + config preview
    ↓ (When complete)
User clicks "Generate Database"
    ↓ POST /api/generate
DataWedge Parser (validate & convert)
    ↓
Database Generator (create SQLite file)
    ↓
Download .db file
```

---

## Technology Stack

### Frontend Technologies

| Technology | Version | Purpose |
|------------|---------|---------|
| HTML5 | - | Structure and semantic markup |
| CSS3 | - | Styling, animations, responsive design |
| JavaScript (ES6+) | - | Client-side logic, API communication |
| Fetch API | - | HTTP requests to backend |

**Key Features:**
- No framework dependencies (vanilla JS)
- CSS Grid + Flexbox for layout
- Custom scrollbar styling
- Smooth animations
- Responsive design (mobile-first)

### Backend Technologies

| Technology | Version | Purpose |
|------------|---------|---------|
| Python | 3.8+ | Server-side programming language |
| Flask | 3.0.0 | Web framework for REST API |
| Flask-CORS | 4.0.0 | Cross-origin resource sharing |
| python-dotenv | 1.0.0 | Environment variable management |
| pydantic | 2.5.3 | Data validation |

**Key Features:**
- RESTful API design
- Session-based conversation management
- CORS enabled for local development
- Environment-based configuration

### AI/ML Technologies

| Technology | Version | Purpose |
|------------|---------|---------|
| LangChain Community | 0.4.1+ | LLM framework |
| Ollama | 0.6.1+ | Local LLM server interface |
| gpt-oss:20b | - | 20 billion parameter language model |

**Key Features:**
- Local inference (no cloud dependency)
- Conversation history management
- JSON response parsing
- Context-aware processing

### Database Technologies

| Technology | Version | Purpose |
|------------|---------|---------|
| SQLite3 | Built-in | Embedded database engine |

**Key Features:**
- Zero-configuration
- Single-file databases
- Cross-platform compatibility
- Direct compatibility with Zebra devices

---

## Installation Guide

### Prerequisites

1. **Python 3.8 or higher**
   ```powershell
   python --version
   ```

2. **Ollama installed**
   - Download: https://ollama.ai/download
   - Or via winget:
   ```powershell
   winget install Ollama.Ollama
   ```

3. **gpt-oss:20b model**
   ```powershell
   ollama pull gpt-oss:20b
   ```

### Step-by-Step Installation

#### 1. Create Directory Structure
```powershell
cd c:\Automation
.\create_dirs.ps1
```

This creates:
- `data\generated_profiles\` - Output database files
- `data\sample_profiles\` - Example profiles

#### 2. Install Python Dependencies
```powershell
pip install -r backend\requirements.txt
```

Dependencies installed:
- flask==3.0.0
- flask-cors==4.0.0
- langchain-community>=0.2.0
- ollama>=0.1.6
- python-dotenv==1.0.0
- pydantic==2.5.3

#### 3. Configure Environment
```powershell
copy .env.example .env
```

Edit `.env` file:
```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=gpt-oss:20b
AI_PROVIDER=ollama
FLASK_PORT=5000
FLASK_DEBUG=True
DB_OUTPUT_PATH=./data/generated_profiles/
```

#### 4. Start Ollama Server
```powershell
ollama serve
```
Keep this terminal open. Ollama runs on port 11434.

#### 5. Verify Ollama
```powershell
ollama list
curl http://localhost:11434
```

Should show `gpt-oss:20b` model and "Ollama is running" message.

#### 6. Start Backend Server
Open new terminal:
```powershell
cd c:\Automation
python backend\app.py
```

You should see:
```
============================================================
DataWedge Profile Chatbot Server
============================================================
AI Provider: Ollama (Local)
AI Model: gpt-oss:20b
Ollama URL: http://localhost:11434
Server running on: http://localhost:5000
Health check: http://localhost:5000/api/health
============================================================
```

#### 7. Open Frontend
**Option A:** Double-click `frontend\index.html`  
**Option B:** Navigate to `http://localhost:5000` in browser

---

## Component Details

### 1. Frontend Components

#### **index.html** - Structure

**Main Sections:**
```html
<div class="container">
  <!-- Header -->
  <header class="header">
    <h1>DataWedge Profile Chatbot</h1>
    <div class="header-actions">
      <button id="resetBtn">Reset</button>
      <button id="examplesBtn">Examples</button>
    </div>
  </header>
  
  <!-- Main Content -->
  <div class="main-content">
    <!-- Chat Section -->
    <div class="chat-section">
      <div class="chat-messages" id="chatMessages"></div>
      <form class="chat-input" id="chatForm">
        <textarea id="messageInput"></textarea>
        <button type="submit">Send</button>
      </form>
    </div>
    
    <!-- Config Panel -->
    <div class="config-panel">
      <div class="config-preview"></div>
      <div class="validation-results"></div>
      <button id="generateBtn">Generate Database</button>
    </div>
  </div>
</div>
```

**Message Templates:**
```html
<!-- Bot Message -->
<div class="message bot-message">
  <div class="avatar">🤖</div>
  <div class="message-content">${text}</div>
</div>

<!-- User Message -->
<div class="message user-message">
  <div class="message-content">${text}</div>
  <div class="avatar">👤</div>
</div>
```

#### **chat.js** - Logic

**Core Functions:**

1. **sendMessage()** - Sends user input to backend
```javascript
async function sendMessage() {
    const message = messageInput.value.trim();
    
    const response = await fetch(`${API_BASE_URL}/chat`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            session_id: SESSION_ID,
            message: message,
            current_config: currentConfig
        })
    });
    
    const data = await response.json();
    addBotMessage(data.response);
    updateConfigPreview(data.config);
}
```

2. **updateConfigPreview()** - Displays current configuration
```javascript
function updateConfigPreview(config) {
    configPreview.innerHTML = `
        <pre>${JSON.stringify(config, null, 2)}</pre>
    `;
    
    if (config.status === 'complete') {
        generateBtn.disabled = false;
    }
}
```

3. **generateDatabase()** - Creates .db file
```javascript
async function generateDatabase() {
    const response = await fetch(`${API_BASE_URL}/generate`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({config: currentConfig})
    });
    
    const data = await response.json();
    if (data.success) {
        downloadFile(data.filename);
    }
}
```

#### **styles.css** - Design

**Layout System:**
```css
/* Grid Layout */
.main-content {
    display: grid;
    grid-template-columns: 1fr 500px;
    height: calc(100vh - 240px);
}

/* Flexbox for Messages */
.chat-messages {
    display: flex;
    flex-direction: column;
    overflow-y: scroll;
}
```

**Color Scheme:**
```css
:root {
    --primary-color: #007bff;
    --secondary-color: #6c757d;
    --success-color: #28a745;
    --danger-color: #dc3545;
    --warning-color: #ffc107;
}
```

**Custom Scrollbar:**
```css
.chat-messages::-webkit-scrollbar {
    width: 10px;
}

.chat-messages::-webkit-scrollbar-thumb {
    background: #667eea;
    border-radius: 5px;
}
```

---

### 2. Backend Components

#### **app.py** - Flask Server

**Initialization:**
```python
app = Flask(__name__)
CORS(app)

# Environment variables
ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
ollama_model = os.getenv("OLLAMA_MODEL", "gpt-oss:20b")

# Initialize components
ai_processor = AIProcessor(base_url=ollama_base_url, model=ollama_model)
parser = DataWedgeParser()
db_generator = DataWedgeDBGenerator()
json_formatter = DataWedgeJSONFormatter()

# Session storage
sessions = {}
```

**API Routes:**

1. **Health Check**
```python
@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        "status": "healthy",
        "ai_provider": "ollama",
        "ai_model": ollama_model
    })
```

2. **Chat Endpoint**
```python
@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    session_id = data.get('session_id', 'default')
    message = data.get('message', '')
    current_config = data.get('current_config', {})
    
    # Get or create session
    if session_id not in sessions:
        sessions[session_id] = {
            "ai_processor": AIProcessor(
                base_url=ollama_base_url, 
                model=ollama_model
            ),
            "config": {}
        }
    
    session = sessions[session_id]
    
    # Process message
    response = session["ai_processor"].process_user_input(
        message, 
        session["config"]
    )
    
    # Update session config
    if response.get("config"):
        session["config"] = response["config"]
    
    return jsonify(response)
```

3. **Validate Endpoint**
```python
@app.route('/api/validate', methods=['POST'])
def validate_config():
    config = request.json.get('config', {})
    
    profile = parser.parse_user_config(config)
    is_valid, errors = profile.validate()
    
    return jsonify({
        "valid": is_valid,
        "errors": errors
    })
```

4. **Generate Endpoint**
```python
@app.route('/api/generate', methods=['POST'])
def generate_db():
    config = request.json.get('config', {})
    
    # Parse and validate
    profile = parser.parse_user_config(config)
    is_valid, errors = profile.validate()
    
    if not is_valid:
        return jsonify({
            "success": False,
            "errors": errors
        }), 400
    
    # Generate database
    bundle = profile.to_intent_bundle()
    filename = f"{profile.profile_name}.db"
    db_path = db_generator.create_profile_db(bundle, filename)
    
    return jsonify({
        "success": True,
        "filename": filename,
        "path": db_path
    })
```

5. **Download Endpoint**
```python
@app.route('/api/download/<filename>', methods=['GET'])
def download_file(filename):
    file_path = os.path.join('data', 'generated_profiles', filename)
    return send_file(file_path, as_attachment=True)
```

#### **ai_processor_ollama.py** - AI Engine

**Class Structure:**
```python
class AIProcessor:
    def __init__(self, base_url=None, model=None):
        self.base_url = base_url or "http://localhost:11434"
        self.model = model or "gpt-oss:20b"
        self.conversation_history = []
        
        # Initialize Ollama
        self.llm = Ollama(
            model=self.model,
            base_url=self.base_url,
            temperature=0.7,
            top_p=0.9,
            num_ctx=4096
        )
```

**Main Processing Method:**
```python
def process_user_input(self, user_input, current_config=None):
    # Add to conversation history
    self.conversation_history.append({
        "role": "user",
        "content": user_input
    })
    
    # Build prompt
    system_prompt = self._build_system_prompt()
    conversation_context = self._build_conversation_context()
    config_context = json.dumps(current_config, indent=2)
    
    full_prompt = f"""
    {system_prompt}
    
    Conversation History:
    {conversation_context}
    
    Current Configuration:
    {config_context}
    
    User Input: {user_input}
    
    Respond with JSON containing:
    - response: Natural language reply
    - config: Updated complete configuration
    - questions: Remaining questions (if any)
    - status: "complete" or "needs_info"
    """
    
    # Get AI response
    ai_response = self.llm.invoke(full_prompt)
    
    # Parse JSON
    result = self._parse_ai_response(ai_response)
    
    # Merge configurations
    if result.get("config"):
        merged = self._merge_configs(current_config, result["config"])
        result["config"] = merged
    
    return result
```

**System Prompt:**
```python
def _build_system_prompt(self):
    return """
    You are an expert assistant for Zebra DataWedge configuration.
    
    DataWedge Concepts:
    - Profiles: Named configurations
    - Plugins: BARCODE, INTENT, KEYSTROKE, IP, BDF
    - Parameters: scanner_selection, decoder_*, intent_*
    
    Strategy:
    1. Ask ALL questions at once (not one by one)
    2. Parse user responses intelligently
    3. Build complete configuration incrementally
    4. Set status="complete" when all required info gathered
    
    Required Information:
    - Profile name
    - App package name
    - Scanner type
    - Output method (Intent/Keystroke/IP)
    - Barcode types
    """
```

**Configuration Merging:**
```python
def _merge_configs(self, old_config, new_config):
    import copy
    merged = copy.deepcopy(old_config)
    
    for key, value in new_config.items():
        if key not in merged:
            merged[key] = value
        elif isinstance(value, dict):
            merged[key] = self._merge_configs(merged[key], value)
        elif isinstance(value, list):
            for item in value:
                if item not in merged[key]:
                    merged[key].append(item)
        else:
            merged[key] = value
    
    return merged
```

#### **datawedge_parser.py** - Configuration Parser

**Data Classes:**
```python
from dataclasses import dataclass
from typing import List, Dict, Optional

@dataclass
class PluginParameter:
    name: str
    value: any

@dataclass
class PluginConfig:
    name: str  # BARCODE, INTENT, KEYSTROKE, etc.
    enabled: bool
    parameters: Dict[str, any]

@dataclass
class AppAssociation:
    package_name: str
    activities: List[str]

@dataclass
class DataWedgeProfile:
    profile_name: str
    profile_enabled: bool
    config_mode: str
    plugins: List[PluginConfig]
    apps: List[AppAssociation]
    
    def validate(self) -> Tuple[bool, List[str]]:
        errors = []
        
        # Check profile name
        if not self.profile_name:
            errors.append("Profile name is required")
        
        # Check plugins
        if not self.plugins:
            errors.append("At least one plugin required")
        
        # Validate plugin parameters
        for plugin in self.plugins:
            if plugin.name == "INTENT":
                params = plugin.parameters
                if not params.get("intent_action"):
                    errors.append("Intent plugin requires intent_action")
            
            elif plugin.name == "IP":
                params = plugin.parameters
                if not params.get("ip_output_address"):
                    errors.append("IP plugin requires ip_output_address")
                if not params.get("ip_output_port"):
                    errors.append("IP plugin requires ip_output_port")
        
        # Check app associations
        if not self.apps:
            errors.append("At least one app association required")
        
        return len(errors) == 0, errors
    
    def to_intent_bundle(self) -> Dict:
        """Convert to DataWedge SET_CONFIG format"""
        bundle = {
            "PROFILE_NAME": self.profile_name,
            "PROFILE_ENABLED": "true" if self.profile_enabled else "false",
            "CONFIG_MODE": self.config_mode,
            "PLUGIN_CONFIG": {},
            "APP_LIST": []
        }
        
        # Add plugins
        plugin_configs = []
        for plugin in self.plugins:
            plugin_bundle = {
                "PLUGIN_NAME": plugin.name,
                "RESET_CONFIG": "true",
                "PARAM_LIST": {}
            }
            
            # Add parameters
            for param_name, param_value in plugin.parameters.items():
                # Convert booleans to strings
                if isinstance(param_value, bool):
                    param_value = "true" if param_value else "false"
                plugin_bundle["PARAM_LIST"][param_name] = param_value
            
            plugin_configs.append(plugin_bundle)
        
        bundle["PLUGIN_CONFIG"] = plugin_configs
        
        # Add apps
        for app in self.apps:
            bundle["APP_LIST"].append({
                "PACKAGE_NAME": app.package_name,
                "ACTIVITY_LIST": app.activities
            })
        
        return bundle
```

**Parser Class:**
```python
class DataWedgeParser:
    def parse_user_config(self, user_config: Dict) -> DataWedgeProfile:
        """Parse user-friendly config to DataWedgeProfile"""
        
        # Extract plugins
        plugins = []
        for plugin_data in user_config.get("plugins", []):
            plugin = PluginConfig(
                name=plugin_data["name"],
                enabled=plugin_data.get("enabled", True),
                parameters=plugin_data.get("parameters", {})
            )
            plugins.append(plugin)
        
        # Extract apps
        apps = []
        for app_data in user_config.get("apps", []):
            app = AppAssociation(
                package_name=app_data["package_name"],
                activities=app_data.get("activities", ["*"])
            )
            apps.append(app)
        
        # Create profile
        profile = DataWedgeProfile(
            profile_name=user_config.get("profile_name", "GeneratedProfile"),
            profile_enabled=user_config.get("profile_enabled", True),
            config_mode=user_config.get("config_mode", "CREATE_IF_NOT_EXIST"),
            plugins=plugins,
            apps=apps
        )
        
        return profile
```

#### **db_generator.py** - Database Generator

**Class Structure:**
```python
class DataWedgeDBGenerator:
    def __init__(self, output_dir="data/generated_profiles"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
```

**Database Creation:**
```python
def create_profile_db(self, config: Dict, db_name=None) -> str:
    """Create SQLite database from configuration matching Zebra DataWedge schema"""
    
    # Generate database filename
    profile_name = config.get("profile_name", "GeneratedProfile")
    if db_name is None:
        db_name = f"dwprofile_{profile_name}.db"
    
    db_path = os.path.join(self.output_dir, db_name)
    
    # Create database with Zebra-compatible schema
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create all required tables matching DataWedge structure
    self._create_schema(cursor)
    
    # Insert profile data
    self._insert_profile(cursor, config)
    
    # Insert app associations
    self._insert_apps(cursor, config)
    
    # Insert plugin configurations
    self._insert_plugins(cursor, config)
    
    conn.commit()
    conn.close()
    
    return db_path
```

**Schema Creation:**
Creates 30+ tables matching exact Zebra DataWedge structure including:
- Core tables (profiles, applist, pluginsconfiguration)
- Input plugin tables (scanner, RFID, MSR, Serial)
- Processing plugin tables (ADF, BDF, Token)
- Output plugin tables (Intent, Keystroke, IP)
- Decoder tables with per-symbology parameters

#### **datawedge_json_formatter.py** - JSON Formatter

**Purpose:** Converts user-friendly configuration format to DataWedge API-compatible JSON structure.

**Class Structure:**
```python
class DataWedgeJSONFormatter:
    def generate_datawedge_json(self, config: Dict) -> Dict:
        """
        Convert configuration to DataWedge SET_CONFIG format
        
        Input: User-friendly config
        {
            "profile_name": "MyProfile",
            "profile_enabled": true,
            "plugins": [
                {"plugin_name": "BARCODE", "params": {...}},
                {"plugin_name": "INTENT", "params": {...}}
            ],
            "apps": [{"package_name": "com.app", "activities": ["*"]}]
        }
        
        Output: DataWedge API format
        {
            "PROFILE_NAME": "MyProfile",
            "PROFILE_ENABLED": "true",
            "CONFIG_MODE": "CREATE_IF_NOT_EXIST",
            "PLUGIN_CONFIG": {
                "PLUGIN_NAME": "BARCODE",
                "RESET_CONFIG": "true",
                "PARAM_LIST": {...}
            },
            "APP_LIST": [...]
        }
        """
```

**Validation:**
```python
def validate_json(self, datawedge_json: Dict) -> Tuple[bool, List[str]]:
    """Validate DataWedge JSON structure"""
    errors = []
    
    # Check required fields
    if "PROFILE_NAME" not in datawedge_json:
        errors.append("Missing PROFILE_NAME")
    
    # Validate plugin configurations
    if "PLUGIN_CONFIG" in datawedge_json:
        for plugin in datawedge_json["PLUGIN_CONFIG"]:
            if "PLUGIN_NAME" not in plugin:
                errors.append("Plugin missing PLUGIN_NAME")
    
    return len(errors) == 0, errors
```

**File Operations:**
```python
def save_json_file(self, datawedge_json: Dict, filename=None) -> str:
    """Save DataWedge JSON to file"""
    if filename is None:
        profile_name = datawedge_json.get("PROFILE_NAME", "profile")
        filename = f"{profile_name}.json"
    
    filepath = os.path.join(self.output_dir, filename)
    with open(filepath, 'w') as f:
        json.dump(datawedge_json, f, indent=2)
    
    return filepath
```

#### **datawedge_parser.py** - Configuration Parser
        cursor.execute("""
            INSERT INTO app_associations
            (profile_id, package_name, activity_list)
            VALUES (?, ?, ?)
        """, (
            profile_id,
            app["PACKAGE_NAME"],
            json.dumps(app["ACTIVITY_LIST"])
        ))
    
    conn.commit()
    conn.close()
    
    return db_path
```

**Schema Creation:**
```python
def _create_schema(self, cursor):
    """Create database tables"""
    
    # Profile metadata
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS profile_meta (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            profile_name TEXT NOT NULL,
            profile_enabled INTEGER DEFAULT 1,
            config_mode TEXT DEFAULT 'CREATE_IF_NOT_EXIST',
            created_date TEXT,
            modified_date TEXT,
            version TEXT DEFAULT '1.0'
        )
    """)
    
    # Plugin configurations
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS plugin_config (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            profile_id INTEGER,
            plugin_name TEXT NOT NULL,
            enabled INTEGER DEFAULT 1,
            reset_config INTEGER DEFAULT 1,
            FOREIGN KEY (profile_id) REFERENCES profile_meta(id)
        )
    """)
    
    # Plugin parameters
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS plugin_parameters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plugin_id INTEGER,
            param_name TEXT NOT NULL,
            param_value TEXT,
            param_type TEXT DEFAULT 'string',
            FOREIGN KEY (plugin_id) REFERENCES plugin_config(id)
        )
    """)
    
    # App associations
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS app_associations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            profile_id INTEGER,
            package_name TEXT NOT NULL,
            activity_list TEXT,
            FOREIGN KEY (profile_id) REFERENCES profile_meta(id)
        )
    """)
    
    # DCP configuration
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS dcp_config (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            profile_id INTEGER,
            enabled INTEGER DEFAULT 0,
            configuration TEXT,
            FOREIGN KEY (profile_id) REFERENCES profile_meta(id)
        )
    """)
    
    # EKB configuration
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ekb_config (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            profile_id INTEGER,
            enabled INTEGER DEFAULT 0,
            configuration TEXT,
            FOREIGN KEY (profile_id) REFERENCES profile_meta(id)
        )
    """)
    
    # Configuration history
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS config_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            profile_id INTEGER,
            change_date TEXT,
            change_description TEXT,
            changed_by TEXT,
            FOREIGN KEY (profile_id) REFERENCES profile_meta(id)
        )
    """)
```

---

## API Documentation

### Base URL
```
http://localhost:5000/api
```

### Endpoints

#### 1. Health Check
**Endpoint:** `GET /api/health`

**Description:** Check server health and configuration

**Response:**
```json
{
  "status": "healthy",
  "ai_provider": "ollama",
  "ai_model": "gpt-oss:20b"
}
```

#### 2. Chat
**Endpoint:** `POST /api/chat`

**Description:** Process user message and return AI response

**Request Body:**
```json
{
  "session_id": "session_123",
  "message": "I need a barcode scanning profile",
  "current_config": {}
}
```

**Response:**
```json
{
  "response": "Sure! I have a few questions...",
  "config": {
    "profile_name": "ScanProfile",
    "plugins": [...]
  },
  "questions": ["Which scanner?", "Which barcodes?"],
  "status": "needs_info"
}
```

**Status Values:**
- `needs_info` - More information required
- `complete` - Configuration is ready
- `error` - Error occurred

#### 3. Validate Configuration
**Endpoint:** `POST /api/validate`

**Description:** Validate a configuration

**Request Body:**
```json
{
  "config": {
    "profile_name": "TestProfile",
    "plugins": [...],
    "apps": [...]
  }
}
```

**Response:**
```json
{
  "valid": true,
  "errors": [],
  "warnings": []
}
```

#### 4. Generate Database
**Endpoint:** `POST /api/generate`

**Description:** Generate SQLite database file

**Request Body:**
```json
{
  "config": {
    "profile_name": "MyProfile",
    "plugins": [...],
    "apps": [...]
  }
}
```

**Response:**
```json
{
  "success": true,
  "filename": "MyProfile_20251209_143022.db",
  "path": "data/generated_profiles/MyProfile_20251209_143022.db"
}
```

#### 5. Download File
**Endpoint:** `GET /api/download/<filename>`

**Description:** Download generated database file

**Response:** File download (application/octet-stream)

#### 6. Reset Session
**Endpoint:** `POST /api/reset-session/<session_id>`

**Description:** Clear session history and configuration

**Response:**
```json
{
  "success": true,
  "message": "Session reset successfully"
}
```

#### 7. Get Plugin Parameters
**Endpoint:** `GET /api/parameters/<plugin_name>`

**Description:** Get available parameters for a plugin

**Example:** `GET /api/parameters/BARCODE`

**Response:**
```json
{
  "plugin": "BARCODE",
  "parameters": {
    "scanner_input_enabled": {
      "type": "boolean",
      "default": true,
      "description": "Enable or disable scanner input"
    },
    "scanner_selection": {
      "type": "string",
      "options": ["auto", "INTERNAL_IMAGER", "INTERNAL_LASER"],
      "default": "auto",
      "description": "Select which scanner to use"
    }
  }
}
```

#### 8. Get Examples
**Endpoint:** `GET /api/examples`

**Description:** Get example configurations

**Response:**
```json
{
  "examples": [
    {
      "name": "Simple Barcode Profile",
      "description": "Basic barcode scanning with intent output",
      "config": {...}
    },
    {
      "name": "Keystroke Output",
      "description": "Barcode data as keyboard input",
      "config": {...}
    }
  ]
}
```

#### 9. Generate JSON Configuration
**Endpoint:** `POST /api/generate-json`

**Description:** Generate DataWedge API-compatible JSON from configuration

**Request Body:**
```json
{
  "config": {
    "profile_name": "MyProfile",
    "plugins": [...],
    "apps": [...]
  },
  "save_file": true,
  "filename": "optional_name.json"
}
```

**Response:**
```json
{
  "success": true,
  "json_structure": {
    "PROFILE_NAME": "MyProfile",
    "PROFILE_ENABLED": "true",
    "CONFIG_MODE": "CREATE_IF_NOT_EXIST",
    "PLUGIN_CONFIG": [...],
    "APP_LIST": [...]
  },
  "valid": true,
  "filepath": "data/generated_profiles/MyProfile.json",
  "download_url": "/api/download-json/MyProfile.json"
}
```

#### 10. Download JSON Configuration
**Endpoint:** `GET /api/download-json/<filename>`

**Description:** Download generated JSON configuration file

**Response:** File download (application/json)

#### 11. Export Database to JSON
**Endpoint:** `GET /api/export-json/<filename>`

**Description:** Export an existing database profile to JSON format

**Example:** `GET /api/export-json/dwprofile_MyProfile.db`

**Response:** File download (application/json)

#### 12. Import JSON to Database
**Endpoint:** `POST /api/import-json`

**Description:** Import a profile from JSON file and create database

**Request:** Multipart form data with file upload

**Response:**
```json
{
  "success": true,
  "db_path": "data/generated_profiles/dwprofile_ImportedProfile.db",
  "summary": {
    "db_size": 98304,
    "tables_populated": {...}
  },
  "download_url": "/api/download/dwprofile_ImportedProfile.db"
}
```

---

## Database Schema

### Tables Overview

The system generates SQLite databases matching the **exact schema** used by Zebra DataWedge. This ensures 100% compatibility with actual Zebra devices.

```
┌─ Core Tables
│  android_metadata       → Android SQLite metadata (required)
│  profiles              → Profile definitions
│  applist               → App associations
│  pluginsconfiguration  → Plugin enable/disable state
│
├─ Input Plugin Tables
│  plugin_input_scanner  → Barcode scanner settings
│  barcodeparams         → Barcode-specific parameters
│  decoders              → Individual decoder configuration
│  udiparams             → UDI decoder parameters
│  plugin_input_msr      → Magnetic stripe reader
│  plugin_input_rfid     → RFID reader settings
│  plugin_input_serial   → Serial port input
│  plugin_input_voice    → Voice input
│
├─ Processing Plugin Tables
│  plugin_process_adf    → Advanced Data Formatting
│  plugin_process_bdf    → Basic Data Formatting
│  plugin_process_token  → Token replacement
│
└─ Output Plugin Tables
   plugin_output_intent    → Intent output settings
   intentparams           → Intent-specific parameters
   plugin_output_keystroke → Keystroke output
   keystrokeparams        → Keystroke-specific parameters
   plugin_output_ip       → IP/Network output
   ipparams               → IP-specific parameters
```

### Key Table Structures

#### 1. profiles
```sql
CREATE TABLE profiles (
    _id INTEGER PRIMARY KEY,
    profile_name TEXT NOT NULL,
    profile_enabled TEXT DEFAULT 'true',
    config_mode TEXT,
    profile_version INTEGER DEFAULT 0,
    autoimport_config TEXT,
    associated_app_list TEXT
);
```

#### 2. applist
```sql
CREATE TABLE applist (
    _id INTEGER PRIMARY KEY,
    profile_id INTEGER,
    package_name TEXT,
    activity_list TEXT,
    FOREIGN KEY (profile_id) REFERENCES profiles(_id)
);
```

#### 3. pluginsconfiguration
```sql
CREATE TABLE pluginsconfiguration (
    _id INTEGER PRIMARY KEY,
    profile_id INTEGER,
    plugin_id TEXT,
    enabled TEXT DEFAULT 'true',
    FOREIGN KEY (profile_id) REFERENCES profiles(_id)
);
```

#### 4. plugin_input_scanner (Barcode)
```sql
CREATE TABLE plugin_input_scanner (
    _id INTEGER PRIMARY KEY,
    profile_id INTEGER,
    scanner_selection TEXT,
    scanner_input_enabled TEXT,
    aim_type TEXT,
    trigger_type TEXT,
    decode_audio_feedback_mode TEXT,
    decode_haptic_feedback TEXT,
    illumination_mode TEXT,
    lcd_mode TEXT,
    low_power_timeout TEXT,
    FOREIGN KEY (profile_id) REFERENCES profiles(_id)
);
```

#### 5. plugin_output_intent
```sql
CREATE TABLE plugin_output_intent (
    _id INTEGER PRIMARY KEY,
    profile_id INTEGER,
    intent_output_enabled TEXT,
    intent_action TEXT,
    intent_category TEXT,
    intent_delivery TEXT,
    FOREIGN KEY (profile_id) REFERENCES profiles(_id)
);
```

#### 6. decoders
```sql
CREATE TABLE decoders (
    _id INTEGER PRIMARY KEY,
    profile_id INTEGER,
    decoder_name TEXT,
    enabled TEXT DEFAULT 'true',
    FOREIGN KEY (profile_id) REFERENCES profiles(_id)
);
```

### Example Data

**profiles:**
| _id | profile_name | profile_enabled | config_mode |
|-----|-------------|-----------------|-------------|
| 1 | WarehouseScanner | true | CREATE_IF_NOT_EXIST |

**applist:**
| _id | profile_id | package_name | activity_list |
|-----|-----------|--------------|---------------|
| 1 | 1 | com.warehouse.scanner | * |

**pluginsconfiguration:**
| _id | profile_id | plugin_id | enabled |
|-----|-----------|-----------|---------|
| 1 | 1 | BARCODE | true |
| 2 | 1 | INTENT | true |

**plugin_input_scanner:**
| _id | profile_id | scanner_selection | scanner_input_enabled | trigger_type |
|-----|-----------|------------------|---------------------|-------------|
| 1 | 1 | auto | true | HARD |

**plugin_output_intent:**
| _id | profile_id | intent_action | intent_delivery |
|-----|-----------|--------------|----------------|
| 1 | 1 | com.warehouse.scanner.SCAN | 2 |

**decoders:**
| _id | profile_id | decoder_name | enabled |
|-----|-----------|-------------|---------|
| 1 | 1 | decoder_code39 | true |
| 2 | 1 | decoder_code128 | true |
| 3 | 1 | decoder_qrcode | true |

---

## User Guide

### Getting Started

#### 1. Starting a Conversation

Open the application and type your request in natural language:

**Examples:**
- "I need a barcode scanning profile for my app"
- "Create a profile that scans QR codes and sends data via intent"
- "Set up keystroke output for code128 barcodes"

#### 2. Answering Questions

The chatbot will ask clarifying questions. You can answer them all at once:

**Chatbot asks:**
```
I have a few questions:
1. Which scanner do you want to use? (auto, internal, or external)
2. Do you want to enable all barcode types or only specific ones?
3. What intent delivery type? (0=Activity, 1=Service, 2=Broadcast, 3=Foreground Service)
4. Any additional output methods or settings?
```

**You can respond:**
```
1. auto scanner
2. only code39 and qr codes
3. broadcast (2)
4. no additional settings
```

#### 3. Review Configuration

Watch the configuration build in real-time on the right panel. The JSON preview shows exactly what will be generated.

#### 4. Generate Database

When the chatbot indicates the configuration is complete, click "Generate Database" button. The `.db` file will be created and downloaded automatically.

#### 5. Deploy to Device

Transfer the generated `.db` file to your Zebra device:
```
/enterprise/device/settings/datawedge/autoimport/
```

The profile will be imported automatically on next DataWedge start.

### Common Scenarios

#### Scenario 1: Simple Barcode Scanning

**Request:**
```
Create a profile for scanning barcodes in my warehouse app
```

**Chatbot Response:**
```
I need a few details:
1. What's your app package name?
2. Which scanner type?
3. Which barcode types?
4. Output method?
```

**Your Response:**
```
Package: com.warehouse.scanner
Scanner: internal imager
Barcodes: code128, code39, qrcode
Output: intent with broadcast delivery to com.warehouse.SCAN
```

**Result:** Complete configuration generated and validated

#### Scenario 2: Keystroke Output

**Request:**
```
I want barcode data to be typed automatically into text fields
```

**Configuration Generated:**
- BARCODE plugin enabled
- KEYSTROKE plugin enabled
- TAB key as action character
- 10ms delay between characters

#### Scenario 3: Network Output

**Request:**
```
Send scanned data to IP address 192.168.1.100 on port 5555
```

**Configuration Generated:**
- BARCODE plugin enabled
- IP plugin enabled
- TCP protocol
- Specified IP and port

### Tips & Best Practices

1. **Be Specific:** Provide as much detail as possible in your initial request

2. **Answer All Questions:** When the chatbot lists questions, answer them all at once for faster results

3. **Review Configuration:** Always check the JSON preview before generating

4. **Test on Device:** Validate the profile works on actual hardware

5. **Keep Profiles Simple:** Start with basic configurations and add complexity later

6. **Use Descriptive Names:** Give profiles clear, meaningful names

7. **Document Intent Actions:** Remember the intent action names for your apps

---

## Development Guide

### Project Setup for Development

#### 1. Clone/Download Project
```powershell
cd c:\Automation
```

#### 2. Create Virtual Environment (Optional)
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

#### 3. Install in Development Mode
```powershell
pip install -r backend\requirements.txt
pip install pytest  # For testing
```

### Development Workflow

#### 1. Backend Development

**Running in Debug Mode:**
```powershell
set FLASK_DEBUG=True
python backend\app.py
```

**Testing Individual Components:**
```python
# Test AI Processor
python backend\ai_processor_ollama.py

# Test Parser
from backend.datawedge_parser import DataWedgeParser
parser = DataWedgeParser()
config = {...}
profile = parser.parse_user_config(config)
is_valid, errors = profile.validate()
```

#### 2. Frontend Development

**Live Reload:**
Use a simple HTTP server for auto-refresh:
```powershell
cd frontend
python -m http.server 8080
```

Open: `http://localhost:8080`

**Browser DevTools:**
- F12 → Console: View JavaScript errors
- Network tab: Monitor API calls
- Elements tab: Inspect CSS

#### 3. Testing

**Run Tests:**
```powershell
python -m pytest tests/ -v
```

**Manual Testing:**
```python
python tests\test_datawedge.py
```

### Adding New Features

#### Adding a New Plugin

1. **Update Schema** (`data/datawedge_schema.json`):
```json
{
  "plugins": {
    "NEW_PLUGIN": {
      "param1": {
        "type": "boolean",
        "default": true
      }
    }
  }
}
```

2. **Update Parser** (`datawedge_parser.py`):
```python
# Add validation rules
if plugin.name == "NEW_PLUGIN":
    params = plugin.parameters
    if not params.get("required_param"):
        errors.append("NEW_PLUGIN requires required_param")
```

3. **Update AI Prompt** (`ai_processor_ollama.py`):
```python
# Add to system prompt
"""
NEW_PLUGIN: Description of plugin
- param1: Description
- param2: Description
"""
```

#### Adding API Endpoint

1. **Define Route** (`app.py`):
```python
@app.route('/api/new-endpoint', methods=['POST'])
def new_endpoint():
    data = request.json
    # Process request
    result = process_data(data)
    return jsonify(result)
```

2. **Add Frontend Function** (`chat.js`):
```javascript
async function callNewEndpoint(data) {
    const response = await fetch(`${API_BASE_URL}/new-endpoint`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(data)
    });
    return await response.json();
}
```

### Code Style Guidelines

**Python:**
- PEP 8 compliant
- Type hints where applicable
- Docstrings for all functions
- Maximum line length: 100 characters

**JavaScript:**
- ES6+ syntax
- Camel case for variables
- JSDoc comments for functions
- Use async/await over promises

**CSS:**
- BEM naming convention
- Mobile-first approach
- CSS variables for theming
- Comments for sections

---

## Troubleshooting

### Common Issues

#### 1. "Cannot connect to server"

**Symptoms:** Frontend shows connection error

**Solutions:**
```powershell
# Check if backend is running
curl http://localhost:5000/api/health

# Restart backend
python backend\app.py

# Check firewall settings
netstat -an | findstr 5000
```

#### 2. "Failed to connect to Ollama"

**Symptoms:** AI processing fails

**Solutions:**
```powershell
# Check if Ollama is running
curl http://localhost:11434

# Start Ollama
ollama serve

# Verify model is installed
ollama list

# Pull model if missing
ollama pull gpt-oss:20b
```

#### 3. "Model gpt-oss:20b not found"

**Symptoms:** AI initialization fails

**Solutions:**
```powershell
# Install the model
ollama pull gpt-oss:20b

# Alternative: Use smaller model
ollama pull gpt-oss:7b

# Update .env
OLLAMA_MODEL=gpt-oss:7b
```

#### 4. Slow AI Responses

**Causes:**
- First request loads model (10-30 seconds)
- Insufficient RAM
- Model too large

**Solutions:**
- Wait for model warmup on first request
- Use smaller model (gpt-oss:7b vs 20b)
- Increase system RAM
- Close other applications

#### 5. "Module not found" Errors

**Symptoms:** Import errors when starting backend

**Solutions:**
```powershell
# Reinstall dependencies
pip install --upgrade -r backend\requirements.txt

# Check Python version
python --version  # Should be 3.8+

# Use virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
```

#### 6. Configuration Not Building

**Symptoms:** Config stays empty after conversation

**Solutions:**
- Check browser console for errors (F12)
- Verify session ID is consistent
- Check backend logs for parsing errors
- Try resetting the conversation

#### 7. Database Generation Fails

**Symptoms:** Error when clicking "Generate Database"

**Solutions:**
- Validate configuration first
- Check required fields are present
- View validation errors in UI
- Check backend logs for details

### Error Messages Guide

| Error | Meaning | Solution |
|-------|---------|----------|
| `NameError: name 'ai_provider' is not defined` | Backend code issue | Restart backend server |
| `ConnectionRefusedError` | Ollama not running | Start Ollama: `ollama serve` |
| `JSONDecodeError` | AI response not valid JSON | Check AI model, may need retry |
| `ValidationError` | Config missing required fields | Review config, add missing data |
| `FileNotFoundError` | Database path issue | Check output directory exists |

### Debug Mode

Enable detailed logging:

**.env file:**
```env
FLASK_DEBUG=True
LOG_LEVEL=DEBUG
```

**View Logs:**
Backend logs appear in terminal where `app.py` is running

**Browser Console:**
F12 → Console tab shows frontend errors and API responses

---

## Future Enhancements

### Planned Features

#### Phase 1: Core Improvements
- [ ] Profile templates library
- [ ] Import existing profiles
- [ ] Profile comparison tool
- [ ] Export to JSON/XML formats
- [ ] Batch profile generation

#### Phase 2: Advanced Features
- [ ] Visual profile editor
- [ ] Profile testing simulator
- [ ] Device deployment integration
- [ ] Profile versioning and history
- [ ] Role-based access control

#### Phase 3: Integration
- [ ] Zebra device management integration
- [ ] SOTI MobiControl integration
- [ ] REST API for external systems
- [ ] Webhook notifications
- [ ] Audit logging

#### Phase 4: AI Enhancements
- [ ] Support for multiple AI models
- [ ] Cloud AI option (GPT-4, Claude)
- [ ] Learning from user corrections
- [ ] Context-aware suggestions
- [ ] Multi-language support

### Technical Improvements

#### Performance
- [ ] Redis for session storage
- [ ] Caching layer for AI responses
- [ ] Database connection pooling
- [ ] Async processing for long operations

#### Security
- [ ] User authentication
- [ ] API key management
- [ ] Rate limiting
- [ ] Input sanitization
- [ ] HTTPS support

#### Scalability
- [ ] Docker containerization
- [ ] Kubernetes deployment
- [ ] Load balancing
- [ ] Horizontal scaling
- [ ] Cloud deployment guides

### Contributing

If you'd like to contribute:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

**Code Standards:**
- Follow existing code style
- Add tests for new features
- Update documentation
- No breaking changes without discussion

---

## Appendix

### A. DataWedge Plugin Reference

#### BARCODE Plugin
**Purpose:** Configure barcode scanner

**Key Parameters:**
- `scanner_input_enabled` (boolean): Enable/disable scanner
- `scanner_selection` (string): Which scanner to use
- `decoder_code39` (boolean): Enable Code 39
- `decoder_code128` (boolean): Enable Code 128
- `decoder_qrcode` (boolean): Enable QR codes
- `decoder_ean13` (boolean): Enable EAN-13
- `decoder_upca` (boolean): Enable UPC-A

#### INTENT Plugin
**Purpose:** Send data via Android intents

**Key Parameters:**
- `intent_output_enabled` (boolean): Enable intent output
- `intent_action` (string): Intent action name
- `intent_category` (string): Intent category
- `intent_delivery` (integer): 0=Activity, 1=Service, 2=Broadcast, 3=Foreground Service

#### KEYSTROKE Plugin
**Purpose:** Simulate keyboard input

**Key Parameters:**
- `keystroke_output_enabled` (boolean): Enable keystroke
- `keystroke_action_char` (string): Action key (TAB, ENTER, NONE)
- `keystroke_character_delay` (integer): Delay between characters (ms)

#### IP Plugin
**Purpose:** Send data over network

**Key Parameters:**
- `ip_output_enabled` (boolean): Enable IP output
- `ip_output_protocol` (string): TCP or UDP
- `ip_output_address` (string): IP address
- `ip_output_port` (integer): Port number

### B. Configuration Examples

#### Example 1: Basic Barcode Intent
```json
{
  "profile_name": "BasicScan",
  "profile_enabled": true,
  "plugins": [
    {
      "name": "BARCODE",
      "parameters": {
        "scanner_input_enabled": true,
        "scanner_selection": "auto",
        "decoder_code128": true,
        "decoder_qrcode": true
      }
    },
    {
      "name": "INTENT",
      "parameters": {
        "intent_output_enabled": true,
        "intent_action": "com.example.SCAN",
        "intent_delivery": 2
      }
    }
  ],
  "apps": [
    {
      "package_name": "com.example.app",
      "activities": ["*"]
    }
  ]
}
```

#### Example 2: Keystroke Output
```json
{
  "profile_name": "KeystrokeProfile",
  "profile_enabled": true,
  "plugins": [
    {
      "name": "BARCODE",
      "parameters": {
        "scanner_input_enabled": true,
        "decoder_code39": true
      }
    },
    {
      "name": "KEYSTROKE",
      "parameters": {
        "keystroke_output_enabled": true,
        "keystroke_action_char": "TAB",
        "keystroke_character_delay": 10
      }
    }
  ],
  "apps": [
    {
      "package_name": "com.example.app",
      "activities": ["*"]
    }
  ]
}
```

### C. Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OLLAMA_BASE_URL` | http://localhost:11434 | Ollama server URL |
| `OLLAMA_MODEL` | gpt-oss:20b | AI model name |
| `AI_PROVIDER` | ollama | AI provider type |
| `FLASK_PORT` | 5000 | Backend server port |
| `FLASK_DEBUG` | True | Enable debug mode |
| `DB_OUTPUT_PATH` | ./data/generated_profiles/ | Output directory |

### D. System Requirements

**Minimum:**
- CPU: Intel i5 or equivalent
- RAM: 8GB
- Storage: 20GB free
- OS: Windows 10/11, Linux, macOS

**Recommended:**
- CPU: Intel i7 or equivalent
- RAM: 16GB or more
- Storage: 50GB SSD
- OS: Windows 11, Ubuntu 22.04+

**For AI Model:**
- gpt-oss:7b: 5GB RAM minimum
- gpt-oss:20b: 12GB RAM minimum

### E. License & Credits

**License:** MIT License (modify as needed)

**Technologies Used:**
- Flask - BSD License
- LangChain - MIT License
- Ollama - MIT License
- Python - PSF License

**Credits:**
- Zebra Technologies for DataWedge documentation
- Ollama team for local LLM infrastructure
- LangChain community for AI framework

---

## Document History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2025-12-09 | System | Initial documentation |

---

**End of Documentation**

For support or questions, please refer to:
- DataWedge API: https://techdocs.zebra.com/datawedge/
- Ollama Documentation: https://ollama.ai/docs
- LangChain Documentation: https://python.langchain.com/

---
