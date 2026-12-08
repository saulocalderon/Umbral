# 1brau - vigia da Av. Paulista (Unreal Engine 5.8, PowerShell 5.1+).
# Fecha o editor, reabre com a flag (v3.flag ou v4.flag), espera terminar e, se o editor cair,
# tenta de novo em modo seguro (sem Lumen). E iniciado em segundo plano pelo run_paulista.ps1.
# Parametros vem de variaveis de ambiente:
#   UMBRAL_MASP_DIR (pasta de trabalho), UMBRAL_PAULISTA_VERSION (v3|v4), UMBRAL_PAULISTA_MODE (full|safe),
#   UMBRAL_PAULISTA_PROJECT, UMBRAL_PAULISTA_ENGINE, UMBRAL_PAULISTA_TIMEOUT (minutos).

$base = $env:UMBRAL_MASP_DIR
$ver = if ($env:UMBRAL_PAULISTA_VERSION) { $env:UMBRAL_PAULISTA_VERSION } else { 'v4' }
$first = if ($env:UMBRAL_PAULISTA_MODE) { $env:UMBRAL_PAULISTA_MODE } else { 'full' }
$proj = $env:UMBRAL_PAULISTA_PROJECT
$engine = if ($env:UMBRAL_PAULISTA_ENGINE) { $env:UMBRAL_PAULISTA_ENGINE } else { 'C:\Program Files\Epic Games\UE_5.8' }
$timeoutMin = if ($env:UMBRAL_PAULISTA_TIMEOUT) { [int]$env:UMBRAL_PAULISTA_TIMEOUT } else { 60 }
$ue = Join-Path $engine 'Engine\Binaries\Win64\UnrealEditor.exe'
$wlog = Join-Path $base ($ver + '_watchdog.log')
function L($m) { Add-Content $wlog ("{0} {1}" -f (Get-Date -Format HH:mm:ss), $m) }
$stamp = Get-Date -Format yyyyMMdd_HHmmss
$out = Join-Path $base ($ver + 'out_' + $stamp)
New-Item -ItemType Directory -Force $out | Out-Null
Set-Content (Join-Path $base ($ver + '_out.txt')) $out -Encoding ascii
L "inicio, saida $out"

# fecha o editor (pede para fechar; se nao fechar em 90 s, encerra o processo)
foreach ($p in (Get-Process UnrealEditor -ErrorAction SilentlyContinue)) { [void]$p.CloseMainWindow() }
$t = 0
while ((Get-Process UnrealEditor -ErrorAction SilentlyContinue) -and $t -lt 90) { Start-Sleep 3; $t += 3 }
if (Get-Process UnrealEditor -ErrorAction SilentlyContinue) { L 'editor nao fechou sozinho; encerrando'; Stop-Process -Name UnrealEditor -Force; Start-Sleep 5 }

$modes = if ($first -eq 'safe') { @('safe') } else { @('full', 'safe') }
foreach ($mode in $modes) {
  Set-Content (Join-Path $base ($ver + '.flag')) $mode -Encoding ascii
  $p = Start-Process -FilePath $ue -ArgumentList ('"' + $proj + '"') -PassThru
  L "editor iniciado, modo $mode, pid $($p.Id)"
  $t = 0; $done = $false
  while ($t -lt ($timeoutMin * 60)) {
    Start-Sleep 10; $t += 10
    if (Test-Path (Join-Path $out 'done.txt')) { $done = $true; break }
    if ($p.HasExited) { break }
  }
  if ($done) { L "concluido em $t s"; break }
  if ($p.HasExited) {
    L "editor encerrou sem concluir apos $t s (crash?)"
    $out = Join-Path $base ($ver + 'out_' + $stamp + '_' + $mode)
    New-Item -ItemType Directory -Force $out | Out-Null
    Set-Content (Join-Path $base ($ver + '_out.txt')) $out -Encoding ascii
    continue
  }
  L ("timeout de " + $timeoutMin + " min"); break
}
if (-not (Get-Process UnrealEditor -ErrorAction SilentlyContinue)) { Start-Process -FilePath $ue -ArgumentList ('"' + $proj + '"'); L 'editor reaberto (sem nivel garantido)' }
L 'fim do vigia'
