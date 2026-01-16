# DataWedge Profile Chatbot - Setup Guide (Ollama Version)

## 🚀 Quick Start with Ollama

This version uses **LangChain + Ollama** with the local **gpt-oss:20b** model. No API keys needed!

---

## Prerequisites

1. **Python 3.8+**
   ```powershell
   python --version
   ```

2. **Ollama Installed**
   - Download from: https://ollama.ai/download
   - Or install via PowerShell:
   ```powershell
   winget install Ollama.Ollama
   ```

3. **gpt-oss:20b Model**
   ```powershell
   ollama pull gpt-oss:20b
   ```

---

## Installation Steps

### 1. Create Directory Structure
```powershell
cd c:\Automation
.\create_dirs.ps1
```

### 2. Install Python Dependencies
```powershell
pip install -r backend\requirements.txt
```

Dependencies installed:
- `flask` - Web framework
- `flask-cors` - CORS support
- `langchain` - LLM framework
- `langchain-community` - Community integrations
- `ollama` - Ollama Python client
- `pandas`, `numpy` - Data processing
- `pydantic` - Data validation

### 3. Configure Environment
```powershell
copy .env.example .env
```

Edit `.env`:
```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=gpt-oss:20b
AI_PROVIDER=ollama
FLASK_PORT=5000
FLASK_DEBUG=True
DB_OUTPUT_PATH=./data/generated_profiles/
```

### 4. Start Ollama Server
```powershell
ollama serve
```
Keep this terminal open. Ollama runs on port 11434 by default.

### 5. Verify Ollama is Working
```powershell
ollama list
```
Should show `gpt-oss:20b` in the list.

Test the model:
```powershell
ollama run gpt-oss:20b "Hello"
```

---

## Running the Application

### Start Backend Server
Open a new terminal:
```powershell
cd c:\Automation
python backend\app.py
```

You should see:
```
✅ AI Processor initialized successfully
   Model: gpt-oss:20b
   Base URL: http://localhost:11434

* Running on http://127.0.0.1:5000
```

### Open Frontend
1. **Option A**: Double-click `frontend\index.html`
2. **Option B**: Navigate to `http://localhost:5000` in browser

---

## Testing the Chatbot

### Test 1: Simple Barcode Profile
```
I need a barcode scanning profile for my app com.example.scanner
```

### Test 2: Custom Configuration
```
Create a profile named MyWarehouse that:
- Scans barcodes using Code39 and QR codes
- Sends data to com.warehouse.app via intent
- Uses broadcast delivery
```

### Test 3: Keystroke Output
```
I want barcode data to be typed into a text field like keyboard input
```

### Test 4: IP Network Output
```
Send scanned barcodes to IP address 192.168.1.100 on port 5555 using TCP
```

---

## Verify Generated Files

After chatting, check:
```powershell
ls data\generated_profiles\
```

You should see `.db` files like:
- `profile_20250209_143022.db`
- `MyScanProfile.db`

---

## Running Tests

### Test AI Processor
```powershell
python backend\ai_processor_ollama.py
```

### Run Full Test Suite
```powershell
python -m pytest tests\ -v
```

### Manual Integration Test
```powershell
python tests\test_datawedge.py
```

---

## Troubleshooting

### Error: "Failed to connect to Ollama"
**Solution:**
1. Make sure Ollama is running:
   ```powershell
   ollama serve
   ```
2. Check if port 11434 is accessible:
   ```powershell
   curl http://localhost:11434
   ```
3. Verify model is installed:
   ```powershell
   ollama list
   ```

### Error: "Model gpt-oss:20b not found"
**Solution:**
```powershell
ollama pull gpt-oss:20b
```

### Slow Response Times
**Causes:**
- First request loads model into memory (takes 10-30 seconds)
- Subsequent requests are faster
- Model requires ~12GB RAM

**Solutions:**
- Use smaller model: `ollama pull gpt-oss:7b`
- Update `.env`: `OLLAMA_MODEL=gpt-oss:7b`

### Import Error: "No module named langchain"
**Solution:**
```powershell
pip install --upgrade -r backend\requirements.txt
```

### CORS Errors in Browser
**Solution:**
- Use `http://localhost:5000` instead of opening file directly
- Or start simple HTTP server:
```powershell
cd frontend
python -m http.server 8080
```
Then open: `http://localhost:8080`

---

## Architecture

```
User Input (Browser)
    ↓
Flask API (app.py)
    ↓
AI Processor (ai_processor_ollama.py)
    ↓
LangChain + Ollama (gpt-oss:20b)
    ↓
DataWedge Parser (datawedge_parser.py)
    ↓
Database Generator (db_generator.py)
    ↓
SQLite .db File
```

---

## Configuration Options

### Switch to Different Ollama Model

Edit `.env`:
```env
OLLAMA_MODEL=llama2
# Or
OLLAMA_MODEL=mistral
# Or
OLLAMA_MODEL=codellama
```

Then pull the model:
```powershell
ollama pull llama2
```

### Adjust Temperature (Creativity)

In `ai_processor_ollama.py`, line 30:
```python
self.llm = Ollama(
    model=self.model,
    base_url=self.base_url,
    temperature=0.7,  # Lower = more focused, Higher = more creative
    top_p=0.9,
    num_ctx=4096  # Context window size
)
```

---

## API Endpoints

### POST /api/chat
Send user message, get AI response
```json
{
  "message": "I need a barcode profile",
  "session_id": "user123"
}
```

### POST /api/validate
Validate configuration
```json
{
  "config": { "profile_name": "Test", ... }
}
```

### POST /api/generate
Generate database file
```json
{
  "config": { ... }
}
```

### GET /api/download/{filename}
Download generated .db file

### GET /api/parameters/{plugin}
Get available parameters for plugin (BARCODE, INTENT, etc.)

---

## Performance Notes

### First Request
- Model loads into memory: **10-30 seconds**
- Generates response: **5-15 seconds**
- Total: **15-45 seconds**

### Subsequent Requests
- Model already loaded
- Generates response: **5-15 seconds**

### Model Memory Usage
- **gpt-oss:20b**: ~12GB RAM
- **gpt-oss:7b**: ~5GB RAM
- **llama2**: ~4GB RAM

---

## Advanced Usage

### Programmatic API Usage

```python
from backend.ai_processor_ollama import AIProcessor
from backend.db_generator import DataWedgeDBGenerator

# Initialize
processor = AIProcessor()

# Process input
result = processor.process_user_input(
    "Create a barcode profile for com.myapp"
)

# Generate database
if result['status'] == 'complete':
    config = result['config']
    generator = DataWedgeDBGenerator()
    db_path = generator.create_profile_db(config)
    print(f"Database created: {db_path}")
```

### Run Examples
```powershell
python examples.py
```

---

## Benefits of Ollama vs Cloud APIs

✅ **No API Keys Required** - Runs completely locally
✅ **No Usage Costs** - Free to use unlimited
✅ **Privacy** - Data never leaves your machine
✅ **Offline Capable** - Works without internet
✅ **Fast After Warmup** - Model stays loaded in memory

⚠️ **Considerations:**
- Requires more RAM (4-12GB depending on model)
- First request slower (model loading)
- Quality depends on model size

---

## Additional Resources

- **Ollama**: https://ollama.ai
- **LangChain**: https://python.langchain.com
- **DataWedge API**: https://techdocs.zebra.com/datawedge/
- **Project GitHub**: (your repo link)

---

## Support

For issues:
1. Check Ollama logs: `ollama serve`
2. Check Flask logs in terminal
3. Check browser console (F12)
4. Run tests: `python -m pytest tests/ -v`

Happy scanning! 📱📊
