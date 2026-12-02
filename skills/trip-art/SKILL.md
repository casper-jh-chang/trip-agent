---
name: trip-art
description: Use to create the isometric miniature model images of landmarks shown in the page's spot cards — lock a style master, write one prompt per landmark (shared style prompt + scene notes), generate them through an image API, a logged-in ChatGPT web session, manual generation, or the SVG fallback, then QC, review and post-process. Landmarks only, never restaurants/bars/hotels.
---

# trip-art · 景点模型图

## 目的
给每个地标做一张风格统一的等轴测微缩模型图，用在行程卡和景点大卡片里。厦门这次是用户手动在 ChatGPT 里一张张生成的；这个 skill 把那套做法固定下来，让任何 agent 都能复现，也能全自动出图。

## 输入 / 输出
- 输入：`itinerary.json` 里每天的 `hl[]`（地标清单和 `scene` 画面要点）、`preferences.art.backend`。
- 输出：
  - `art/prompts/NN-<k>-prompt.txt`：每张图的完整 prompt；
  - `art/inbox/<k>.png`：原图；
  - `site/art/<k>.webp`：网页用的图；
  - `art/manifest.json`：每张图的生成记录；
  - `art/review.html`：审核图库。

## 生成方式（四选一，按偏好或可用条件选）
| 方式 | 怎么做 | 前提 |
|---|---|---|
| `api` | 调用图像生成 API（例如 OpenAI 的 gpt-image-1，支持透明背景，可以附参考图），每张图 = 统一 prompt + 风格母版图 | 用户自己的 API key，只存在本地环境变量或不进 git 的 `.env` 里 |
| `browser` | 用浏览器操作用户已登录的 ChatGPT 网页：开新对话 → 上传母版图 → 粘贴 prompt → 下载生成的图（`skills/trip-browser/references/chatgpt_image.md`） | 已登录的 ChatGPT 账号；遇到登录或验证就交给用户 |
| `manual` | 把 `art/prompts/` 交给用户，用户在任何图像工具里生成后放进一个文件夹，再运行 `trip art ingest` 按文件名自动对应（厦门这次就是这种方式） | 用户手动操作 |
| `svg` | 用 `scripts/svg_fallback/iso.py`、`scenes.py` 程序化画等轴测 SVG（需要按新景点补写场景函数） | 无，作为兜底 |

开跑前，要先告诉用户总共生成几张、大概多少费用（`api` 方式按张计费）。

## 流程
1. **列清单**：只挑地标和景点，餐厅、酒吧、码头、酒店都不做（R-A1）。每个地标都要有 `scene`，写法照 `references/scene_writing.md`：核心主体加材料色值、必须出现的元素、禁止被画成什么、远景只放在底板后缘。
2. **定风格母版**（R-A2）：
   - 同一个主题直接复用 `assets/style_master/yanwu-v6-isometric.png`。
   - 换了新主题或新风格时，选一个最有代表性的地标，用 `assets/style_master.template.txt` 生成 3–6 个风格变体，放进审核图库让用户选。厦门这次是在演武大桥上试了单色、陶土、黄、低饱和黄、半透明、等轴测 6 个版本，最后选了 v6。
3. **生成 prompt**：运行 `trip art prompts trips/<slug>`。每张图的 prompt = `assets/style_prompt.txt`（统一画风提示词）+ "【本张地点与画面要点】"+ `scene`。
4. **先出样张**：生成 1–2 张，给用户确认风格。之后每张图都附上母版图，并在 prompt 里写明"附件仅是画风母版，不复制附件主体"。
5. **批量生成**：按选定的方式出图，每个地标可以出 2 张备选。把图放进 `art/inbox/`，或者用 `trip art ingest trips/<slug> <文件夹>` 导入，支持按 key、编号或中文名对应文件。
6. **后处理和质检**：
   ```
   trip art post    trips/<slug>   # 按 alpha 裁边，透明像素的颜色清零，转成 960px 宽的 webp
   trip art qc      trips/<slug>   # 检查：有没有透明通道、顶边是否干净、浅色底上有没有暗边
   trip art gallery trips/<slug>   # 生成 art/review.html，可以切换白底、地图底、浅灰底三种背景
   ```
   质检不合格的图重新生成，或者标记出来给用户看。
7. **用户审核**：用户在审核图库里选定每个地标用哪张，或者要求重画（可以附一句修改意见）。审核通过的图才进网页（R-A3）。
8. **写来源**：在 `itinerary.notes.art_credit` 里如实写明用的是哪个模型，比如"由 ChatGPT 图像生成"（R-A4）。

## 规则
- 不用社媒或搜索结果里的照片当配图，网页只放这里生成的模型图，或用户自己拍的、可公开使用的图（R-A6）。参考照片只用来帮助写画面要点，不放进网页。
- API key 不写进仓库、日志或 manifest。`browser` 方式只用用户自己的账号，每张图都开新对话（R-D1、R-D8）。
- 改了行程时，只补新增地标的图，已经审核通过的图不动。

## 常见坑（来自厦门项目）
- 生成的 PNG 透明区域 alpha 虽然是 0，但像素颜色是深色的，在有些查看器里会显示成一圈黑雾。所以 `post` 要把透明像素的颜色清零，审核也必须在页面实际的浅色底上看。
- 不同批次的图风格会漂移，所以每张图都要附上已确认的风格母版。
- 画面要点不写"禁止被画成什么"，模型就会把寺庙画成通用宝塔，或者把远处的双子塔放到画面正中间。
- 统一画风提示词里写的是"左下正面约原色的 87%，右下侧面约 74%"，以这份提示词为准。

## 检查清单
- [ ] 每个 `hl.k` 都有审核通过的 `site/art/<k>.webp`
- [ ] `trip art qc` 全部通过
- [ ] 网页上的插画来源说明和实际用的模型一致

## 参考
- `assets/style_prompt.txt`：统一画风提示词（厦门实战版）。
- `assets/style_master.template.txt`：风格母版提示词模板。
- `assets/style_master/yanwu-v6-isometric.png`：已选定的风格母版。
- `references/scene_writing.md`：画面要点的写法，附 15 条范例。
- `references/examples/`：风格探索时 v2–v6 的 prompt，以及厦门的 manifest。
