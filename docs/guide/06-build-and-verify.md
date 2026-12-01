# 06 · 构建、预览与验收

```bash
./bin/trip map all  trips/<slug>      # 第一次要从 OSM 下载数据，需要几分钟，之后有缓存
./bin/trip web      trips/<slug>      # 生成 site/index.html
./bin/trip bundle   trips/<slug>      # 生成 dist/<slug>.html（离线单文件）
./bin/trip validate trips/<slug>      # 数据一致性：exclude 里的地点没出现、坐标齐全、路书和网页一致
./bin/trip qa       trips/<slug>      # 网页验收：1440 / 1280 / 762 / 375 四种窗口尺寸
```

**预览**：用浏览器直接打开 `dist/<slug>.html` 就行。`site/index.html` 要用本地服务器打开，比如在 `site/` 目录下运行 `python3 -m http.server`。

**`trip qa` 会自动检查**：
- 地图铺满窗口，没有横向滚动；
- 每一天的图钉都可见，不被卡片挡住；
- 路线端点和图钉圆心的偏差小于 0.5px；
- 悬停时只点亮来路，详情卡不挡住被点亮的路线；
- 在地图上滚动滚轮是缩放，不会翻页；
- 景点大卡片居中打开、模型约占 30%、打开期间不会翻页、关闭时交叉淡化；
- 控制台没有报错。

没装 node 的话，可以把 `tripkit/qa/checks.js` 粘贴到浏览器里执行，再运行 `await window.__tripQA()`。

---
← [景点模型图的四种做法](./05-landmark-art.md) · [目录](./README.md) · [部署上线](./07-deploy.md) →
