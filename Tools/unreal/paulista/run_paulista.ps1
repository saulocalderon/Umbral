# 1brau - Av. Paulista no Unreal Engine 5.8 (Windows, PowerShell 5.1+).
#
# Prepara a pasta de trabalho (fora do repositorio), instala o dispatcher em
# <projeto>\Content\Python\init_unreal.py, cria a flag (v3.flag ou v4.flag) e abre o editor.
# O editor roda o script sozinho ao abrir e continua aberto no nivel no fim.
#
# Exemplos (a partir da raiz do repositorio):
#   .\Tools\unreal\paulista\run_paulista.ps1 -Version v3
#   .\Tools\unreal\paulista\run_paulista.ps1 -Version v4 -DataDir D:\dados-paulista
#   .\Tools\unreal\paulista\run_paulista.ps1 -Version v4 -Mode safe      # sem Lumen
# Caminhos diferentes:
#   .\Tools\unreal\paulista\run_paulista.ps1 -Project C:\Dev\Umbral\Umbral.uproject `
#       -Engine "C:\Program Files\Epic Games\UE_5.8" -WorkDir C:\Dev\masp-teste
#
# O script nao altera o Umbral.uproject. Ligue antes, no editor, os plugins
# "Python Editor Script Plugin" e "Editor Scripting Utilities" (a mudanca fica local).
# A v4 ainda NAO foi testada no Unreal (o computador de teste ficou offline durante a execucao).

param(
  [ValidateSet('v3', 'v4')]
  [string]$Version = 'v4',
  [ValidateSet('full', 'safe')]
  [string]$Mode = 'full',
  [string]$Project = '',
  [string]$Engine = 'C:\Program Files\Epic Games\UE_5.8',
  [string]$WorkDir = '',
  [string]$DataDir = '',
  [int]$TimeoutMin = 60,
  [switch]$Install
)

$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$repo = (Resolve-Path (Join-Path $here '..\..\..')).Path
if (-not $Project) { $Project = Join-Path $repo 'Umbral.uproject' }
if (-not (Test-Path $Project)) { throw "Projeto nao encontrado: $Project (use -Project)" }
$projDir = Split-Path -Parent (Resolve-Path $Project).Path
if (-not $WorkDir) {
  if ($env:UMBRAL_MASP_DIR) { $WorkDir = $env:UMBRAL_MASP_DIR }
  else { $WorkDir = Join-Path (Split-Path -Parent $projDir) 'masp-teste' }
}
New-Item -ItemType Directory -Force $WorkDir | Out-Null
$WorkDir = (Resolve-Path $WorkDir).Path
if (-not $DataDir) { $DataDir = $WorkDir }

# 1. copia os scripts do editor para a pasta de trabalho
foreach ($f in @('v3_build.py', 'v4_build.py')) {
  Copy-Item (Join-Path $here $f) (Join-Path $WorkDir $f) -Force
}

# 2. copia os dados gerados (fora do Git) para a pasta de trabalho
$scene = Join-Path $DataDir ("out\" + $Version + "_scene.json")
if ($Version -eq 'v3') { $scene = Join-Path $DataDir 'paulista_scene.json' }
if (Test-Path $scene) { Copy-Item $scene (Join-Path $WorkDir ($Version + '_scene.json')) -Force }
else { "AVISO: nao achei $scene. Gere antes com prep_v4.py (v4) ou prep_paulista.py (v3)." }
# referencial do MASP detalhado (scene.json gerado por Tools/unreal/masp-teste/prep_scene.py), se estiver na pasta de dados
$maspScene = Join-Path $DataDir 'scene.json'
if ((Test-Path $maspScene) -and ([IO.Path]::GetFullPath($maspScene) -ne [IO.Path]::GetFullPath((Join-Path $WorkDir 'scene.json')))) { Copy-Item $maspScene (Join-Path $WorkDir 'scene.json') -Force }
if ($Version -eq 'v4') {
  $glbSrc = Join-Path $DataDir 'out\glb'
  if (Test-Path $glbSrc) {
    New-Item -ItemType Directory -Force (Join-Path $WorkDir 'v4glb') | Out-Null
    Copy-Item (Join-Path $glbSrc '*.glb') (Join-Path $WorkDir 'v4glb') -Force
    "malhas glb copiadas: " + (Get-ChildItem (Join-Path $WorkDir 'v4glb') -Filter *.glb).Count
  } else { "AVISO: nao achei $glbSrc (rode prep_v4.py e trees_v4.py)." }
}

# 3. instala o dispatcher em Content\Python (pasta local, fora do Git)
$pyDir = Join-Path $projDir 'Content\Python'
New-Item -ItemType Directory -Force $pyDir | Out-Null
$dst = Join-Path $pyDir 'init_unreal.py'
$src = Join-Path $here 'init_unreal.py'
if ((Test-Path $dst) -and ((Get-FileHash $dst).Hash -ne (Get-FileHash $src).Hash)) {
  $bak = "$dst.bak-" + (Get-Date -Format yyyyMMdd_HHmmss)
  Copy-Item $dst $bak
  "init_unreal.py existente guardado em $bak"
}
Copy-Item $src $dst -Force
Set-Content -Path (Join-Path $pyDir 'umbral_masp_dir.txt') -Value $WorkDir -Encoding ascii
"dispatcher instalado: $dst"
"pasta de trabalho:    $WorkDir"

$uproj = [IO.File]::ReadAllText($Project)
foreach ($pl in @('PythonScriptPlugin', 'EditorScriptingUtilities')) {
  if ($uproj -notmatch ('"Name"\s*:\s*"' + $pl + '"')) {
    "AVISO: plugin $pl nao esta no Umbral.uproject. Ligue-o no editor (Edit > Plugins). Nao commite essa mudanca."
  }
}
if ($Install) { exit 0 }

# 4. vigia em segundo plano: fecha o editor, reabre com a flag, espera terminar e tenta modo seguro se travar
$env:UMBRAL_MASP_DIR = $WorkDir
$env:UMBRAL_PAULISTA_VERSION = $Version
$env:UMBRAL_PAULISTA_MODE = $Mode
$env:UMBRAL_PAULISTA_PROJECT = (Resolve-Path $Project).Path
$env:UMBRAL_PAULISTA_ENGINE = $Engine
$env:UMBRAL_PAULISTA_TIMEOUT = "$TimeoutMin"
Start-Process -FilePath powershell.exe -WindowStyle Hidden -ArgumentList @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', (Join-Path $here 'watchdog_paulista.ps1'))
"vigia iniciado " + (Get-Date) + " (log: " + (Join-Path $WorkDir ($Version + '_watchdog.log')) + ")"
