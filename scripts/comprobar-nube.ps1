# Comprobacion de una nube propia en Tailscale sin contrasenas.
# Ejemplo: .\comprobar-nube.ps1 -Nombre servidor.red.ts.net
param(
  [Parameter(Mandatory=$true)]
  [ValidatePattern('^[a-zA-Z0-9-]+\.[a-zA-Z0-9-]+\.ts\.net$')]
  [string]$Nombre
)
$ErrorActionPreference = 'Stop'
$base = 'https://' + $nombre
$cliente = Join-Path $env:ProgramFiles 'Tailscale\tailscale.exe'
$curlLocal = Join-Path $env:SystemRoot 'System32\curl.exe'
if (!(Test-Path -LiteralPath $cliente)) {throw 'Instala el cliente oficial de Tailscale en la estacion.'}
if (!(Test-Path -LiteralPath $curlLocal)) {throw 'Falta curl.exe de Windows.'}
$red = (& $cliente status --json 2>$null | Out-String | ConvertFrom-Json)
if ($red.BackendState -ne 'Running') {throw 'Conecta Tailscale en la estacion.'}
$servidor = @($red.Peer.PSObject.Properties.Value | Where-Object { $_.DNSName -eq "$nombre." })
if ($servidor.Count -ne 1 -or !$servidor[0].Online) {throw 'El servidor no aparece conectado. Comprueba que el contenedor este encendido y en la misma red privada.'}
$destinos = @([Net.Dns]::GetHostAddresses($nombre) | ForEach-Object { $_.IPAddressToString })
if ($destinos.Count -lt 1 -or @($destinos | Where-Object { $_ -notin $servidor[0].TailscaleIPs }).Count -gt 0) {throw 'Verifica MagicDNS. El nombre del servidor no coincide con el dispositivo conectado.'}
Write-Output 'OK   Tailscale y DNS del servidor'
function Test-NubeEndpoint {
    param([string]$Ruta, [int]$Esperado, [string]$Tipo = '', [string]$Metodo = 'HEAD')
    $opciones = @('--head')
    if ($Metodo -eq 'GET') { $opciones = @('--request','GET') }
    if ($Metodo -eq 'PROPFIND') { $opciones = @('--request','PROPFIND','--header','Depth: 0') }
    $lineas = & $curlLocal -q --noproxy '*' --proto '=https' --silent --show-error --connect-timeout 12 --max-time 22 @opciones -D - -o NUL "$base$Ruta"
    if ($LASTEXITCODE -ne 0) {throw "Fallo de red o de certificado en $Ruta. Reintenta con Tailscale conectado."}
    $linea = @($lineas | Where-Object {$_ -match '^HTTP/[^ ]+ [0-9]{3}'})[-1]
    if (!$linea -or $linea.Split(' ')[1] -ne [string]$Esperado) {throw "Comprueba $Ruta. Se esperaba HTTP $Esperado. Respuesta $linea"}
    if ($Tipo -and !($lineas -match "^Content-Type:\s*($Tipo)(;|\s|$)")) {throw "Tipo de contenido inesperado en $Ruta"}
    if ($Ruta -eq '/login') {
        foreach ($patron in @('^Strict-Transport-Security:\s*max-age=[1-9]','^Content-Security-Policy:','^X-Content-Type-Options:\s*nosniff','^X-Frame-Options:\s*SAMEORIGIN')) {
            if (!($lineas -match $patron)) {throw 'Revisa los encabezados de seguridad de Nextcloud.'}
        }
    }
    if ($Esperado -eq 301 -and $lineas -notcontains "Location: $base/remote.php/dav/") {throw "Redireccion inesperada en $Ruta"}
    if ($Ruta -in @('/.well-known/nodeinfo','/.well-known/webfinger') -and !($lineas -match '^X-Nextcloud-Well-Known:\s*1')) {throw "Falta la respuesta de Nextcloud para $Ruta"}
    Write-Output "OK   HTTP $Esperado  $Ruta"
}
Test-NubeEndpoint '/login' 200 'text/html' 'GET'
Test-NubeEndpoint '/status.php' 200 'application/json'
Test-NubeEndpoint '/remote.php/dav/' 401 '' 'PROPFIND'
Test-NubeEndpoint '/data/.ncdata' 404 '' 'GET'
Test-NubeEndpoint '/srv/nube/.ncdata' 404 '' 'GET'
Test-NubeEndpoint '/apps/settings/js/esm-test.mjs' 200 'text/javascript|application/javascript'
Test-NubeEndpoint '/apps/settings/js/map-test.js.map' 200
Test-NubeEndpoint '/core/fonts/NotoSans-Regular-latin.woff2' 200 'font/woff2'
Test-NubeEndpoint '/ocm-provider/' 200 'application/json'
Test-NubeEndpoint '/ocs-provider/' 200 'application/json'
Test-NubeEndpoint '/.well-known/caldav' 301
Test-NubeEndpoint '/.well-known/carddav' 301
Test-NubeEndpoint '/.well-known/nodeinfo' 404
Test-NubeEndpoint '/.well-known/webfinger' 404
Write-Output "Pruebas correctas. Abre $base/ con Tailscale conectado."
