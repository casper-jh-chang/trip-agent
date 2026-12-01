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

# 确认可以运行
./bin/trip --help
```

`./bin/trip` 默认使用 `python3`。用了虚拟环境、但没有激活时，可以指定解释器：`export TRIP_PYTHON=/path/to/.venv/bin/python`。

---
[目录](./README.md) · [接入你的 agent](./02-connect-your-agent.md) →
