# CyberNest Development Server PowerShell Script
# Enhanced version for Backend/server/ directory structure
# Automatically configures Django settings and starts the development server

Write-Host "🚀 Starting CyberNest Development Server..." -ForegroundColor Green
Write-Host "⚙️  Configuring Django for development..." -ForegroundColor Cyan

# Get script location and calculate paths
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$BackendDir = Split-Path -Parent $ScriptDir

# Ensure we're using development settings
$env:DJANGO_SETTINGS_MODULE = "Backend.settings"

Write-Host "📁 Backend Directory: $BackendDir" -ForegroundColor Yellow
Write-Host "🔧 Server Scripts: $ScriptDir" -ForegroundColor Yellow

# Change to Backend directory for proper Django execution
Set-Location $BackendDir

# Check if manage.py exists
if (-not (Test-Path "manage.py")) {
    Write-Host "❌ Error: Cannot locate manage.py in $BackendDir" -ForegroundColor Red
    Write-Host "💡 Make sure you're running this from the correct location" -ForegroundColor Yellow
    exit 1
}

# Activate virtual environment if it exists
$VenvPaths = @(
    ".\.venv\Scripts\Activate.ps1",
    "..\.venv\Scripts\Activate.ps1"
)

foreach ($VenvPath in $VenvPaths) {
    if (Test-Path $VenvPath) {
        Write-Host "🔧 Activating virtual environment..." -ForegroundColor Cyan
        & $VenvPath
        break
    }
}

Write-Host "🎯 Launching Django development server..." -ForegroundColor Green
Write-Host "   💡 Press Ctrl+C to stop the server" -ForegroundColor Gray
Write-Host "   🌐 Visit http://127.0.0.1:8000/ in your browser" -ForegroundColor Gray
Write-Host ""

# Run the development server script
python server/dev_server.py