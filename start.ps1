$ErrorActionPreference = 'Stop'
$projectRoot = $PSScriptRoot
$postgresBin = 'C:\Program Files\PostgreSQL\18\bin'
$dataPath = Join-Path $projectRoot '.local-postgres'
$pythonPath = Join-Path $projectRoot '.venv\Scripts\python.exe'
if (!(Test-Path -LiteralPath $pythonPath)) { throw 'Install backend dependencies in .venv first. See README.md.' }
if (!(Test-Path -LiteralPath (Join-Path $projectRoot 'node_modules\vite\bin\vite.js'))) { throw 'Run npm install first.' }
function Test-LocalPort([int]$Port) {
    $client = New-Object System.Net.Sockets.TcpClient
    try { $client.Connect('127.0.0.1', $Port); return $true } catch { return $false } finally { $client.Dispose() }
}
if (!(Test-LocalPort 5433)) {
    & (Join-Path $postgresBin 'pg_ctl.exe') -D $dataPath -l (Join-Path $dataPath 'server.log') -o '-h 127.0.0.1 -p 5433' start
    if ($LASTEXITCODE -ne 0) { throw 'Could not start PostgreSQL.' }
}
$logDirectory = Join-Path $projectRoot '.logs'
New-Item -ItemType Directory -Force -Path $logDirectory | Out-Null
if (!(Test-LocalPort 5001)) {
    Start-Process -FilePath $pythonPath -ArgumentList 'app.py' -WorkingDirectory (Join-Path $projectRoot 'backend') -WindowStyle Hidden -RedirectStandardOutput (Join-Path $logDirectory 'backend.log') -RedirectStandardError (Join-Path $logDirectory 'backend-error.log')
}
if (!(Test-LocalPort 3000)) {
    $nodePath = (Get-Command node.exe).Source
    Start-Process -FilePath $nodePath -ArgumentList 'node_modules/vite/bin/vite.js --host 127.0.0.1 --port 3000 --strictPort' -WorkingDirectory $projectRoot -WindowStyle Hidden -RedirectStandardOutput (Join-Path $logDirectory 'frontend.log') -RedirectStandardError (Join-Path $logDirectory 'frontend-error.log')
}
Write-Output 'Frontend: http://127.0.0.1:3000'
Write-Output 'Backend:  http://127.0.0.1:5001'
