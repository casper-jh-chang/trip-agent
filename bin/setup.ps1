# One-command setup for Windows: bin\setup.cmd   (it runs this file; macOS / Linux: ./bin/setup)
# Installs everything trip-agent needs and checks it. Safe to re-run: finished steps are skipped.
# Never waits for a key press: winget runs with the agreements pre-accepted, and PATH is refreshed in this
# window, so nobody has to close and reopen PowerShell.
#   -Dev     also install the test tools (pytest)
#   -NoQa    skip the web-check tools (Node.js + Playwright)
# Mirrors: when PyPI / npm are slow or unreachable (e.g. in mainland China) it switches to a domestic mirror.
# Override with $env:TRIP_PIP_INDEX / $env:TRIP_NPM_REGISTRY.
param([switch]$Dev, [switch]$NoQa)
$ErrorActionPreference = 'Continue'
$ProgressPreference = 'SilentlyContinue'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$OutputEncoding = [Text.Encoding]::UTF8
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
$T0 = Get-Date
$Tuna = 'https://pypi.tuna.tsinghua.edu.cn/simple'

function Step($n, $text) { Write-Host ""; Write-Host "[$n/5] $text" }
function Fail($text) { Write-Host ""; Write-Host "安装没有完成：$text"; exit 1 }
function Fast($url) {
  try { Invoke-WebRequest -Uri $url -Method Head -TimeoutSec 4 -UseBasicParsing | Out-Null; return $true } catch { return $false }
}
function Refresh-Path {
  $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
}
function Ok-Py($exe, [string[]]$pre = @()) {
  try { & $exe @pre -c 'import sys; sys.exit(sys.version_info < (3, 10))' 2>$null | Out-Null; return $LASTEXITCODE -eq 0 } catch { return $false }
}
function Winget-Install($id) {
  if (-not (Get-Command winget -ErrorAction SilentlyContinue)) { return $false }
  winget install --id $id -e --silent --scope user --accept-package-agreements --accept-source-agreements --disable-interactivity | Out-Host
  if ($LASTEXITCODE -ne 0) {
    # some packages have no per-user installer
    winget install --id $id -e --silent --accept-package-agreements --accept-source-agreements --disable-interactivity | Out-Host
  }
  Refresh-Path
  return $true
}

Step 1 '找 Python（需要 3.10 以上）'
$Py = $null; $PyPre = @()
if (Get-Command py -ErrorAction SilentlyContinue) {
  foreach ($v in '3.12', '3.13', '3.11', '3.10', '3.14') { if (Ok-Py 'py' @("-$v")) { $Py = 'py'; $PyPre = @("-$v"); break } }
}
if (-not $Py) {
  # `python` may be the Microsoft Store stub, which exists but cannot run: Ok-Py filters it out
  foreach ($c in 'python', 'python3') { $cmd = Get-Command $c -ErrorAction SilentlyContinue; if ($cmd -and (Ok-Py $cmd.Source)) { $Py = $cmd.Source; break } }
}
if (-not $Py) {
  $local = Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312\python.exe'
  Write-Host '没找到合适的 Python，自动安装 Python 3.12（不用点任何按钮）……'
  if (-not (Winget-Install 'Python.Python.3.12')) {
    $inst = Join-Path $env:TEMP 'python-3.12-installer.exe'
    $urls = @('https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe', 'https://registry.npmmirror.com/-/binary/python/3.12.10/python-3.12.10-amd64.exe')
    foreach ($u in $urls) { try { Invoke-WebRequest -Uri $u -OutFile $inst -UseBasicParsing -TimeoutSec 600; break } catch { } }
    if (Test-Path $inst) { Start-Process -Wait $inst -ArgumentList '/quiet', 'InstallAllUsers=0', 'PrependPath=1', 'Include_test=0'; Refresh-Path }
  }
  if (Test-Path $local) { $Py = $local }
  elseif (Get-Command py -ErrorAction SilentlyContinue) { $Py = 'py'; $PyPre = @('-3.12') }
  if (-not $Py -or -not (Ok-Py $Py $PyPre)) {
    Fail '自动安装 Python 没成功。到 https://www.python.org/downloads/windows/ 下载 3.12，安装时勾选 Add python.exe to PATH，然后再运行一次 bin\setup.cmd'
  }
}
Write-Host ("用 " + ($Py + ' ' + ($PyPre -join ' ')).Trim() + "（" + (& $Py @PyPre -V 2>&1) + "）")

Step 2 '建虚拟环境 .venv'
$VPy = Join-Path $Root '.venv\Scripts\python.exe'
if ((Test-Path $VPy) -and (Ok-Py $VPy)) {
  Write-Host '已经有了，跳过'
} else {
  if (Test-Path .venv) { Remove-Item -Recurse -Force .venv }
  & $Py @PyPre -m venv .venv
  if ($LASTEXITCODE -ne 0 -or -not (Test-Path $VPy)) { Fail '建虚拟环境失败，把上面的报错发给 AI' }
}

Step 3 '装地图和网页需要的 Python 库（第一次约 1–5 分钟）'
$Index = $env:TRIP_PIP_INDEX
if (-not $Index -and -not (Fast 'https://pypi.org/simple/pip/')) { $Index = $Tuna; Write-Host '官方源太慢，改用清华镜像' }
$Target = if ($Dev) { '.[test]' } else { '.' }
function Pip-Install($idx) {
  $a = @('-m', 'pip', 'install', '-q', '--disable-pip-version-check')
  if ($idx) { $a += @('-i', $idx) }
  & $VPy @a -e $Target
  return $LASTEXITCODE -eq 0
}
if (-not (Pip-Install $Index)) {
  if (-not $Index) {
    Write-Host '官方源安装失败，改用清华镜像重试'
    if (-not (Pip-Install $Tuna)) { Fail 'Python 库装不上，把上面的报错发给 AI' }
  } else { Fail 'Python 库装不上，把上面的报错发给 AI' }
}

Step 4 '装网页验收工具（可选）'
if ($NoQa) {
  Write-Host '按 -NoQa 跳过'
} else {
  if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
    Write-Host '没有 Node.js，自动安装……'
    Winget-Install 'OpenJS.NodeJS.LTS' | Out-Null
    $nodeDir = Join-Path $env:ProgramFiles 'nodejs'
    if (-not (Get-Command node -ErrorAction SilentlyContinue) -and (Test-Path (Join-Path $nodeDir 'node.exe'))) { $env:Path = "$nodeDir;$env:Path" }
  }
  if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
    Write-Host '没装上 Node.js，跳过。只影响网页自动验收，地图和网页照样能做'
  } else {
    $Reg = $env:TRIP_NPM_REGISTRY
    if (-not $Reg -and -not (Fast 'https://registry.npmjs.org/playwright')) { $Reg = 'https://registry.npmmirror.com'; Write-Host 'npm 官方源太慢，改用 npmmirror' }
    # The browser itself is not downloaded: trip qa uses Edge (ships with Windows) or Chrome (tripkit/qa/browser.mjs)
    $env:PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD = '1'
    Push-Location tripkit\qa
    $npmArgs = @('ci', '--no-audit', '--no-fund', '--loglevel=error')
    if ($Reg) { $npmArgs += @('--registry', $Reg) }
    & npm.cmd @npmArgs
    $npmOk = $LASTEXITCODE -eq 0
    Remove-Item Env:PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD
    if ($npmOk) {
      $found = & node -e "const {chromium}=require('playwright');import('./browser.mjs').then(m=>console.log(m.findBrowser(chromium)?'yes':'no'))" 2>$null
      if ($found -ne 'yes') {
        Write-Host '电脑上没有 Edge 或 Chrome，下载 Playwright 自带的浏览器（约 150 MB）……'
        if ($Reg) { $env:PLAYWRIGHT_DOWNLOAD_HOST = 'https://cdn.npmmirror.com/binaries/playwright' }
        & npx.cmd playwright install chromium
        if ($LASTEXITCODE -ne 0) { Write-Host '浏览器没装上，只影响网页自动验收' }
      }
    } else {
      Write-Host '验收工具没装上，只影响网页自动验收'
    }
    Pop-Location
  }
}

Step 5 '检查'
& (Join-Path $Root 'bin\trip.cmd') doctor
$code = $LASTEXITCODE
$min = [math]::Ceiling(((Get-Date) - $T0).TotalMinutes)
Write-Host ""
if ($code -eq 0) { Write-Host "装好了（用时约 $min 分钟）。WARN 不影响使用。" }
else { Write-Host "还有 FAIL 项（用时约 $min 分钟），按上面每行的提示处理，或把这段输出发给 AI。" }
exit $code
