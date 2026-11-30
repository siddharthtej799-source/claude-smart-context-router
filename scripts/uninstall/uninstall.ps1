$ErrorActionPreference = "Stop"
# Thin wrapper: all logic lives in ..\install\installer.py. The version probe skips the Microsoft Store "python" stub.
$exe = $null
foreach ($c in "py", "python", "python3") {
  if (Get-Command $c -ErrorAction SilentlyContinue) {
    try { & $c -c "import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)" | Out-Null } catch { continue }
    if ($LASTEXITCODE -eq 0) { $exe = $c; break }
  }
}
if (-not $exe) { Write-Host "Python 3.8+ not found. Install it from python.org, then run this again."; exit 1 }
& $exe (Join-Path $PSScriptRoot "../install/installer.py") uninstall @args
exit $LASTEXITCODE
