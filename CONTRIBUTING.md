# 参与贡献

欢迎提 Issue 和 PR。这个项目的规则都来自真实行程里用户的纠正，所以最有价值的贡献是：**一次真实行程里发现的问题，加上它变成规则和检查的样子。**

## 开始之前

```bash
python3 -m venv .venv && .venv/bin/pip install -e ".[test]"
./bin/trip doctor
pytest
```

`pytest` 完全离线，几秒钟跑完。每次推送到 GitHub，CI 会在 Python 3.10 和 3.12 上再跑一遍，并构建 Docker 镜像。

## 改规则

1. 写清楚当时的场景：哪次行程、agent 做了什么、用户怎么纠正的。
2. 写进 `docs/RULES.md`，编号接着对应分组往下排（D 数据、P 偏好、H 住宿、T 行程、V 网页、A 插画、C 协作）。
3. 写进对应的 `skills/<name>/SKILL.md`，让 agent 在做事的时候就照着做。
4. 能机械检查的，加进 `trip validate`（`tripkit/validate.py` 或 `tripkit/candidates.py`），警告前带规则号，并补一个测试。

## 改代码

- **先写测试**。测试文件开头写明它防的是哪次真实踩坑。测试要离线：联网的部分（地图下载、地理编码、天气）用替身代替。
- 改数据格式时，同步更新 `schemas/`、`examples/xiamen-2026/trip/` 和 `tests/fixtures/`。
- 改网页模板 `tripkit/templates/page.tpl.html` 算公共资产变更（R-C6）：单独提交，写清改了哪个行为、影响哪些地方，并附上全尺寸 `trip qa` 结果（济南和厦门都跑）。

## 提交说明

- 一批改动一个提交，说明里写"需求编号或规则号 + 行为变化"，以及验证了什么、在什么条件下、哪些没验证。
- 不要提交 `trips/` 里的个人行程（已被 gitignore），也不要提交任何 API key。

## 负责任地使用

不接受绕过登录、验证码或风控的代码，也不接受替用户点赞、评论、发帖、下单的功能。
