# 01 · 安装

### 3.1 要求
| 依赖 | 版本 | 用途 |
|---|---|---|
| Python | 3.10+ | 地图、路线、网页构建（`tripkit`） |
| Node.js | 18+（可选） | 网页自动验收（Playwright） |
| 一个 coding agent | 任意 | 见 [02 · 接入你的 agent](./02-connect-your-agent.md) |
| 浏览器方案 | 三选一 | 调研时要用，见 [03 · 配置浏览器](./03-browser.md)；推荐 Ego Lite |

### 3.2 步骤
```bash
git clone https://github.com/casper-jh-chang/trip-agent.git
cd trip-agent

# Python 依赖（推荐放进虚拟环境）
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 可选：网页自动验收
npm i -D playwright && npx playwright install chromium

# 一次性检查环境：Python、依赖、Playwright、浏览器、网络
./bin/trip doctor --online
```

`./bin/trip` 按这个顺序选 Python：环境变量 `TRIP_PYTHON` → 仓库里的 `.venv` → 系统的 `python3`。所以按上面的步骤把虚拟环境建在仓库根目录的 `.venv`，不激活也能直接用；`./bin/trip --help` 最后一行会显示当前用的是哪个解释器。

在沙箱里运行（只允许写项目目录）时，把缓存指到项目里再安装 Playwright：
```bash
npm_config_cache=$PWD/.npm-cache npm i
PLAYWRIGHT_BROWSERS_PATH=$PWD/.pw-browsers npx playwright install chromium
```

### 3.3 跑测试（可选，改代码前后都建议跑）
```bash
pip install -e ".[test]"      # 装上测试依赖，同时得到一个全局的 trip 命令
pytest                        # 完全离线，几秒钟跑完
```
测试用的是两份真实行程：厦门黄金样例（`examples/xiamen-2026/trip`）和济南测试样本（`tests/fixtures/jinan-2026`）。每次推送到 GitHub 时，CI 也会自动跑一遍。

---
[目录](./README.md) · [接入你的 agent](./02-connect-your-agent.md) →
