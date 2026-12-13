# TelNova v0.4: check the downloads, join the three invoice parts and check the result.
# Works with Windows PowerShell 5.1 and PowerShell 7. Reads SHA256SUMS.txt from the same folder.
# Usage: put this script, SHA256SUMS.txt and the downloaded files in one folder, then run join-invoice-parts.cmd.
param([string]$Folder = $PSScriptRoot)
$ErrorActionPreference = 'Stop'
$Joined = 'telnova-v0.4-invoice-lines.parquet'
$Parts = @('telnova-v0.4-invoice-lines.parquet.part1', 'telnova-v0.4-invoice-lines.parquet.part2', 'telnova-v0.4-invoice-lines.parquet.part3')
$Customers = 'telnova-v0.4-customers.parquet'

function Fail([string]$Message) { Write-Host "FAILED: $Message" -ForegroundColor Red; exit 1 }
function Hash([string]$Path) { (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant() }

$SumsPath = Join-Path $Folder 'SHA256SUMS.txt'
if (-not (Test-Path -LiteralPath $SumsPath)) { Fail "SHA256SUMS.txt not found in $Folder" }
$Expected = @{}
foreach ($Line in Get-Content -LiteralPath $SumsPath) {
    if ($Line -match '^([0-9a-f]{64})\s+\*?(.+)$') { $Expected[$Matches[2].Trim()] = $Matches[1] }
}
foreach ($Name in @($Customers) + $Parts + @($Joined)) {
    if (-not $Expected.ContainsKey($Name)) { Fail "SHA256SUMS.txt has no line for $Name" }
}

$CustomersPath = Join-Path $Folder $Customers
if (Test-Path -LiteralPath $CustomersPath) {
    Write-Host "Checking $Customers ..."
    if ((Hash $CustomersPath) -ne $Expected[$Customers]) { Fail "$Customers does not match its SHA-256. Download it again." }
    Write-Host "  OK"
} else {
    Write-Host "Note: $Customers is not in this folder; skipped."
}

$JoinedPath = Join-Path $Folder $Joined
if (Test-Path -LiteralPath $JoinedPath) {
    Write-Host "$Joined already exists; checking it ..."
    if ((Hash $JoinedPath) -eq $Expected[$Joined]) { Write-Host "  OK. Nothing to do."; exit 0 }
    Fail "$Joined exists but does not match its SHA-256. Delete it and run this script again."
}

foreach ($Name in $Parts) {
    $Path = Join-Path $Folder $Name
    if (-not (Test-Path -LiteralPath $Path)) { Fail "$Name not found in $Folder" }
    Write-Host "Checking $Name ..."
    if ((Hash $Path) -ne $Expected[$Name]) { Fail "$Name does not match its SHA-256. Download it again." }
    Write-Host "  OK"
}

$Temp = "$JoinedPath.joining"
if (Test-Path -LiteralPath $Temp) { Remove-Item -LiteralPath $Temp }
Write-Host "Joining the three parts into $Joined ..."
$Out = [System.IO.File]::Open($Temp, [System.IO.FileMode]::CreateNew, [System.IO.FileAccess]::Write)
try {
    foreach ($Name in $Parts) {
        $In = [System.IO.File]::OpenRead((Join-Path $Folder $Name))
        try { $In.CopyTo($Out, 8MB) } finally { $In.Dispose() }
    }
} finally { $Out.Dispose() }

Write-Host "Checking $Joined ..."
if ((Hash $Temp) -ne $Expected[$Joined]) { Remove-Item -LiteralPath $Temp; Fail "the joined file does not match its SHA-256." }
Move-Item -LiteralPath $Temp -Destination $JoinedPath
Write-Host "OK: $Joined is complete and matches its SHA-256. You may delete the three .part files." -ForegroundColor Green
exit 0
