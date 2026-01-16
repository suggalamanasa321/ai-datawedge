# DataWedge Profile Chatbot - System Flow Diagram

## 📊 Complete System Architecture & Data Flow

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                                   USER                                       │
│                         (Web Browser Interface)                              │
└────────────────────────────────┬────────────────────────────────────────────┘
                                 │
                                 │ 1. Natural Language Input
                                 │    "I need a profile for warehouse scanning"
                                 ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                            FRONTEND LAYER                                    │
│                         (HTML + CSS + JavaScript)                            │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  Components:                                                          │   │
│  │  • Chat Interface (index.html)                                        │   │
│  │  • Message Display                                                    │   │
│  │  • Configuration Preview Panel                                        │   │
│  │  • Action Buttons (Validate, Generate DB, Download JSON)             │   │
│  │  • Session ID Management                                              │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└────────────────────────────────┬────────────────────────────────────────────┘
                                 │
                                 │ 2. HTTP POST Request
                                 │    POST /api/chat
                                 │    {
                                 │      "session_id": "abc123",
                                 │      "message": "warehouse scanning",
                                 │      "current_config": {...}
                                 │    }
                                 ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                          BACKEND API LAYER                                   │
│                            (Flask - app.py)                                  │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  Endpoints:                                                           │   │
│  │  • POST /api/chat          → Process user message                    │   │
│  │  • POST /api/generate      → Generate .db file                       │   │
│  │  • POST /api/validate      → Validate configuration                  │   │
│  │  • GET  /api/download/:id  → Download generated file                 │   │
│  │  • GET  /api/health        → Health check                            │   │
│  │                                                                       │   │
│  │  Session Management:                                                  │   │
│  │  • Maintains conversation context per session                        │   │
│  │  • Stores configuration state                                        │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└────────────────────────────────┬────────────────────────────────────────────┘
                                 │
                                 │ 3. Route to AI Processor
                                 ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                        AI PROCESSING LAYER                                   │
│                   (ai_processor_ollama.py + LangChain)                       │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                                                                       │   │
│  │  ┌─────────────────┐         ┌──────────────────┐                   │   │
│  │  │  Load Schema    │         │  Build System    │                   │   │
│  │  │  datawedge_     │────────→│  Prompt with     │                   │   │
│  │  │  schema.json    │         │  DataWedge Rules │                   │   │
│  │  └─────────────────┘         └──────────────────┘                   │   │
│  │                                       │                              │   │
│  │                                       ↓                              │   │
│  │                          ┌────────────────────────┐                 │   │
│  │                          │  Conversation Context  │                 │   │
│  │                          │  + Current Config      │                 │   │
│  │                          │  + User Input          │                 │   │
│  │                          └────────────────────────┘                 │   │
│  │                                       │                              │   │
│  │                                       ↓                              │   │
│  │                          ┌────────────────────────┐                 │   │
│  │                          │   OLLAMA LLM Engine    │                 │   │
│  │                          │   (gpt-oss:20b)        │                 │   │
│  │                          │   localhost:11434      │                 │   │
│  │                          └────────────────────────┘                 │   │
│  │                                       │                              │   │
│  │  ┌───────────────────────────────────┘                              │   │
│  │  │                                                                   │   │
│  │  ↓                                                                   │   │
│  │  AI Analysis & Intelligent Inference:                               │   │
│  │  • Extract explicit parameters from user input                      │   │
│  │  • Infer missing parameters using domain knowledge                  │   │
│  │  • Generate complete configuration                                  │   │
│  │  • Identify critical missing information                            │   │
│  │  • Formulate clarifying questions (if needed)                       │   │
│  │                                                                       │   │
│  │  Output:                                                              │   │
│  │  {                                                                    │   │
│  │    "response": "Got it! Creating profile...",                        │   │
│  │    "config": { /* Complete DataWedge config */ },                    │   │
│  │    "questions": [],                                                  │   │
│  │    "status": "complete"                                              │   │
│  │  }                                                                    │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└────────────────────────────────┬────────────────────────────────────────────┘
                                 │
                                 │ 4. Configuration Object
                                 ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                       VALIDATION & PARSING LAYER                             │
│                        (datawedge_parser.py)                                 │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  DataWedgeProfile Class:                                             │   │
│  │  • Validate profile structure                                        │   │
│  │  • Check plugin configurations                                       │   │
│  │  • Verify parameter values against API specs                         │   │
│  │  • Ensure app associations are correct                               │   │
│  │  • Format data for database generation                               │   │
│  │                                                                       │   │
│  │  Validation Rules:                                                    │   │
│  │  ✓ Profile name is valid                                             │   │
│  │  ✓ Plugin types are supported                                        │   │
│  │  ✓ Parameters match DataWedge API                                    │   │
│  │  ✓ App package names are valid                                       │   │
│  │  ✓ Intent actions/categories are proper                              │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└────────────────────────────────┬────────────────────────────────────────────┘
                                 │
                                 │ 5. Validated Configuration
                                 ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                      DATABASE GENERATION LAYER                               │
│                        (db_generator_new.py)                                 │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  DataWedgeDBGenerator:                                               │   │
│  │                                                                       │   │
│  │  Step 1: Create SQLite Database Schema                               │   │
│  │  ┌──────────────────────────────────────────────┐                   │   │
│  │  │ Tables Created:                               │                   │   │
│  │  │ • android_metadata                            │                   │   │
│  │  │ • profiles                                    │                   │   │
│  │  │ • app_list                                    │                   │   │
│  │  │ • pluginsconfiguration                       │                   │   │
│  │  │ • barcodeparams                              │                   │   │
│  │  │ • decoders                                   │                   │   │
│  │  │ • udiparams                                  │                   │   │
│  │  │ • intentparams                               │                   │   │
│  │  │ • keystrokeparams                            │                   │   │
│  │  │ • ipparams                                   │                   │   │
│  │  │ • (and more...)                              │                   │   │
│  │  └──────────────────────────────────────────────┘                   │   │
│  │                                                                       │   │
│  │  Step 2: Insert Profile Data                                         │   │
│  │  • Profile metadata (name, enabled status)                           │   │
│  │  • App associations                                                  │   │
│  │  • Plugin configurations                                             │   │
│  │                                                                       │   │
│  │  Step 3: Insert Plugin-Specific Data                                 │   │
│  │  • Barcode scanner settings                                          │   │
│  │  • Decoder parameters                                                │   │
│  │  • Output method settings (Intent/Keystroke/IP)                      │   │
│  │                                                                       │   │
│  │  Output: dwprofile_ProfileName.db                                    │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└────────────────────────────────┬────────────────────────────────────────────┘
                                 │
                                 │ 6. Database File (.db)
                                 ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                            FILE STORAGE                                      │
│                      (data/generated_profiles/)                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  Generated Files:                                                     │   │
│  │  • dwprofile_WarehouseScanner.db                                     │   │
│  │  • dwprofile_InventoryApp.db                                         │   │
│  │  • dwprofile_[ProfileName].db                                        │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└────────────────────────────────┬────────────────────────────────────────────┘
                                 │
                                 │ 7. Download Link
                                 ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                              USER                                            │
│                   Downloads .db file for deployment                          │
│                                                                              │
│  Deployment:                                                                 │
│  1. Copy .db file to Zebra device: /enterprise/device/settings/datawedge/   │
│  2. Reboot device or restart DataWedge                                       │
│  3. Profile is automatically loaded and ready to use!                        │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Detailed Request-Response Flow

### **User Interaction Flow:**

```
┌────────────┐
│   START    │
└─────┬──────┘
      │
      ↓
┌──────────────────────────────────────┐
│ User Types Message in Chat           │
│ "I need a profile for warehouse app" │
└─────┬────────────────────────────────┘
      │
      ↓
┌──────────────────────────────────────┐
│ Frontend Sends POST to /api/chat     │
│ • session_id: unique ID              │
│ • message: user text                 │
│ • current_config: existing config    │
└─────┬────────────────────────────────┘
      │
      ↓
┌──────────────────────────────────────┐
│ Backend Routes to AI Processor       │
│ • Retrieves/creates session          │
│ • Loads conversation history         │
└─────┬────────────────────────────────┘
      │
      ↓
┌──────────────────────────────────────┐
│ AI Processor Analyzes Input          │
│ • Loads DataWedge schema             │
│ • Builds context with conversation   │
│ • Queries Ollama LLM                 │
└─────┬────────────────────────────────┘
      │
      ↓
┌──────────────────────────────────────┐
│ LLM Performs Intelligent Inference   │
│ • Extracts: profile name, app info   │
│ • Infers/Decides: scanner type, decoders│
│ • Generates: complete config         │
└─────┬────────────────────────────────┘
      │
      ↓
┌──────────────────────────────────────┐
│ Response Sent Back to Frontend       │
│ {                                    │
│   "response": "Profile ready!",      │
│   "config": {...},                   │
│   "status": "complete"               │
│ }                                    │
└─────┬────────────────────────────────┘
      │
      ↓
┌──────────────────────────────────────┐
│ Frontend Updates UI                  │
│ • Displays bot message               │
│ • Shows config preview               │
│ • Enables "Generate DB" button       │
└─────┬────────────────────────────────┘
      │
      ↓
┌──────────────────────────────────────┐
│ User Clicks "Generate DB"            │
└─────┬────────────────────────────────┘
      │
      ↓
┌──────────────────────────────────────┐
│ POST to /api/generate                │
│ • Sends complete config              │
└─────┬────────────────────────────────┘
      │
      ↓
┌──────────────────────────────────────┐
│ Parser Validates Configuration       │
│ • Checks all fields                  │
│ • Validates against API specs        │
└─────┬────────────────────────────────┘
      │
      ↓
┌──────────────────────────────────────┐
│ DB Generator Creates .db File        │
│ • Creates SQLite database            │
│ • Populates all tables               │
│ • Saves to disk                      │
└─────┬────────────────────────────────┘
      │
      ↓
┌──────────────────────────────────────┐
│ File ID Returned to Frontend         │
└─────┬────────────────────────────────┘
      │
      ↓
┌──────────────────────────────────────┐
│ Browser Downloads File                │
│ dwprofile_ProfileName.db             │
└─────┬────────────────────────────────┘
      │
      ↓
┌────────────┐
│    END     │
└────────────┘
```

---

## 📦 Configuration Object Structure

Example of what gets passed through the system:

```json
{
  "profile_name": "WarehouseScanner",
  "package_name": "com.warehouse.scanner",
  "profile_enabled": true,
  "config_mode": "CREATE_IF_NOT_EXIST",
  
  "plugins": [
    {
      "plugin_name": "BARCODE",
      "enabled": true,
      "params": {
        "scanner_selection": "auto",
        "scanner_input_enabled": true,
        "trigger_type": "HARD",
        "aim_type": "PRESS_AND_RELEASE"
      }
    },
    {
      "plugin_name": "INTENT",
      "enabled": true,
      "params": {
        "intent_delivery": 2,
        "intent_action": "com.warehouse.scanner.SCAN",
        "intent_category": "android.intent.category.DEFAULT"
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
```

---

## 🎯 Key Technologies Used

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Frontend | HTML5, CSS3, JavaScript | User interface |
| Backend | Python Flask | REST API server |
| AI Engine | Ollama (gpt-oss:20b) | Local LLM inference |
| AI Framework | LangChain | LLM orchestration |
| Database | SQLite | Profile storage format |
| Schema | DataWedge API | Zebra's official specs |

---

## 📂 Data Flow Summary

```
User Input (Text)
    ↓
Natural Language Processing (AI)
    ↓
Structured Configuration (JSON)
    ↓
Validation (DataWedge Rules)
    ↓
Database Generation (SQLite)
    ↓
Downloadable .db File
    ↓
Zebra Device Deployment
```

