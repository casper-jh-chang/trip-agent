# 样例：厦门 5 天（2026-12-25 至 12-29）

这是 trip-agent 的黄金标准，所有 skill 的效果都以它为准。线上版本：https://xiamen-5days.netlify.app

- `trip/`：可以直接运行的行程目录（itinerary.json、preferences.json、hotels.json、research.sample.json、roadbook.md、CHANGELOG.md、state.json）
- `site/`：构建出来的网页（index.html、map/、art/）
- `厦门路书_v3_2026-12-25至29.md`：最终路书原文
- `厦门路书v2_社媒调研评估.md`：对旧路书的社媒调研评估报告

## 重新构建
```bash
cp -r examples/xiamen-2026/trip trips/xiamen-2026
mkdir -p trips/xiamen-2026/site/art && cp examples/xiamen-2026/site/art/*.webp trips/xiamen-2026/site/art/
./cli/trip map all trips/xiamen-2026      # 第一次要从 OSM 下载数据，需要几分钟
./cli/trip web trips/xiamen-2026 && ./cli/trip bundle trips/xiamen-2026
./cli/trip validate trips/xiamen-2026 && ./cli/trip qa trips/xiamen-2026
```
构建结果应该和 `site/` 一致：图钉坐标、取景范围、路线完全相同，地图图片只有编码上的细微差别（平均每像素不到 0.6/255）。
