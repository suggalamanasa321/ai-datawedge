# DataWedge Profile Chatbot - Quick Start Script

Write-Host @"
╔════════════════════════════════════════════════════════════════╗
║        DataWedge Profile Chatbot - Quick Start                 ║
╚════════════════════════════════════════════════════════════════╝
"@ -ForegroundColor Cyan

# Step 1: Check Python
Write-Host "`n[1/6] Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "   ✅ $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "   ❌ Python not found. Please install Python 3.8+" -ForegroundColor Red
    exit 1
}

# Step 2: Create directories
Write-Host "`n[2/6] Creating directory structure..." -ForegroundColor Yellow
New-Item -ItemType Directory -Force -Path "data\generated_profiles" | Out-Null
New-Item -ItemType Directory -Force -Path "data\sample_profiles" | Out-Null
Write-Host "   ✅ Directories created" -ForegroundColor Green

# Step 3: Create virtual environment (optional but recommended)
Write-Host "`n[3/6] Setting up virtual environment..." -ForegroundColor Yellow
$createVenv = Read-Host "Create virtual environment? (recommended) [Y/n]"
if ($createVenv -ne 'n' -and $createVenv -ne 'N') {
    if (Test-Path "venv") {
        Write-Host "   ℹ Virtual environment already exists" -ForegroundColor Cyan
    } else {
        python -m venv venv
        Write-Host "   ✅ Virtual environment created" -ForegroundColor Green
    }
    
    Write-Host "   Activating virtual environment..." -ForegroundColor Yellow
    & ".\venv\Scripts\Activate.ps1"
    Write-Host "   ✅ Virtual environment activated" -ForegroundColor Green
}

# Step 4: Install dependencies
Write-Host "`n[4/6] Installing dependencies..." -ForegroundColor Yellow
pip install -r backend\requirements.txt
if ($LASTEXITCODE -eq 0) {
    Write-Host "   ✅ Dependencies installed" -ForegroundColor Green
} else {
    Write-Host "   ❌ Failed to install dependencies" -ForegroundColor Red
    exit 1
}

# Step 5: Configure environment
Write-Host "`n[5/6] Configuring environment..." -ForegroundColor Yellow
if (!(Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "   ✅ Created .env file" -ForegroundColor Green
    Write-Host @"
   
   ⚠ IMPORTANT: Edit .env file and add your API key!
   
   For OpenAI:
     OPENAI_API_KEY=sk-your-key-here
   
   For Anthropic Claude:
     ANTHROPIC_API_KEY=your-key-here
     AI_PROVIDER=anthropic
   
   For Google Gemini:
     GOOGLE_API_KEY=your-key-here
     AI_PROVIDER=google
"@ -ForegroundColor Yellow
    
    $editNow = Read-Host "`nOpen .env file now to add API key? [Y/n]"
    if ($editNow -ne 'n' -and $editNow -ne 'N') {
        notepad .env
        Write-Host "   Please save the file after adding your API key" -ForegroundColor Cyan
        Read-Host "   Press Enter when done"
    }
} else {
    Write-Host "   ✅ .env file already exists" -ForegroundColor Green
}

# Step 6: Test installation
Write-Host "`n[6/6] Testing installation..." -ForegroundColor Yellow
$testResult = python -c "import flask, openai; print('OK')" 2>&1
if ($testResult -like "*OK*") {
    Write-Host "   ✅ Installation test passed" -ForegroundColor Green
} else {
    Write-Host "   ⚠ Some packages may be missing" -ForegroundColor Yellow
}

# Summary
Write-Host @"

╔════════════════════════════════════════════════════════════════╗
║                    Setup Complete! 🎉                          ║
╚════════════════════════════════════════════════════════════════╝

Next Steps:
-----------
1. Make sure you added your AI API key to .env file
2. Start the backend server:
   → python backend\app.py

3. Open the frontend in your browser:
   → Open: frontend\index.html
   → Or: http://localhost:5000 (if using built-in server)

4. Start chatting to create DataWedge profiles!

Quick Test:
-----------
Type in the chat: "I need a profile for barcode scanning"

Documentation:
--------------
• README.md - Project overview
• SETUP_GUIDE.md - Detailed setup instructions
• DataWedge API: https://techdocs.zebra.com/datawedge/

Troubleshooting:
----------------
• Check logs in terminal where backend is running
• Check browser console (F12) for frontend errors
• Run tests: python tests\test_datawedge.py

"@ -ForegroundColor Green

Write-Host "Ready to start? [Press any key]" -ForegroundColor Cyan
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

# Optionally start the server
Write-Host "`nStart backend server now? [Y/n]: " -ForegroundColor Yellow -NoNewline
$startServer = Read-Host
if ($startServer -ne 'n' -and $startServer -ne 'N') {
    Write-Host "`nStarting backend server..." -ForegroundColor Cyan
    Write-Host "Press Ctrl+C to stop the server`n" -ForegroundColor Yellow
    python backend\app.py
}
