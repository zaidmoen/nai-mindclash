# Initialize the dedicated MINDCLASH Supabase database. Run locally, never in a public build.
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (!(Test-Path ".venv\Scripts\python.exe")) {
    py -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw "Virtual environment creation failed." }
}
$python = (Resolve-Path ".venv\Scripts\python.exe").Path
& $python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed." }

Write-Host "Paste the complete Supabase Session pooler DATABASE_URL (with password replaced). It will be hidden."
$secure = Read-Host "DATABASE_URL" -AsSecureString
$ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
try {
    $url = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($ptr)
    $uri = [Uri]$url
    $ref = "wctxbcckujwrkexxetaj"
    if ($uri.Scheme -notin @("postgresql","postgres") -or $uri.Port -ne 5432 -or !($uri.Host -eq "db.$ref.supabase.co" -or ($uri.Host.EndsWith(".pooler.supabase.com") -and $uri.UserInfo.Split(":")[0] -eq "postgres.$ref"))) {
        throw "Expected the dedicated MINDCLASH project Session pooler or direct PostgreSQL URL on port 5432."
    }
    $env:DATABASE_URL = $url
    $env:DATABASE_SCHEMA = "mindclash"
    $env:DJANGO_DEBUG = "0"
    $env:DJANGO_SECRET_KEY = (& $python -c "import secrets; print(secrets.token_urlsafe(64))").Trim()
    $env:REGISTRATION_OPEN = "0"
    & $python manage.py migrate --noinput
    if ($LASTEXITCODE -ne 0) { throw "Migration failed. Check the connection string and database password." }
    & $python manage.py showmigrations
    if ($LASTEXITCODE -ne 0) { throw "Migration verification failed." }
    & $python manage.py createsuperuser
    if ($LASTEXITCODE -ne 0) { throw "Admin creation failed; migrations are already applied." }
    Write-Host "Database migrations applied and administrator created." -ForegroundColor Green
} finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($ptr)
    Remove-Item Env:DATABASE_URL,Env:DATABASE_SCHEMA,Env:DJANGO_SECRET_KEY,Env:DJANGO_DEBUG,Env:REGISTRATION_OPEN -ErrorAction SilentlyContinue
    Remove-Variable url,secure,uri -ErrorAction SilentlyContinue
}
