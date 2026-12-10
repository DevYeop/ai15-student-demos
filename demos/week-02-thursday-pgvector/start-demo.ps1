param(
    [ValidateRange(1024, 65535)][int]$DbPort = 55437,
    [ValidateRange(1024, 65535)][int]$ApiPort = 8010
)

$ErrorActionPreference = 'Stop'
$db = $null
$previousDbUrl = $env:AI15_THU_DATABASE_URL
$previousSqlite = $env:AI15_THU_SQLITE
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

Push-Location -LiteralPath $PSScriptRoot
try {
    if ($DbPort -eq $ApiPort -or (Test-LocalPort $DbPort) -or (Test-LocalPort $ApiPort)) {
        throw "Use two free local ports. Requested DB port: $DbPort, API port: $ApiPort."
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

    $tuesday = Join-Path $PSScriptRoot '../week-02-tuesday-pdf-rag'
    $sqlite = Join-Path $tuesday 'basics-vectors.sqlite3'
    $pdf = Join-Path $tuesday 'recycling.pdf'
    if (!(Test-Path -LiteralPath (Join-Path $tuesday 'infer.cjs'))) {
        throw 'Keep the Tuesday and Thursday demos next to each other.'
    }
    if (!(Test-Path -LiteralPath (Join-Path $tuesday 'node_modules/onnxruntime-web/package.json'))) {
        & npm.cmd --prefix $tuesday ci
        if ($LASTEXITCODE) { throw 'Tuesday Node.js package installation failed.' }
    }
    if (!(Test-Path -LiteralPath $sqlite)) {
        $pdfHash = 'BF8ABF8D73F566D7E01AA3C4100EE8D5434E6F02F082B3B44AC96125BB4D57B2'
        if (!(Test-Path -LiteralPath $pdf)) {
            $download = Join-Path $PSScriptRoot '.venv/recycling.pdf.download'
            try {
                & curl.exe -fsSL 'https://www.law.go.kr/LSW/flDownload.do?flSeq=160907851' -o $download
                if ($LASTEXITCODE -or (Get-FileHash -LiteralPath $download).Hash -ne $pdfHash) {
                    throw 'The official PDF download failed verification.'
                }
                Move-Item -LiteralPath $download -Destination $pdf
            } finally {
                if (Test-Path -LiteralPath $download) { Remove-Item -LiteralPath $download }
            }
        }
        if ((Get-FileHash -LiteralPath $pdf).Hash -ne $pdfHash) { throw 'The existing PDF has a different SHA-256.' }
        & $python -B (Join-Path $tuesday 'examples/02_store.py')
        if ($LASTEXITCODE) { throw 'Tuesday SQLite preparation failed.' }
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
        -RedirectStandardOutput "$runtime/server.log" -RedirectStandardError "$runtime/server-error.log"
    $deadline = [DateTime]::UtcNow.AddSeconds(20)
    while (!$db.HasExited -and [DateTime]::UtcNow -lt $deadline -and !(Test-LocalPort $DbPort)) {
        Start-Sleep -Milliseconds 200
    }
    if ($db.HasExited -or !(Test-LocalPort $DbPort)) { throw "PGlite failed to start. See $runtime/server-error.log." }

    $env:AI15_THU_DATABASE_URL = "postgresql://postgres:postgres@127.0.0.1:$DbPort/postgres?sslmode=disable"
    $env:AI15_THU_SQLITE = $sqlite
    $env:AI15_THU_API_PORT = [string]$ApiPort
    & $python -B 01_seed.py
    if ($LASTEXITCODE) { throw 'The demo tables could not be created.' }
    & $python -B 02_compare.py
    if ($LASTEXITCODE) { throw 'The database comparison failed.' }
    & $python -B 05_server.py
    if ($LASTEXITCODE -and $LASTEXITCODE -ne 130) { throw 'The question server stopped with an error.' }
} finally {
    if ($db -and !$db.HasExited) { $db.Kill(); $db.WaitForExit() }
    $env:AI15_THU_DATABASE_URL = $previousDbUrl
    $env:AI15_THU_SQLITE = $previousSqlite
    $env:AI15_THU_API_PORT = $previousApiPort
    $env:PYTHONUTF8 = $previousUtf8
    Pop-Location
}
