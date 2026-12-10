param(
    [ValidateRange(1024, 65535)][int]$DbPort = 55437,
    [ValidateRange(1024, 65535)][int]$ApiPort = 8010,
    [ValidateRange(1024, 65535)][int]$StreamlitPort = 8501,
    [switch]$WithStreamlit = $true
)

$ErrorActionPreference = 'Stop'
$db = $null
$api = $null
$previousDbUrl = $env:AI15_THU_DATABASE_URL
$previousApiPort = $env:AI15_THU_API_PORT
$previousUtf8 = $env:PYTHONUTF8

function Test-LocalPort([int]$port) {
    $client = [Net.Sockets.TcpClient]::new()
    try {
        return $client.ConnectAsync('127.0.0.1', $port).Wait(250) -and $client.Connected
    } catch {
        return $false
    } finally {
        $client.Dispose()
    }
}

function Wait-LocalServer($process, [int]$port, [string]$name, [string]$errorLog) {
    $deadline = [DateTime]::UtcNow.AddSeconds(25)
    while (!$process.HasExited -and [DateTime]::UtcNow -lt $deadline -and !(Test-LocalPort $port)) {
        Start-Sleep -Milliseconds 200
    }
    if ($process.HasExited -or !(Test-LocalPort $port)) { throw "$name could not start. See $errorLog." }
}

Push-Location -LiteralPath $PSScriptRoot
try {
    $ports = @($DbPort, $ApiPort)
    if ($WithStreamlit) { $ports += $StreamlitPort }
    if (@($ports | Select-Object -Unique).Count -ne $ports.Count) {
        throw 'The database, API, and Streamlit must use different ports.'
    }
    foreach ($port in $ports) {
        if (Test-LocalPort $port) { throw "Port $port is already in use. Pick a different port." }
    }
    $env:PYTHONUTF8 = '1'
    $python = Join-Path $PSScriptRoot '.venv/Scripts/python.exe'
    if (!(Test-Path -LiteralPath $python)) {
        $installed = & py -0p
        $version = '-3.13'
        if ($installed -match '-V:Astral/CPython3\.13' -and !($installed -match '-V:3\.13')) {
            $version = '-V:Astral/CPython3.13'
        }
        & py $version -m venv .venv
        if ($LASTEXITCODE) { throw 'Install Python 3.13 or create the demo .venv with it first.' }
    }
    & $python -m pip install --disable-pip-version-check -q -r requirements.txt
    if ($LASTEXITCODE) { throw 'Python package installation failed.' }
    if ($WithStreamlit) {
        $uiPython = Join-Path $PSScriptRoot '.venv/streamlit/Scripts/python.exe'
        if (!(Test-Path -LiteralPath $uiPython)) {
            & $python -m venv .venv/streamlit
            if ($LASTEXITCODE) { throw 'The Streamlit environment could not be created.' }
        }
        & $uiPython -m pip install --disable-pip-version-check -q 'streamlit==1.62.0'
        if ($LASTEXITCODE) { throw 'Streamlit installation failed.' }
    }

    $tuesday = Join-Path $PSScriptRoot '../week-02-tuesday-pdf-rag'
    if (!(Test-Path -LiteralPath (Join-Path $tuesday 'infer.cjs'))) {
        throw 'Keep the Tuesday and Thursday demos next to each other.'
    }
    if (!(Test-Path -LiteralPath (Join-Path $tuesday 'node_modules/onnxruntime-web/package.json'))) {
        & npm.cmd --prefix $tuesday ci
        if ($LASTEXITCODE) { throw 'Tuesday Node.js package installation failed.' }
    }

    $runtime = Join-Path $PSScriptRoot '.venv/pglite'
    $entry = '.venv/pglite/node_modules/@electric-sql/pglite-socket/dist/scripts/server.js'
    if (!(Test-Path -LiteralPath $entry) -or !(Test-Path -LiteralPath "$runtime/node_modules/@electric-sql/pglite-pgvector/package.json")) {
        New-Item -ItemType Directory -Force -Path $runtime | Out-Null
        & npm.cmd install --prefix $runtime --no-save --no-package-lock --no-audit --no-fund '@electric-sql/pglite@0.6.3' '@electric-sql/pglite-socket@0.3.3' '@electric-sql/pglite-pgvector@0.1.3'
        if ($LASTEXITCODE) { throw 'PGlite installation failed.' }
    }

    $db = Start-Process -FilePath (Get-Command node.exe).Source -WindowStyle Hidden -PassThru `
        -WorkingDirectory $PSScriptRoot -ArgumentList $entry, '--host=127.0.0.1', "--port=$DbPort", '--db=memory://', '--extensions=@electric-sql/pglite-pgvector:vector' `
        -RedirectStandardOutput "$runtime/db-$DbPort.log" -RedirectStandardError "$runtime/db-$DbPort-error.log"
    Wait-LocalServer $db $DbPort 'PGlite' "$runtime/db-$DbPort-error.log"

    $env:AI15_THU_DATABASE_URL = "postgresql://postgres:postgres@127.0.0.1:$DbPort/postgres?sslmode=disable"
    $env:AI15_THU_API_PORT = [string]$ApiPort
    & $python -B 01_seed.py
    if ($LASTEXITCODE) { throw 'The demo tables could not be created.' }
    if ($WithStreamlit) {
        $api = Start-Process -FilePath $python -WindowStyle Hidden -PassThru -WorkingDirectory $PSScriptRoot `
            -ArgumentList '-B', '05_server.py' -RedirectStandardOutput "$runtime/api-$ApiPort.log" `
            -RedirectStandardError "$runtime/api-$ApiPort-error.log"
        Wait-LocalServer $api $ApiPort 'Question server' "$runtime/api-$ApiPort-error.log"
        & $uiPython -B -m streamlit run 07_streamlit.py --server.address 127.0.0.1 --server.port $StreamlitPort --server.headless true --browser.gatherUsageStats false
    } else {
        & $python -B 05_server.py
    }
    if ($LASTEXITCODE -and $LASTEXITCODE -ne 130) { throw 'The application stopped with an error.' }
} finally {
    if ($api -and !$api.HasExited) { & taskkill.exe /PID $api.Id /T /F | Out-Null }
    if ($db -and !$db.HasExited) { $db.Kill(); $db.WaitForExit() }
    $env:AI15_THU_DATABASE_URL = $previousDbUrl
    $env:AI15_THU_API_PORT = $previousApiPort
    $env:PYTHONUTF8 = $previousUtf8
    Pop-Location
}
