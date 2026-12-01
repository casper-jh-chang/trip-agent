# 08 · 修改行程与断点续跑

- **改行程**：直接告诉 agent，比如"我不喜欢铁路公园""第三天想加一家咖啡馆""没有网课了"。agent 会：
  1. 先更新 `preferences.json`（比如加进 `exclude`）；
  2. 生成新版本，并写进 `CHANGELOG.md`；
  3. 列出受影响的部分，只重建这些天（`trip map render --days 1,5`）；
  4. 重新跑 `trip validate` 和 `trip qa`。
- **断点续跑**：任何时候换会话或换 agent，都先运行 `./bin/trip state trips/<slug>`，看当前阶段和待确认事项，再让 agent 接着做。
- **和样例对比**：`./bin/trip compare trips/<slug>` 会按阶段打分，告诉你差距出在哪一步。跨 agent 测试的方法见 [`docs/design/TESTING.md`](../design/TESTING.md)。

---
← [部署上线](./07-deploy.md) · [目录](./README.md) · [只用命令行构建 · 命令速查](./09-cli-only.md) →
