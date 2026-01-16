# DataWedge Profile Chatbot - Setup Guide

## Quick Start Guide

### Prerequisites

1. **Python 3.8 or higher**
   - Check version: `python --version`
   - Download from: https://www.python.org/downloads/

2. **AI Service API Key**
   Choose one of the following:
   - OpenAI (GPT-4): https://platform.openai.com/api-keys
   - Anthropic (Claude): https://console.anthropic.com/
   - Google (Gemini): https://makersuite.google.com/app/apikey

### Installation Steps

#### Step 1: Set Up Python Environment

```powershell
# Navigate to the project directory
cd c:\Automation

# Create a virtual environment (recommended)
python -m venv venv

# Activate the virtual environment
.\venv\Scripts\Activate.ps1

# If you get execution policy error, run:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

#### Step 2: Install Dependencies

```powershell
# Install required packages
pip install -r backend\requirements.txt

# Verify installation
pip list
```

#### Step 3: Configure API Keys

1. Copy the example environment file:
```powershell
Copy-Item .env.example .env
```

2. Edit the `.env` file:
```powershell
notepad .env
```

3. Add your API key (example for OpenAI):
```
OPENAI_API_KEY=sk-your-actual-api-key-here
AI_PROVIDER=openai
AI_MODEL=gpt-4-turbo-preview
```

For Anthropic Claude:
```
ANTHROPIC_API_KEY=your-claude-api-key
AI_PROVIDER=anthropic
AI_MODEL=claude-3-sonnet-20240229
```

For Google Gemini:
```
GOOGLE_API_KEY=your-gemini-api-key
AI_PROVIDER=google
AI_MODEL=gemini-pro
```

#### Step 4: Start the Backend Server

```powershell
# Start the Flask server
python backend\app.py
```

You should see:
```
============================================================
DataWedge Profile Chatbot Server
============================================================
AI Provider: openai
AI Model: gpt-4-turbo-preview
Server running on: http://localhost:5000
Health check: http://localhost:5000/api/health
============================================================
```

#### Step 5: Open the Frontend

1. Open a web browser
2. Navigate to: `file:///c:/Automation/frontend/index.html`
3. Or use a local web server (recommended):

```powershell
# Using Python's built-in server
cd frontend
python -m http.server 8080
```

Then open: http://localhost:8080

### Testing the Installation

1. **Health Check**
   - Open browser console (F12)
   - Look for "Server health:" message
   - Or visit: http://localhost:5000/api/health

2. **First Message**
   - Type: "I need a profile for barcode scanning"
   - Press Send
   - You should get a response from the AI

### Common Issues and Solutions

#### Issue: "Cannot connect to server"
**Solution:**
- Ensure backend is running: `python backend\app.py`
- Check if port 5000 is available
- Check firewall settings

#### Issue: "API key error"
**Solution:**
- Verify API key is correct in `.env` file
- Ensure no extra spaces in the key
- Check API provider account has credits

#### Issue: "Module not found"
**Solution:**
```powershell
# Reinstall dependencies
pip install --upgrade -r backend\requirements.txt
```

#### Issue: "CORS error in browser"
**Solution:**
- Use the same domain for frontend and backend
- Or use a proper web server for frontend
- Backend already has CORS enabled

### Usage Examples

#### Example 1: Basic Barcode Profile

**User:** "Create a barcode scanning profile named 'WarehouseScan' that sends data to my app com.warehouse.scanner"

**Bot Response:** Will ask follow-up questions about:
- Intent action name
- Which scanner to use
- Any specific barcode types needed

#### Example 2: Keystroke Output

**User:** "I need a profile that scans barcodes and types them like keyboard input with a TAB at the end"

**Bot Response:** Will configure BARCODE input and KEYSTROKE output with TAB action character

#### Example 3: Multiple Plugins

**User:** "Configure profile 'ComplexScan' with barcode input, basic data formatting to add 'SCAN-' prefix, and intent output"

**Bot Response:** Will configure all three plugins and ask for missing details

### Advanced Configuration

#### Custom AI Model

Edit `.env`:
```
AI_PROVIDER=openai
AI_MODEL=gpt-4  # or gpt-3.5-turbo for faster/cheaper
```

#### Custom Output Directory

Edit `.env`:
```
DB_OUTPUT_PATH=C:\DataWedge\Profiles
```

#### Multiple Sessions

The chatbot supports multiple concurrent users. Each browser session gets a unique session ID automatically.

### API Endpoints Reference

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | Health check |
| `/api/chat` | POST | Send chat message |
| `/api/validate` | POST | Validate configuration |
| `/api/generate` | POST | Generate database file |
| `/api/download/<filename>` | GET | Download generated file |
| `/api/export-json/<filename>` | GET | Export as JSON |
| `/api/reset-session/<id>` | POST | Reset chat session |
| `/api/parameters/<plugin>` | GET | Get plugin parameters |
| `/api/examples` | GET | Get example configs |

### Project Structure

```
c:\Automation\
├── backend\
│   ├── app.py                 # Flask server
│   ├── ai_processor.py        # AI integration
│   ├── datawedge_parser.py    # Configuration parser
│   ├── db_generator.py        # Database generator
│   └── requirements.txt       # Python dependencies
├── frontend\
│   ├── index.html             # Web interface
│   ├── chat.js                # JavaScript logic
│   └── styles.css             # Styling
├── data\
│   ├── datawedge_schema.json  # Parameter definitions
│   └── generated_profiles\    # Output directory
├── .env                       # Configuration (you create this)
├── .env.example               # Example configuration
└── README.md                  # Documentation
```

### Next Steps

1. **Explore Examples**
   - Click "Examples" button in the interface
   - Load and modify example configurations

2. **Generate Your First Profile**
   - Complete a configuration through chat
   - Click "Generate DB" button
   - Download the .db file

3. **Use the Database**
   - Copy the .db file to your Android device
   - Import it into DataWedge
   - Or use DataWedge APIs to load it

4. **Export/Import**
   - Export configurations as JSON for backup
   - Import JSON files to recreate databases
   - Share configurations with team members

### Getting Help

- Review the [DataWedge API Documentation](https://techdocs.zebra.com/datawedge/latest/guide/api/setconfig/)
- Check the `README.md` for project overview
- Review example configurations in the web interface

### Development Mode

To run in development mode with auto-reload:

```powershell
# Set environment variable
$env:FLASK_DEBUG="True"

# Run server
python backend\app.py
```

### Production Deployment

For production deployment:

1. Use a production WSGI server (gunicorn, waitress)
2. Set up HTTPS
3. Use a reverse proxy (nginx, Apache)
4. Store sessions in Redis or database
5. Add authentication/authorization
6. Set rate limiting on API endpoints

### Troubleshooting Tips

1. **Check Logs**
   - Backend logs appear in the terminal
   - Frontend logs in browser console (F12)

2. **Validate Configuration**
   - Use the "Validate" button before generating
   - Check validation errors/warnings

3. **Test with Examples**
   - Load example configurations
   - Verify they generate successfully

4. **Database Inspection**
   - Use SQLite browser to inspect .db files
   - Check data\generated_profiles\ directory

### Support and Contribution

This is a demonstration project. Feel free to:
- Modify the code for your needs
- Add new features
- Improve the AI prompts
- Extend the schema

Enjoy building DataWedge profiles! 🚀
