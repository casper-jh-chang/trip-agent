# itinerary.json 字段说明

地图、网页、插画、验收全部从这个文件读取数据。完整样例见 `examples/xiamen-2026/trip/itinerary.json`。

## 顶层字段
| 字段 | 说明 | 例子 |
|---|---|---|
| slug | 行程目录名 | `xiamen-2026` |
| city_zh / city_en | 城市的中英文名 | 厦门 / XIAMEN |
| title_zh / page_title | 封面标题 / 浏览器标题 | 厦门 · 五日路书 / 厦门五日路书 |
| date_line | 封面底部一行 | 2026.12.25 — 12.29 · 济南往返 |
| cover_sub | 菜单里封面那一项的副标题 | Xiamen · 五天总览 |
| center | 封面上显示的坐标 [lon, lat] | [118.0894, 24.4798] |
| map.theme | maptoposter 主题名（见 `tripkit/themes/`） | copper_patina |
| map.bbox | 整张地图的范围 [W,S,E,N]；不写就按全部图钉外扩 20% | |
| map.fetch_bbox | 抓取路网的范围；不写就等于 bbox | |
| map.overview | 封面和总结页要框住的范围 [W,S,E,N] | |
| map.overrun | 哪几侧是开阔海面，允许超出地图边缘半屏 | `{"bottom": true}` |
| map.labels | 地图上的地名 [[名称, lon, lat]]，不加描边 | |
| routes.via | 需要途经某点的路线 [[day, a, b, 途经的图钉编号]] | `[[5,3,4,1]]` 表示回酒店取行李 |
| routes.ferry | 渡轮段 [[day, a, b]]，画成点线 | |
| summary | 总结页：budget_title、budget、checklist[]。budget 每项写成 `{item, note, amount, approx, source}`，amount 是数字，approx 取 from（起）/ about（约）/ exact；合计自动算，不用写 total（R-D17）。旧写法 [项目, 备注, 金额文字] 仍能显示，但 validate 会提示改 | `{"item": "鼓浪屿船票", "note": "往返", "amount": 35, "approx": "exact"}` |
| notes.day_foot | 每天卡片底部的数据来源说明 | 营业时间和人均来自大众点评（2026-12-01 查询）；车程为估算。 |
| notes.art_credit | 插画来源说明 | 由 ChatGPT 图像生成 |

## days[]
| 字段 | 说明 |
|---|---|
| day, date, en, area, stay | 第几天、日期、片区英文名、片区中文名、当晚住宿 |
| pins[] | `{n, t, lon, lat, side:"r"/"l", info:[简介, [[k, v], ...]], q?, kind?}`：n 按游览顺序从 1 开始；q 是 geocode 用的搜索词；kind 取 landmark / food / bar / cafe / hotel / transit / other，不是第一次来时 validate 按它数每天的地标（R-P7） |
| sched[] | `[时间, 文字, 对应的图钉编号或 null]` |
| move[] | 交通提示，车程标"估算" |
| hl[] | 地标插画：`{k, t, c, pin, scene, card:{time, en, p[], see[], facts[[k, v]]}}` |
| frame_ll | 可选。手动指定当天的取景范围 [W,S,E,N]；不写就按当天图钉自动计算。**只影响渲染出来的底图，不改页面上的相机** |
| crop_params | 可选。[外扩倍数, 像素宽]；不写就自动判断。**同样只影响底图** |

> 图钉被卡片挡住、手机上取景不对，是页面相机的问题，要在模板 `tripkit/templates/page.tpl.html` 里解决，改 `frame_ll` / `crop_params` 没用（R-V13）。济南这次在这两个字段上白试了两轮。

## 写作要求
- `info[0]`：两句以内，用自己的话写，不照抄百科。
- `info[1]`：时间、营业、门票（有才写）、人均，用小圆点列表展示。带数字的门票、开放、营业、价格、人均要有来源：可以写成 `["门票", "98 元", "携程景点页 2026-12-01"]`，也可以在路书"## 来源"里列出这个地点，拿不准就写"待核实"（R-D3）。`card.facts` 同样适用。
- `card.p`：历史和背景两段；`card.see`：看点 3 条；`card.facts`：开放、门票、停留、提示。
- 拿不准的事实不写。
