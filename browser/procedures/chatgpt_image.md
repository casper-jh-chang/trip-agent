# 在 ChatGPT 网页上生成模型图（trip-art 的 browser 方式）

1. 打开 `https://chatgpt.com/`。没登录就交给用户登录（`login_handoff.md`）。
2. **每张图都开一个新对话**，不要在用户已有的聊天里生成。
3. 上传风格母版图（`skills/trip-art/assets/style_master/*.png`，或者用户这次选定的母版）。有开放授权的实景照片时，也一起上传，作为"地点形态参考"。
4. 把 `art/prompts/NN-<k>-prompt.txt` 的完整内容粘贴进去发送。prompt 里已经写明"附件仅是画风母版，不复制附件主体"。
5. 等图片生成完，下载 PNG，保存为 `trips/<slug>/art/inbox/<k>.png`（要透明背景；如果生成的不是透明背景，在同一个对话里补一句"请输出底板以外透明的 PNG"再生成一次）。
6. 一张生成完再开下一个新对话，接着做下一张；每张之间留出间隔，遵守平台的使用限制。
7. 全部生成后，运行 `trip art post`、`trip art qc`、`trip art gallery`，交给用户审核。
