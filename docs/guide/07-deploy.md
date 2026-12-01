# 07 · 部署上线

推荐 **Netlify**。Cloudflare Pages（`*.pages.dev`）和 Vercel（`*.vercel.app`）在中国大陆经常打不开。

```bash
./bin/trip pack trips/<slug>          # 生成 dist/<slug>-site.zip
```
然后二选一：
- **Netlify CLI**：你自己运行一次 `netlify login`，之后执行 `netlify deploy --dir trips/<slug>/site --prod`。
- **Netlify Drop**：打开 https://app.netlify.com/drop，上传 zip；在 Name and address 里改名，在 Share 里设为 Public（上传后默认是私有、名字随机）。

公开前请注意：拿到链接的人都能看到你的出行日期和酒店。以后更新时，在同一个站点"上传新版本"，网址不变。

---
← [构建、预览与验收](./06-build-and-verify.md) · [目录](./README.md) · [修改行程与断点续跑](./08-revise-and-resume.md) →
