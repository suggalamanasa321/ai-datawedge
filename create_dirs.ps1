# Create necessary directories
New-Item -ItemType Directory -Force -Path "data\generated_profiles"
New-Item -ItemType Directory -Force -Path "data\sample_profiles"

Write-Host "✅ Directory structure created successfully!" -ForegroundColor Green
