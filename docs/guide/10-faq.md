# 10 · 常见问题 · 负责任地使用

## 常见问题

**Q：`trip map fetch` 很慢或者超时？**
OSM 的 Overpass 服务器在高峰期会很慢，等一会儿重试即可，成功后会缓存。城市范围太大时，可以在 `map.fetch_bbox` 里缩小抓取范围。

**Q：海岛上的路不见了，或者海是陆地的颜色？**
`tripkit` 已经内置了 `retain_all=True` 和从 OSM 海岸线补海。如果某一侧是海、手机上图钉被挡住，在 `map.overrun` 里打开那一侧。

**Q：路线横穿山体，或者绕得很远？**
看 `trip map routes` 输出的绕行系数。大于 3.5 的，多半是坐标错了，或者那一段其实要坐船。改坐标后重跑，或者写进 `routes.ferry` / `routes.via`。

**Q：`trip qa` 提示没装 playwright？**
重新运行一次 `./bin/setup`（Windows 用 `bin\setup.cmd`）。它会装好 Playwright，验收直接用电脑上的 Chrome 或 Edge。

**Q：验收报告里时序检查显示"跳过"？**
页面在后台运行时，浏览器会降低动画帧率。把浏览器窗口放到前台后再跑一次。

**Q：调研时总是遇到验证码？**
平台在风控。agent 会停下来把浏览器交给你，你处理完回复"继续"。不要让 agent 加快速度，也不要用任何绕过工具。

**Q：生成的模型图边上有一圈黑雾？**
透明像素的颜色值是深色的。运行 `trip art post` 会把它清掉，审核时在"地图底"背景下看。

**Q：可以不做网页，只要路书吗？**
可以。在偏好里把 `deliverables.web` 设为 false，agent 定稿后就会停下。

## 负责任地使用

- 只驱动你自己登录的浏览器账号。不提供任何绕过登录、验证码或风控的能力，遇到这些情况都交给你处理。
- 不点赞、评论、发帖，不下单；引用只保留不超过 15 字的摘录和链接。
- 尊重各平台的使用条款，控制访问频率。
- 网页公开部署会暴露你的出行信息，部署前会征求你的同意。

## 16. 参与贡献与许可
- 欢迎提 Issue 和 PR。新规则请附上"是在什么场景下被纠正的"，写进 [`docs/RULES.md`](../RULES.md) 和对应的 SKILL.md。
- 改网页模板后，请跑通 `trip qa`；改数据格式后，请同时更新 `schemas/` 和 `examples/`。
- 许可：MIT。地图主题和道路样式来自 [maptoposter](https://github.com/originalankur/maptoposter)（MIT），地图数据 © OpenStreetMap 贡献者（ODbL）。网页里请保留 OSM 署名。

---
← [只用命令行构建 · 命令速查](./09-cli-only.md) · [目录](./README.md) · [用 Docker 运行](./11-docker.md) →
