# 小红书搜索

1. 打开 `https://www.xiaohongshu.com/search_result?keyword=<关键词>`。没登录的话，按 `login_handoff.md` 交给用户登录。
2. **怎么组合关键词**：城市 + 片区 + 品类 + 意图。例如"<城市> <片区> 小酒馆 本地人""<城市> <菜市场> 早餐 推荐""<城市> <商业街> 避雷"。同一个需求换 2–3 组关键词搜。
3. 在搜索结果页读取每张笔记卡片的标题、作者、点赞数和链接。时间排序可以选"最新"，只保留近 12 个月的笔记（R-D4）。
4. 按营销识别的规则（`skills/trip-research/references/marketing_signals.md`）初筛，每个候选店至少挑 3 篇点进去读（见 `xhs_read_post.md`）。
5. 把店名、帖子链接、日期、点赞数、评论数、信号判断（real / marketing / mixed）记进 research.json 的 `xhs[]`。
6. **限速**：每次搜索或翻页之间等几秒；每次会话最多读 40 篇左右。

**注意**：只读不写，不点赞、不收藏、不评论、不关注（R-D1）。
