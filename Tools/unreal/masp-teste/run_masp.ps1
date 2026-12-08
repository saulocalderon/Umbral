# 1brau - teste visual do MASP no Unreal Engine 5.8 (Windows, PowerShell 5.1+).
#
# Prepara a pasta de trabalho (fora do repositorio), instala o dispatcher em
# <projeto>\Content\Python\init_unreal.py, cria a flag e abre o editor. O editor roda o
# script sozinho ao abrir e continua aberto no nivel L_MASP no fim.
#
# Exemplos (a partir da raiz do repositorio):
#   .\Tools\unreal\masp-teste\run_masp.ps1 -Mode build            # monta o nivel + capturas
#   .\Tools\unreal\masp-teste\run_masp.ps1 -Mode shots            # so as 4 capturas do viewport
#   .\Tools\unreal\masp-teste\run_masp.ps1 -Mode install          # so instala os scripts
# Caminhos diferentes:
#   .\Tools\unreal\masp-teste\run_masp.ps1 -Project C:\Dev\Umbral\Umbral.uproject `
#       -Engine "C:\Program Files\Epic Games\UE_5.8" -WorkDir C:\Dev\masp-teste
#
# O script nao altera o Umbral.uproject. Ligue antes, no editor, os plugins
# "Python Editor Script Plugin" e "Editor Scripting Utilities" (a mudanca fica local).

param(
  [ValidateSet('build', 'shots', 'install')]
  [string]$Mode = 'build',
  [string]$Project = '',
  [string]$Engine = 'C:\Program Files\Epic Games\UE_5.8',
  [string]$WorkDir = '',
  [int]$TimeoutSec = 900,
  [switch]$NoWait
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

# 1. copia os scripts do editor para a pasta de trabalho
foreach ($f in @('build_masp.py', 'shots_masp.py')) {
  Copy-Item (Join-Path $here $f) (Join-Path $WorkDir $f) -Force
}

# 2. instala o dispatcher em Content\Python (pasta local, fora do Git)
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

# 3. avisos
if (-not (Test-Path (Join-Path $WorkDir 'scene.json'))) {
  "AVISO: falta scene.json em $WorkDir. Rode prep_scene.py antes (veja o README)."
}
$uproj = [IO.File]::ReadAllText($Project)
foreach ($pl in @('PythonScriptPlugin', 'EditorScriptingUtilities')) {
  if ($uproj -notmatch ('"Name"\s*:\s*"' + $pl + '"')) {
    "AVISO: plugin $pl nao esta no Umbral.uproject. Ligue-o no editor (Edit > Plugins). Nao commite essa mudanca."
  }
}
if ($Mode -eq 'install') { exit 0 }

# 4. flag + editor
$flag = if ($Mode -eq 'build') { 'RUN_MASP.flag' } else { 'SHOTS_MASP.flag' }
$done = if ($Mode -eq 'build') { Join-Path $WorkDir 'shots\done.txt' } else { Join-Path $WorkDir 'shots_vp\done.txt' }
if (Test-Path $done) {
  # guarda o resultado anterior em vez de apagar
  Move-Item $done (Join-Path (Split-Path -Parent $done) ("done.prev-" + (Get-Date -Format yyyyMMdd_HHmmss) + ".txt")) -Force
}

if (Get-Process UnrealEditor -ErrorAction SilentlyContinue) {
  "O UnrealEditor ja esta aberto. Feche-o e rode de novo (a flag so e lida quando o editor abre)."
  exit 1
}
New-Item -ItemType File -Force (Join-Path $WorkDir $flag) | Out-Null
$ue = Join-Path $Engine 'Engine\Binaries\Win64\UnrealEditor.exe'
if (-not (Test-Path $ue)) { throw "UnrealEditor.exe nao encontrado: $ue (use -Engine)" }
$env:UMBRAL_MASP_DIR = $WorkDir
Start-Process -FilePath $ue -ArgumentList "`"$Project`""
"editor iniciado " + (Get-Date)
if ($NoWait) { exit 0 }

$t = 0
while (-not (Test-Path $done) -and $t -lt $TimeoutSec) { Start-Sleep 10; $t += 10 }
"espera: $t s; terminou=" + (Test-Path $done)
Get-Content (Join-Path $WorkDir 'log.txt') -ErrorAction SilentlyContinue | Select-Object -Last 30
Get-ChildItem $WorkDir -Recurse -Include *.png, done.txt -ErrorAction SilentlyContinue | Select-Object FullName, Length | Format-Table -AutoSize | Out-String -Width 220
