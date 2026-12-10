# Ejecuta QUINI_6 en local con el código actual de la carpeta, para probarlo a mano.
#
# Garantías:
#   1. Detiene TODA instancia anterior (runserver, procesar_extracciones, procesar_cargas, el
#      vigilante de Tailwind y lo que escuche en el puerto 8000) y comprueba que no quede ninguna.
#   2. Reinstala dependencias solo si cambió pyproject.toml o package-lock.json.
#   3. Regenera los recursos no versionados (static/vendor, static/css/app.css), aplica las
#      migraciones y ejecuta "manage.py check".
#   4. Quita del entorno las variables QUINI6_* / E2E_* heredadas (p. ej. QUINI6_DB_SQLITE de una
#      corrida E2E): manda el .env.
#   5. Arranca una instancia de cada proceso y verifica: una sola raíz por proceso, todas creadas en
#      esta ejecución, el puerto 8000 es de este runserver, el CSS servido es el del disco y la
#      página pide app.css y ui.js con ?v= (si no, el navegador reusa una copia vieja con F5).
#
# Uso: powershell -NoProfile -ExecutionPolicy Bypass -File .claude/skills/ejecutar-local/ejecutar.ps1 [-Detener]
param([switch]$Detener)

$ErrorActionPreference = 'Stop'
$raiz = (Resolve-Path (Join-Path $PSScriptRoot '..\..\..')).Path
Set-Location $raiz
$py = Join-Path $raiz '.venv\Scripts\python.exe'
$puerto = 8000
$url = "http://127.0.0.1:$puerto"
$patron = 'manage\.py"?\s+(runserver|procesar_extracciones|procesar_cargas)|estilos[\\/]django\.css.*--watch|css:watch'
$comandos = 'runserver', 'procesar_extracciones', 'procesar_cargas'
$inicio = Get-Date

function Write-Paso([string]$texto) { Write-Host "`n== $texto" -ForegroundColor Cyan }

function Invoke-Nativo([string]$nombre, [scriptblock]$bloque) {
    # Los programas nativos escriben avisos en stderr: no deben cortar el script, el código de salida sí.
    $ErrorActionPreference = 'Continue'
    & $bloque
    if ($LASTEXITCODE -ne 0) { throw "Falló: $nombre (código $LASTEXITCODE)" }
}

function Get-ProcesosQuini {
    @(Get-CimInstance Win32_Process | Where-Object {
            $_.ProcessId -ne $PID -and
            $_.Name -match '^(python|pythonw|node|cmd)\.exe$' -and
            $_.CommandLine -match $patron
        })
}

function Get-DuenoPuerto {
    @(Get-NetTCPConnection -LocalPort $puerto -State Listen -ErrorAction SilentlyContinue |
            ForEach-Object OwningProcess | Where-Object { $_ -gt 0 } | Sort-Object -Unique)
}

function Stop-ProcesosQuini {
    $ids = @(Get-ProcesosQuini | ForEach-Object ProcessId) + @(Get-DuenoPuerto) | Sort-Object -Unique
    # Un hijo puede haber caído ya con su padre: taskkill falla y no importa.
    $ErrorActionPreference = 'Continue'
    foreach ($id in $ids) { & taskkill /T /F /PID $id 2>&1 | Out-Null }
    for ($i = 0; $i -lt 30; $i++) {
        if ((Get-ProcesosQuini).Count -eq 0 -and (Get-DuenoPuerto).Count -eq 0) { return $ids.Count }
        Start-Sleep -Milliseconds 500
    }
    $quedan = (Get-ProcesosQuini | ForEach-Object { "$($_.ProcessId): $($_.CommandLine)" }) -join "`n"
    throw "No se pudieron detener las instancias anteriores:`n$quedan`nPuerto ${puerto}: $(Get-DuenoPuerto)"
}

function Test-Cambio([string]$archivo, [string]$marca) {
    $hash = (Get-FileHash $archivo -Algorithm SHA256).Hash
    $previo = if (Test-Path $marca) { (Get-Content $marca -Raw).Trim() } else { '' }
    return @{ Cambio = ($hash -ne $previo); Hash = $hash }
}

function Start-Proceso([string]$nombre, [string]$exe, [string[]]$argumentos) {
    Start-Process -FilePath $exe -ArgumentList $argumentos -WorkingDirectory $raiz -WindowStyle Hidden -PassThru `
        -RedirectStandardOutput (Join-Path $raiz ".$nombre.log") `
        -RedirectStandardError (Join-Path $raiz ".$nombre.err.log")
}

# --- 1. Detener todo lo anterior -----------------------------------------------------------------
Write-Paso 'Deteniendo instancias anteriores'
$detenidos = Stop-ProcesosQuini
Write-Host "Procesos detenidos: $detenidos. No queda ninguno y el puerto $puerto está libre."
if ($Detener) { exit 0 }

# --- 2. Código que se va a ejecutar --------------------------------------------------------------
Write-Paso 'Código'
$rama = git branch --show-current
$commit = git log -1 --format='%h %s (%cr)'
$cambios = @(git status --porcelain)
Write-Host "Rama: $rama"
Write-Host "Último commit: $commit"
Write-Host "Cambios sin commit (incluidos en la ejecución): $($cambios.Count)"
$cambios | Select-Object -First 15 | ForEach-Object { Write-Host "  $_" }

# --- 3. Entorno: manda el .env ------------------------------------------------------------------
Write-Paso 'Entorno'
if (-not (Test-Path '.env')) { Copy-Item '.env.example' '.env'; Write-Host 'No había .env: se copió .env.example.' }
$heredadas = @(Get-ChildItem env: | Where-Object { $_.Name -match '^(QUINI6_|NEXT_PUBLIC_QUINI6_|E2E_)' })
$heredadas | ForEach-Object { [Environment]::SetEnvironmentVariable($_.Name, $null, 'Process') }
if ($heredadas.Count) { Write-Host "Variables heredadas quitadas: $(($heredadas | ForEach-Object Name) -join ', ')" }
else { Write-Host 'Sin variables heredadas: se usa el .env.' }
$env:PYTHONUNBUFFERED = '1'
$dbNombre = (Select-String -Path '.env' -Pattern '^\s*QUINI6_DB_NAME\s*=\s*(.*)$' | Select-Object -Last 1)
$dbNombre = if ($dbNombre) { $dbNombre.Matches[0].Groups[1].Value.Trim().Trim('"', "'") } else { '' }
if ($dbNombre) {
    Write-Host "Base: PostgreSQL ($dbNombre) -> docker compose up -d --wait db"
    Invoke-Nativo 'docker compose up db' { docker compose up -d --wait db }
}
else {
    Write-Host 'Base: SQLite (db.sqlite3)'
}

# --- 4. Dependencias (solo si cambiaron) --------------------------------------------------------
Write-Paso 'Dependencias'
if (-not (Test-Path $py)) { Invoke-Nativo 'crear .venv' { python -m venv .venv } }
$marcaPy = Join-Path $raiz '.venv\.quini6-pyproject.sha256'
$py_ = Test-Cambio 'pyproject.toml' $marcaPy
if ($py_.Cambio) {
    Write-Host 'pyproject.toml cambió: pip install -e ".[dev]"'
    Invoke-Nativo 'pip install' { & $py -m pip install -q -e '.[dev]' }
    Set-Content $marcaPy $py_.Hash
}
else { Write-Host 'Python: sin cambios.' }
$marcaNpm = Join-Path $raiz 'node_modules\.quini6-lock.sha256'
$npm_ = Test-Cambio 'package-lock.json' $marcaNpm
if ($npm_.Cambio) {
    Write-Host 'package-lock.json cambió: npm ci'
    Invoke-Nativo 'npm ci' { npm ci --no-audit --no-fund }
    Set-Content $marcaNpm $npm_.Hash
}
else { Write-Host 'Node: sin cambios.' }

# --- 5. Recursos generados, migraciones y comprobación ------------------------------------------
Write-Paso 'Recursos y base'
Invoke-Nativo 'npm run build:django' { npm run build:django --silent }
Invoke-Nativo 'migrate' { & $py manage.py migrate --noinput }
Invoke-Nativo 'check' { & $py manage.py check }

# --- 6. Arranque ---------------------------------------------------------------------------------
Write-Paso 'Arrancando'
$procesos = [ordered]@{
    runserver             = Start-Proceso 'runserver' $py @('manage.py', 'runserver', "127.0.0.1:$puerto")
    procesar_extracciones = Start-Proceso 'procesar_extracciones' $py @('manage.py', 'procesar_extracciones')
    procesar_cargas       = Start-Proceso 'procesar_cargas' $py @('manage.py', 'procesar_cargas')
    # --watch=always: sin él Tailwind deja de vigilar porque el proceso oculto no tiene entrada estándar.
    css_watch             = Start-Proceso 'css-watch' (Join-Path $raiz 'node_modules\.bin\tailwindcss.cmd') @('-i', 'estilos/django.css', '-o', 'static/css/app.css', '--watch=always')
}

$respuesta = $null
for ($i = 0; $i -lt 60 -and -not $respuesta; $i++) {
    Start-Sleep -Milliseconds 500
    if ($procesos.runserver.HasExited) { break }
    try { $respuesta = Invoke-WebRequest "$url/" -UseBasicParsing -TimeoutSec 5 } catch { }
}
if (-not $respuesta -or $respuesta.StatusCode -ne 200) {
    throw "runserver no respondió en $url/. Ver .runserver.err.log"
}
Start-Sleep -Seconds 2   # margen para que un trabajador que falla al importar termine

# --- 7. Verificación -----------------------------------------------------------------------------
Write-Paso 'Verificando'
$errores = @()
foreach ($nombre in $procesos.Keys) {
    if ($procesos[$nombre].HasExited) { $errores += "$nombre terminó. Ver .$($nombre -replace '_watch','-watch').err.log" }
}
$vivos = Get-ProcesosQuini
$idsVivos = @($vivos | ForEach-Object ProcessId)
foreach ($c in $comandos) {
    $raices = @($vivos | Where-Object { $_.CommandLine -match "manage\.py`"?\s+$c" -and $idsVivos -notcontains $_.ParentProcessId })
    if ($raices.Count -ne 1) { $errores += "$c tiene $($raices.Count) instancias (se espera 1)." }
}
$viejos = @($vivos | Where-Object { $_.CreationDate -lt $inicio })
if ($viejos.Count) { $errores += "Hay $($viejos.Count) procesos anteriores a esta ejecución: $($viejos.ProcessId -join ', ')" }
$dueno = Get-DuenoPuerto
if ($dueno.Count -ne 1 -or $idsVivos -notcontains $dueno[0]) { $errores += "El puerto $puerto no es de este runserver (PID $dueno)." }
$cssServido = Join-Path $env:TEMP 'quini6-app-servido.css'
Invoke-WebRequest "$url/static/css/app.css" -UseBasicParsing -OutFile $cssServido
if ((Get-FileHash $cssServido).Hash -ne (Get-FileHash 'static\css\app.css').Hash) {
    $errores += 'El CSS servido no coincide con static/css/app.css.'
}
Remove-Item $cssServido -ErrorAction SilentlyContinue
# Sin la versión en la dirección, F5 reusa un ui.js o app.css viejo de la caché (quini6/estaticos.py).
foreach ($recurso in 'css/app.css', 'js/ui.js') {
    if ($respuesta.Content -notmatch [regex]::Escape("/static/${recurso}?v=")) {
        $errores += "La página pide /static/$recurso sin ?v=: el navegador podría usar una copia vieja (ver quini6/estaticos.py)."
    }
}

if ($errores.Count) {
    Write-Host "`nFALLÓ la verificación:" -ForegroundColor Red
    $errores | ForEach-Object { Write-Host "  - $_" -ForegroundColor Red }
    exit 1
}

Write-Host "`nLISTO: QUINI_6 corre con el código actual de '$rama' ($commit; $($cambios.Count) cambios sin commit)." -ForegroundColor Green
Write-Host "Abrir: $url/"
foreach ($nombre in $procesos.Keys) { Write-Host ("  {0,-22} PID {1}" -f $nombre, $procesos[$nombre].Id) }
Write-Host 'Registros: .runserver.err.log (pedidos y errores), .procesar_extracciones.log, .procesar_cargas.log, .css-watch.err.log'
