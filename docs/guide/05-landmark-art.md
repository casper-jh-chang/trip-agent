# 05 · 景点模型图的四种做法

只给标志性建筑和景点做模型，餐厅、酒吧、酒店不做。风格统一由两样东西保证：`skills/trip-art/assets/style_prompt.txt`（统一画风提示词）和 `style_master/`（风格母版图）。

| 方式 | 怎么做 | 需要什么 |
|---|---|---|
| `api` | 调用图像生成 API（例如 OpenAI 的 gpt-image-1，支持透明背景），附上风格母版，全自动批量生成 | 你自己的 API key，放在本地环境变量或 `.env` 里（不进 git） |
| `browser` | agent 用浏览器操作你已登录的 ChatGPT 网页：每张图开新对话，上传母版，粘贴 prompt，下载结果 | 已登录的 ChatGPT 账号 |
| `manual` | 你自己生成。流程：`trip art prompts` 导出 prompt → 你生成图片放进一个文件夹 → `trip art ingest trips/<slug> <文件夹>` 按文件名自动对应 | 任何图像工具 |
| `svg` | 程序画的等轴测 SVG，作为兜底 | 无 |

生成之后：
```bash
./bin/trip art post    trips/<slug>   # 按透明区域裁边、清除透明像素的颜色（避免出现暗色光晕）、转成 960px 宽的 webp
./bin/trip art qc      trips/<slug>   # 检查透明通道、四周是否干净、浅色底上有没有暗边
./bin/trip art gallery trips/<slug>   # 生成 art/review.html，可切换三种背景来审核
```

---
← [第一次规划：完整走一遍](./04-first-trip.md) · [目录](./README.md) · [构建、预览与验收](./06-build-and-verify.md) →
