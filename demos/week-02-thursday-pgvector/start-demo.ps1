# Compatibility launcher for Windows. Install requirements.txt first.
Push-Location -LiteralPath $PSScriptRoot
try {
    & python -m streamlit run 07_streamlit.py @args
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
