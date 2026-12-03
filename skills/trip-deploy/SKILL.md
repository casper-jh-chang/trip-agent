---
name: trip-deploy
description: Use when the traveller wants the roadbook page online or shareable. Packs site/, deploys to Netlify (CLI after the user logs in, or Netlify Drop through a browser), renames the site, makes it public only with explicit consent, then smoke-tests the live URL.
---

# trip-deploy · 部署上线

## 目的
把网页放到一个手机上随时能打开的网址。默认用 Netlify：免费的 `*.netlify.app` 在中国大陆大多能打开。

## 流程
1. **选平台并说明利弊**（R-C4）：
   - 默认推荐 Netlify（`<名字>.netlify.app`）。
   - Cloudflare Pages（`*.pages.dev`）和 Vercel（`*.vercel.app`）在中国大陆经常打不开，不推荐给要在国内用的行程。
   - 免费的顶级域名基本已经没有了（eu.org 审核要几周到几个月）。
2. **想名字**：按"目的地 + 天数 / 年份"组合，比如 `<目的地拼音>-5days`、`<目的地拼音>2027`。用 `curl -s -o /dev/null -w "%{http_code}" https://<名字>.netlify.app/` 检查：返回 404 说明多半还没人用。
3. **征得同意**：告诉用户网页公开后，任何拿到链接的人都能看到出行日期和酒店，**等用户确认平台、名字和公开范围后再继续**。
4. **打包**：`trip pack trips/<slug>`，生成 `dist/<slug>-site.zip`，里面只放网页需要的文件。
5. **部署**，两种方式任选：
   - **Netlify CLI**：用户自己运行 `netlify login`；之后 agent 执行 `netlify deploy --dir trips/<slug>/site --prod`，第一次会提示创建站点并设置名字。
   - **Netlify Drop**：用 trip-browser 里的浏览器方案打开 `https://app.netlify.com/drop`，登录交给用户（R-D2）；上传 zip；在 Name and address 里把名字改成选定的；再在 Share 里设为 Public。Drop 上传后默认是私有，名字也是随机的。
6. **冒烟测试**：不登录，直接用 curl 请求线上地址，检查首页、`map/overview.webp`、某一天的 `vec.json` 和一张 `art/*.webp` 都返回 200。然后对线上地址跑一遍 `trip qa <url>`。
7. **告诉用户**：
   - 线上网址；
   - 页面角落有平台徽标（Drop 上传会自动加上）；
   - 以后更新时，在同一个站点"上传新版本"，网址不变；
   - 在中国大陆打开时可能会慢，建议出发前用手机实际打开一次试试。

## 规则
- 不替用户登录，不替用户输入密码（R-D1）。
- 公开属于对外发布，必须有用户的明确同意（R-C4）。
- 线上版本必须和本地最新构建一致，部署前先跑 `trip validate` 和 `trip qa`。
