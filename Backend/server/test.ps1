# CyberNest Test Runner PowerShell Script
# Enhanced version for Backend/server/ directory structure
# Automatically configures Django settings and runs tests

param(
    [string]$TestCommand = "all"
)

Write-Host "🧪 Running CyberNest Tests..." -ForegroundColor Blue
Write-Host "⚙️  Configuring Django for testing..." -ForegroundColor Cyan

# Get script location and calculate paths
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$BackendDir = Split-Path -Parent $ScriptDir

# Ensure we're using test settings
$env:DJANGO_SETTINGS_MODULE = "Backend.test_settings"

Write-Host "📁 Backend Directory: $BackendDir" -ForegroundColor Yellow
Write-Host "🔧 Server Scripts: $ScriptDir" -ForegroundColor Yellow

# Change to Backend directory for proper test execution
Set-Location $BackendDir

# Check if required test files exist
if (-not (Test-Path "run_tests.py")) {
    Write-Host "❌ Error: Cannot locate run_tests.py in $BackendDir" -ForegroundColor Red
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

Write-Host "🎯 Running test command: $TestCommand" -ForegroundColor Green
Write-Host ""

# Run the test runner script
if ($TestCommand) {
    python run_tests.py $TestCommand
} else {
    python run_tests.py all
}