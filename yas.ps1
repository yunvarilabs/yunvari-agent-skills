# Yunvari Agent Skills: every command (Windows). Example: ./yas.ps1 status | list | deps | rollback | export --out my-setup.json
$ErrorActionPreference = 'Stop'
$py = $null
foreach ($c in @(@('py', '-3'), @('python'), @('python3'))) {
    if (-not (Get-Command $c[0] -ErrorAction SilentlyContinue)) { continue }
    $rest = @($c | Select-Object -Skip 1)
    try { & $c[0] @rest -c 'import sys; sys.exit(sys.version_info < (3, 9))' 2>$null } catch { continue }
    if ($LASTEXITCODE -eq 0) { $py = $c; break }
}
if (-not $py) {
    Write-Host 'Python 3.9 or newer is required. Install it, open a new terminal and try again:'
    Write-Host '  winget install --id Python.Python.3.13 -e'
    exit 1
}
# PowerShell turns a,b into a list; put it back together
$list = @($args | ForEach-Object { if ($_ -is [array]) { $_ -join ',' } else { "$_" } })
$rest = @($py | Select-Object -Skip 1)
& $py[0] @rest (Join-Path $PSScriptRoot 'installer/yas.py') @list
exit $LASTEXITCODE
