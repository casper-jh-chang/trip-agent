# legacy/

厦门项目实战时写的一次性脚本，保留下来作为参考。它们已经被 `tripkit/` 取代，参数也不再写死在代码里。

| 文件 | 对应的新实现 |
|---|---|
| scripts/mtp_fetch.py | tripkit/osm.py（`trip map fetch`） |
| scripts/mtp_render.py | tripkit/render.py（`trip map render`） |
| scripts/mtp_vec.py | tripkit/routes.py（`trip map routes`） |
| scripts/gen_page2.py + page2.tpl.html | tripkit/web.py + tripkit/templates/page.tpl.html（`trip web`） |
| scripts/bundle.py | tripkit/bundle.py（`trip bundle`） |
| scripts/commons.py | 已弃用：现在的插画由图像模型生成，不再需要 Commons 参考图 |
| to_itinerary.py | 一次性脚本：把旧数据转成 examples/xiamen-2026/trip/itinerary.json |
| data/*.json | 已经合并进 examples/xiamen-2026/trip/itinerary.json |
