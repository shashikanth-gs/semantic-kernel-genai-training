<#
.SYNOPSIS
  Bootstraps a local Python virtual environment intelligently on Windows.
  Works even if multiple Python installations exist or PATH is messy.
#>

Write-Host "🧠 Bootstrapping local Python environment..." -ForegroundColor Cyan

# --- 1. Locate best available Python 3.x ---
$pythonCandidates = @(
    "python.exe",
    "py.exe",
    "C:\Python313\python.exe",
    "C:\Python312\python.exe",
    "C:\Program Files\Python313\python.exe",
    "C:\Program Files\Python312\python.exe"
)

$pythonCmd = $null
foreach ($candidate in $pythonCandidates) {
    $cmd = Get-Command $candidate -ErrorAction SilentlyContinue
    if ($cmd) {
        $pythonCmd = $cmd.Source
        break
    }
}

# --- 2. Try the Windows launcher if nothing found ---
if (-not $pythonCmd) {
    Write-Host "⚠️  Python not found in PATH, trying py launcher..." -ForegroundColor Yellow
    $pythonVersion = (& py -0p 2>$null | Select-String "3\." | Select-Object -First 1)
    if ($pythonVersion) {
        $pythonCmd = $pythonVersion.ToString().Trim()
    }
}

if (-not $pythonCmd) {
    Write-Host "❌ No suitable Python 3.x found. Please install Python from https://www.python.org/downloads/ and re-run this script." -ForegroundColor Red
    exit 1
}

Write-Host "✅ Using Python: $pythonCmd" -ForegroundColor Green
& $pythonCmd --version

# --- 3. Create local virtual environment ---
$venvPath = ".\.venv"
if (-not (Test-Path $venvPath)) {
    Write-Host "📦 Creating local virtual environment..."
    & $pythonCmd -m venv $venvPath
}

# --- 4. Activate environment ---
$activatePath = Join-Path $venvPath "Scripts\Activate.ps1"
if (-not (Test-Path $activatePath)) {
    Write-Host "❌ Could not find activation script in $activatePath" -ForegroundColor Red
    exit 1
}

Write-Host "⚙️  Activating environment..."
. $activatePath

# --- 5. Upgrade pip and install dependencies if present ---
Write-Host "⬆️  Upgrading pip..." -ForegroundColor Cyan
python -m pip install --upgrade pip | Out-Null

if (Test-Path "requirements.txt") {
    Write-Host "📚 Installing dependencies from requirements.txt..." -ForegroundColor Cyan
    pip install -r requirements.txt
}

Write-Host "`n✅ Environment ready! Use this command to activate later:"
Write-Host "   .\.venv\Scripts\Activate.ps1" -ForegroundColor Green
