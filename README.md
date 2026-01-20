# DataWedge Profile Chatbot

An AI-powered chatbot that helps users create DataWedge configuration profiles through natural language conversation using local LLM inference.

## Overview

This project provides an intelligent chatbot interface that:
1. Accepts user input in natural language describing DataWedge configuration requirements
2. Uses local AI (Ollama) with intelligent inference to understand configuration needs
3. Automatically infers missing parameters with sensible defaults using domain knowledge
4. Generates a complete DataWedge profile database file (.db) ready for deployment

## Features

- **Natural Language Processing**: Understand user requirements in plain English
- **Intelligent Inference**: Automatically fills missing parameters with smart defaults
- **Local LLM Processing**: Uses Ollama with custom-trained model (no cloud API needed)
- **Parameter Validation**: Validate inputs against DataWedge API specifications
- **Database Generation**: Create .db files compatible with DataWedge
- **Session Management**: Maintains conversation context across interactions
- **Configuration Preview**: Real-time preview of generated configurations

## Project Structure

```
Automation/
├── backend/
│   ├── app.py                          # Flask API server with session management
│   ├── ai_processor_ollama.py          # AI/NLP processing with Ollama + LangChain
│   ├── ai_processor_optimized.py       # Optimized AI processor variant
│   ├── datawedge_parser.py             # DataWedge configuration parser & validator
│   ├── datawedge_json_formatter.py     # JSON formatter for DataWedge configs
│   ├── db_generator_new.py             # Enhanced database file generator
│   ├── train.py                        # Model training script
│   ├── training_data_correct.jsonl     # Training dataset
│   ├── Modelfile                       # Ollama model configuration
│   ├── requirements.txt                # Python dependencies
│   ├── test_complete_flow.py           # End-to-end system tests
│   ├── test_improved_ai.py             # AI processor tests
│   ├── test_live_system.py             # Live system integration tests
│   └── verify_generated_db.py          # Database verification tool
├── data/
│   ├── datawedge_schema.json           # DataWedge parameter definitions
│   ├── sample_profiles/                # Example profile databases
│   └── generated_profiles/             # Output directory for generated .db files
├── frontend/
│   ├── index.html                      # Web interface with chat UI
│   ├── chat.js                         # Chat logic & API integration
│   └── styles.css                      # Modern UI styling
├── tests/
│   └── test_datawedge.py               # Unit tests
└── Documentation/
    ├── README.md                        # This file
    ├── SETUP_GUIDE_OLLAMA.md           # Ollama setup instructions
    ├── FLOW_DIAGRAM.md                 # System architecture & flow
    ├── STEP_BY_STEP_CODE_FLOW.md       # Detailed code walkthrough
    ├── PROJECT_DOCUMENTATION.md         # Complete project documentation
    └── WORKFLOW_INPUT_GUIDE.md         # Input format guide
```

## Technology Stack

- **Backend**: Python (Flask) with session management
- **AI/NLP**: Ollama (local LLM) with LangChain integration
- **Model**: Custom-trained gpt-oss:20b model for DataWedge domain
- **Database**: SQLite with comprehensive DataWedge schema
- **Frontend**: HTML/CSS/JavaScript with real-time updates
- **API Integration**: DataWedge SET_CONFIG API compliant

## Getting Started

### Prerequisites

- Python 3.8 or higher
- Ollama installed and running locally
- Custom DataWedge model trained (gpt-oss:20b)

### Installation

1. **Install Ollama** (if not already installed)
   - Download from: https://ollama.ai
   - Follow installation instructions for your OS

2. **Set up the DataWedge model**
   ```powershell
   cd c:\Automation\backend
   ollama create datawedge-assistant -f Modelfile
   ```

3. **Install Python dependencies**
   ```powershell
   cd c:\Automation\backend
   pip install -r requirements.txt
   ```

4. **Verify Ollama is running**
   ```powershell
   # Ollama should be running on localhost:11434
   curl http://localhost:11434/api/tags
   ```

### Running the Application

1. **Start Ollama service** (if not running)
   ```powershell
   ollama serve
   ```

2. **Start the backend server**
   ```powershell
   python backend/app.py
   ```
   The server will start on http://localhost:5000

3. **Open the web interface**
   ```powershell
   python frontend/start index.html
   ```
   The frontend will start running on your default web browser.
   Or
   - Or Open `frontend/index.html` in a web browser
   - Or access http://localhost:5000 directly

## Usage Example

**User**: "I need a profile for scanning barcodes with intent output to my app com.mycompany.scanner"

**Bot**: "I'll create a complete DataWedge profile for you with the following configuration:
- Profile Name: MyCompanyScanner_Profile
- Scanner: Internal imager (auto-enabled)
- Barcode Types: Common types enabled (EAN13, UPC-A, Code128, QR Code)
- Output: Intent to com.mycompany.scanner
- Intent Action: com.mycompany.scanner.SCAN

Your profile is ready! Click 'Generate Database' to create the .db file."

**Note**: The system uses intelligent inference to automatically configure sensible defaults for parameters not explicitly mentioned.

## DataWedge Parameters Supported

The chatbot understands and can configure:
- Profile settings (name, enabled state, config mode)
- Scanner input plugins:
  - Barcode (imager, camera, bluetooth scanner)
  - RFID (Zebra RFID readers)
  - MSR (Magnetic Stripe Reader)
  - Serial input
  - Voice input
  - Workflow input
- Processing plugins:
  - BDF (Basic Data Formatting)
  - ADF (Advanced Data Formatting)
  - TOKEN (Data token processing)
- Output plugins:
  - Intent (broadcast to apps)
  - Keystroke (keyboard emulation)
  - IP Output (network transmission)
- Associated applications (package/activity mapping)
- Decoder parameters (specific barcode symbologies)
- UDI (Unique Device Identification) parameters
- DCP (Device Central Processing) configurations
- EKB (Enterprise Keyboard) settings

## How It Works

1. **User Input**: User describes requirements in natural language
2. **AI Processing**: Local Ollama LLM analyzes input using domain knowledge
3. **Intelligent Inference**: System fills missing parameters with sensible defaults
4. **Validation**: Configuration validated against DataWedge API specifications
5. **Database Generation**: SQLite .db file created with proper schema
6. **Deployment**: User downloads .db file and deploys to Zebra device

## Key Features

### Intelligent Inference
The system automatically infers:
- Scanner type based on use case (warehouse → imager, retail → camera)
- Common barcode types for industry (logistics → Code128, retail → UPC/EAN)
- Output methods based on app requirements
- Intent actions and categories from package names

### Session Management
- Maintains conversation context across multiple interactions
- Preserves configuration state throughout the session
- Allows iterative refinement of configurations

### Validation & Error Handling
- Real-time validation against DataWedge schema
- Helpful error messages with correction suggestions
- Verification tools to inspect generated databases

## Deployment

1. **Generate the profile**: Use the web interface to create your configuration
2. **Download the .db file**: Click the download button after generation
3. **Transfer to device**: 
   ```
   adb push dwprofile_YourProfile.db /enterprise/device/settings/datawedge/autoimport/
   ```
4. **Activate**: Reboot device or restart DataWedge service
5. **Verify**: Profile appears in DataWedge settings

## Testing

Run the comprehensive test suite:
```powershell
# Test complete flow
python backend/test_complete_flow.py

# Test AI processor
python backend/test_improved_ai.py

# Test live system
python backend/test_live_system.py

# Verify generated database
python backend/verify_generated_db.py data/generated_profiles/dwprofile_Test.db
```

## Documentation

For detailed information, see:
- [SETUP_GUIDE_OLLAMA.md](SETUP_GUIDE_OLLAMA.md) - Complete Ollama setup
- [FLOW_DIAGRAM.md](FLOW_DIAGRAM.md) - System architecture and data flow
- [STEP_BY_STEP_CODE_FLOW.md](STEP_BY_STEP_CODE_FLOW.md) - Code execution walkthrough
- [PROJECT_DOCUMENTATION.md](PROJECT_DOCUMENTATION.md) - Complete technical documentation
- [WORKFLOW_INPUT_GUIDE.md](WORKFLOW_INPUT_GUIDE.md) - Input format examples

## License

This project is for demonstration purposes.

## References

- [DataWedge API Documentation](https://techdocs.zebra.com/datawedge/latest/guide/api/)
- [SET_CONFIG API](https://techdocs.zebra.com/datawedge/latest/guide/api/setconfig/)
- [Ollama Documentation](https://ollama.ai)
- [LangChain Documentation](https://python.langchain.com/)

## Troubleshooting

**Ollama Connection Issues**
- Ensure Ollama is running: `ollama serve`
- Check if model exists: `ollama list`
- Verify endpoint: http://localhost:11434

**Database Generation Errors**
- Verify generated .db file with: `python backend/verify_generated_db.py <db_file>`
- Check logs in backend console for detailed error messages

**Profile Not Loading on Device**
- Ensure .db file is placed in: `/enterprise/device/settings/datawedge/autoimport/`
- Verify file permissions (should be readable)
- Restart DataWedge service or reboot device
