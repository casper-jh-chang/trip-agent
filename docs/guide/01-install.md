# 01 · 安装与排错

**一般用不到这一页。** 正常情况下，用户把仓库链接交给 AI，AI 运行一条命令就装好了：

| 电脑 | 命令 |
|---|---|
| macOS / Linux | `./bin/setup` |
| Windows（PowerShell 或 cmd） | `bin\setup.cmd` |

这一页给两种情况用：一键安装报错了，或者你想手动一步步装。不想在电脑上装地图依赖，也可以用 Docker，见 [11 · 用 Docker 运行](./11-docker.md)。

## 1.0 一键安装做了什么

1. 找 Python 3.10 以上（优先 3.12）。没有的话：Mac 用 Homebrew 装；Windows 用 winget 自动装（已预先同意协议，不会停下来等按键），没有 winget 就从 python.org 下载安装包静默安装。装完在同一个窗口里刷新 PATH，不用关掉重开。
2. 在仓库里建 `.venv` 虚拟环境。已经有了就跳过。
3. 装 Python 依赖。PyPI 官方源 4 秒内连不上，就自动改用清华镜像；官方源装失败也会用镜像重试一次。
4. 装网页验收工具（可选）：没有 Node.js 时，Mac 用 Homebrew、Windows 用 winget 安装；然后只装 Playwright 的程序包，**不下载浏览器**，验收直接用电脑上的 Edge（Windows 自带）或 Chrome。都没有时才下载 Playwright 自带的 Chromium（约 150 MB）。npm 官方源慢就用 npmmirror。
5. 运行 `trip doctor`，最后一行是"装好了"就能用了。

可以重复运行，装过的步骤会跳过。选项：`--dev`（Windows 用 `-Dev`）同时装测试工具；`--no-qa`（`-NoQa`）跳过网页验收工具。想指定镜像，设 `TRIP_PIP_INDEX` 或 `TRIP_NPM_REGISTRY`。

### 一键安装报错时

| 报错 | 怎么办 |
|---|---|
| `这台 Mac 没有 Python 3.10+` | 到 [python.org](https://www.python.org/downloads/macos/) 下载 3.12 安装包装好，或者先装 [Homebrew](https://brew.sh)，再运行一次 `./bin/setup` |
| `自动安装 Python 没成功`（Windows） | 到 [python.org](https://www.python.org/downloads/windows/) 下载 3.12，安装时勾选"Add python.exe to PATH"，再运行一次 `bin\setup.cmd` |
| `建虚拟环境失败`（Linux） | 先装 `python3-venv`（比如 `sudo apt install python3-venv`） |
| `Python 库装不上` | 看上面几行的具体报错，对照下面 macOS / Windows 常见问题表。最常见的是 Python 太新、没有现成的安装包：装 3.12 后删掉 `.venv` 再运行一次 |
| `验收工具没装上` / `没有 Node.js，跳过` | 只影响网页自动验收（`trip qa`），地图和网页照样能做。想补上就装 Node.js 后再运行一次 |
| Windows 提示"禁止运行脚本" | 用 `bin\setup.cmd`，不要直接运行 `setup.ps1`：`.cmd` 会临时放行，不用改系统设置 |

下面是手动安装的步骤，一键安装的每一步都和它对应。

## 1.1 要装什么

| 软件 | 版本 | 用途 | 必须吗 |
|---|---|---|---|
| Git | 任意 | 下载仓库 | 必须 |
| Python | 3.10 以上，推荐 3.12 | 地图、路线、网页构建（`tripkit`） | 必须 |
| Node.js | 18 以上，推荐 22 LTS | 网页自动验收（`trip qa`，基于 Playwright） | 可选，但强烈建议 |
| 一个 coding agent | 任意 | 见 [02 · 接入你的 agent](./02-connect-your-agent.md) | 必须 |
| 调研用的浏览器 | 三选一 | 见 [03 · 配置浏览器](./03-browser.md)，推荐 Ego Lite | 调研阶段要用 |

装完之后的样子：仓库根目录下有一个 `.venv` 文件夹（Python 虚拟环境），`trip doctor` 除了"research browser"和"network"两行以外全是 PASS。

---

## 1.2 macOS

以下命令都在"终端"（Terminal）里运行。

### 第 1 步：装前置软件
推荐用 [Homebrew](https://brew.sh)。还没装的话，先按官网首页那一行命令装好。

```bash
brew install git python@3.12 node
```

检查版本：
```bash
git --version          # 任意版本
python3.12 --version   # Python 3.12.x
node --version         # v18 以上
```

> 不想用 Homebrew：Python 可以从 [python.org](https://www.python.org/downloads/macos/) 下载安装包，Node.js 从 [nodejs.org](https://nodejs.org) 下载 LTS 版。macOS 自带的 `python3` 有时是 3.9，版本不够，要另装。

### 第 2 步：下载仓库
放在一个路径里**没有空格和中文**的地方，比如 `~/code`：
```bash
mkdir -p ~/code && cd ~/code
git clone https://github.com/casper-jh-chang/trip-agent.git
cd trip-agent
```

### 第 3 步：建虚拟环境并安装 Python 依赖
```bash
python3.12 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -e ".[test]"
```
- 虚拟环境建在仓库根目录的 `.venv` 里，`./bin/trip` 会自动用它，**不需要激活**。
- 想在任何目录直接敲 `trip`：运行 `source .venv/bin/activate` 激活后再用。
- 第一次安装要下载地图相关的库（osmnx、geopandas 等），视网速需要 1–5 分钟。

### 第 4 步：安装网页验收工具（可选）
```bash
cd tripkit/qa
npm i
cd ../..
```
电脑上有 Chrome 就够了，`trip qa` 会直接用它。没有 Chrome 时，再在 `tripkit/qa` 里运行 `npx playwright install chromium`。

### 第 5 步：检查环境
```bash
./bin/trip doctor --online
```
看最后一行：`doctor: 0 fail, ...` 就说明能用了。每一行的含义和修复方法见下面 [1.4 节](#14-检查装好了没有)。

### 第 6 步：跑一遍自动测试（可选，约 30 秒）
```bash
.venv/bin/python -m pytest
```
全部通过即可。

### macOS 常见问题

| 现象 | 原因和解决办法 |
|---|---|
| `zsh: permission denied: ./bin/trip` | 下载方式丢了可执行权限。运行 `chmod +x bin/trip bin/install-skills` |
| `xcrun: error: invalid active developer path` | 系统更新后命令行工具丢了。运行 `xcode-select --install` |
| `python3.12: command not found` | Homebrew 没装好 Python，或者没进 PATH。运行 `brew install python@3.12`，然后重开终端 |
| `doctor` 显示 python 是 3.9 | `.venv` 是用系统自带的旧 Python 建的。删掉重建：`rm -rf .venv && python3.12 -m venv .venv && .venv/bin/pip install -e ".[test]"` |
| `pip install` 编译 pyproj / shapely 失败 | 用的 Python 太新，还没有现成的安装包。换 3.12 重建 `.venv` |
| `npx playwright install` 很慢或失败 | 网络问题。可以换个时间重试；沙箱环境见下面的 [1.5 节](#15-在沙箱里运行) |

---

## 1.3 Windows

以下命令都在 **PowerShell** 里运行（开始菜单搜索"PowerShell"或"终端"）。Windows 10 和 11 都可以。

### 第 1 步：装前置软件
Windows 10 / 11 自带 `winget`。逐行运行：
```powershell
winget install --id Git.Git -e
winget install --id Python.Python.3.12 -e
winget install --id OpenJS.NodeJS.LTS -e
```
**装完关掉 PowerShell，重新打开一个**（新装的软件要在新窗口里才找得到）。然后检查：
```powershell
git --version
py -3.12 --version     # Python 3.12.x
node --version         # v18 以上
```

> 不用 winget：分别从 [git-scm.com](https://git-scm.com/download/win)、[python.org](https://www.python.org/downloads/windows/)、[nodejs.org](https://nodejs.org) 下载安装包。装 Python 时**勾选"Add python.exe to PATH"**。

**关掉 Windows 自带的假 Python**：Windows 有个"应用执行别名"，敲 `python` 会打开微软商店而不是真的 Python。打开"设置 → 应用 → 高级应用设置 → 应用执行别名"，把 `python.exe` 和 `python3.exe` 两项关掉。（用 `py` 命令不受影响。）

### 第 2 步：下载仓库
放在路径里**没有空格和中文**的地方，比如 `C:\code`。不要放在"桌面""文档"这类可能带中文或被 OneDrive 同步的文件夹里。
```powershell
mkdir C:\code -Force; cd C:\code
git clone https://github.com/casper-jh-chang/trip-agent.git
cd trip-agent
```

### 第 3 步：建虚拟环境并安装 Python 依赖
```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install -e ".[test]"
```
- 虚拟环境建在仓库根目录的 `.venv` 里，`bin\trip.cmd` 会自动用它，**不需要激活**。
- 想在任何目录直接敲 `trip`：先激活 `.venv\Scripts\Activate.ps1`。如果提示"禁止运行脚本"，先运行一次 `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`，回答 `Y`。
- 第一次安装要下载地图相关的库，视网速需要 1–5 分钟。

### 第 4 步：安装网页验收工具（可选）
```powershell
cd tripkit\qa
npm i
cd ..\..
```
`trip qa` 会直接用 Windows 自带的 Edge，不用另外下载浏览器。

### 第 5 步：检查环境
```powershell
bin\trip.cmd doctor --online
```
看最后一行：`doctor: 0 fail, ...` 就说明能用了。每一行的含义见下面 [1.4 节](#14-检查装好了没有)。

### 第 6 步：跑一遍自动测试（可选，约 30 秒）
```powershell
.venv\Scripts\python -m pytest
```
全部通过即可。

### 在 Windows 上怎么运行 `trip`
文档和 skill 里写的都是 `./bin/trip <命令>`（macOS / Linux 的写法）。在 Windows 上换成下面任意一种，效果完全一样：

| 写法 | 什么时候用 |
|---|---|
| `bin\trip.cmd <命令>` | **推荐**。PowerShell 和 cmd 都能用，不用激活虚拟环境 |
| `trip <命令>` | 已经激活 `.venv` 时 |
| `.venv\Scripts\python -m tripkit <命令>` | 上面两种都不方便时 |
| `./bin/trip <命令>` | 在 Git Bash 里 |

路径用 `\` 或 `/` 都可以，比如 `bin\trip.cmd validate trips\xiamen-ds`。

**告诉你的 agent**：开场白里加一句"我在 Windows PowerShell 下，文档里的 `./bin/trip` 一律改用 `bin\trip.cmd`"。`AGENTS.md` 里也写了这条，但明说一句更稳。

**不需要**设置 `PYTHONUTF8`、`chcp 65001` 或 `MPLCONFIGDIR`：`trip` 读写文件一律用 UTF-8，输出也固定是 UTF-8，matplotlib 缓存目录会自动设到仓库的 `.cache\mpl`。

### Windows 常见问题

| 现象 | 原因和解决办法 |
|---|---|
| `py : 无法将"py"项识别为 cmdlet……` | Python 没装好，或者装完没重开 PowerShell。重开窗口；还不行就重装 Python 并勾选"Add to PATH" |
| 敲 `python` 打开了微软商店 | 应用执行别名没关，见第 1 步 |
| `无法加载文件 ……Activate.ps1，因为在此系统上禁止运行脚本` | 运行 `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`。或者不激活，直接用 `bin\trip.cmd` |
| `.\bin\trip` 运行不了或弹出"选择打开方式" | `bin\trip`（没有扩展名的那个）是给 macOS / Linux 和 Git Bash 用的。PowerShell 里要写 `bin\trip.cmd` |
| Git Bash 里 `./bin/trip` 报 `$'\r': command not found` | 文件被转成了 Windows 换行。仓库的 `.gitattributes` 已经固定了换行；老的克隆先 `git pull`，再运行 `Remove-Item bin\trip; git checkout -- bin/trip` 重新检出这个文件 |
| `pip install` 报 `Microsoft Visual C++ 14.0 is required` | 用的 Python 太新（比如刚出的版本），依赖还没有现成的安装包，只能现编译。换 3.12 重建 `.venv`：`Remove-Item -Recurse .venv; py -3.12 -m venv .venv` |
| `doctor` 里 `browser QA` 是 WARN | 没装 Node.js 或 Playwright，按第 4 步装。只影响 `trip qa` |
| `npx playwright install` 卡住或报证书错误 | 公司网络或代理拦截。换个网络重试，或设 `$env:HTTPS_PROXY` 后再装 |
| 路径里有中文时报错或乱码 | 把仓库移到 `C:\code\trip-agent` 这类纯英文路径 |
| 输出的中文是乱码 | 用 Windows Terminal（Windows 11 默认）。老的 PowerShell 窗口可能字体不支持中文，但文件内容不受影响 |

---

## 1.4 检查装好了没有

`trip doctor` 逐项给出 PASS / WARN / FAIL：

| 项目 | PASS 的意思 | 不是 PASS 时 |
|---|---|---|
| python | 版本 ≥ 3.10 | 换新版 Python 重建 `.venv` |
| interpreter choice | 找到了仓库里的 `.venv`（或设了 `TRIP_PYTHON`） | 按第 3 步建 `.venv` |
| python packages | 地图依赖都装好了 | 按第 3 步装依赖。**FAIL 时不能构建** |
| matplotlib cache | 缓存目录可写 | 检查仓库目录有没有写权限 |
| browser QA (trip qa) | Node.js、Playwright、Chromium 都在 | 按第 4 步装。只影响网页验收 |
| research browser | 找到 Ego Lite 的 `ego-browser` 命令 | 见 [03 · 配置浏览器](./03-browser.md)。用别的浏览器方案时可以忽略 |
| OpenStreetMap Overpass / Nominatim（`--online` 时） | 地图数据和地理编码服务连得上 | 检查网络或代理。连不上时 `trip map fetch` 和 `trip geocode` 会失败 |

只要没有 FAIL，就可以开始了。

`trip` 按这个顺序选 Python：环境变量 `TRIP_PYTHON` → 仓库里的 `.venv` → 系统的 Python（macOS / Linux 是 `python3`，Windows 是 `py -3`，再不行是 `python`）。`trip --help` 最后一行会显示当前用的是哪个解释器。

## 1.5 在沙箱里运行
只允许写项目目录时（某些 agent 的沙箱），把缓存指到项目里再安装 Playwright。

macOS / Linux：
```bash
cd tripkit/qa
npm_config_cache=$PWD/../../.npm-cache npm i
PLAYWRIGHT_BROWSERS_PATH=$PWD/../../.pw-browsers npx playwright install chromium
cd ../..
```
Windows PowerShell：
```powershell
$env:npm_config_cache = "$PWD\.npm-cache"; $env:PLAYWRIGHT_BROWSERS_PATH = "$PWD\.pw-browsers"
cd tripkit\qa; npm i; npx playwright install chromium; cd ..\..
```

## 1.6 跑测试
测试完全离线，用的是两份真实行程：厦门黄金样例（`examples/xiamen-2026/trip`）和济南测试样本（`tests/fixtures/jinan-2026`）。改代码前后都建议跑。每次推送到 GitHub 时，CI 会在 Linux 和 Windows 上各跑一遍。

---
[目录](./README.md) · [接入你的 agent](./02-connect-your-agent.md) →
