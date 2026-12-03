# 11 · 用 Docker 运行构建步骤（可选）

画地图要用到 osmnx、geopandas 这些库，在有的电脑上很难装。Docker 镜像把它们和 `trip` 命令打包在一起，装好 Docker 就能出图、出网页，不用在自己电脑上装 Python 依赖。

这是可选的安装方式，`pip install` 那条路照样能用（见 [01 · 安装](./01-install.md)）。

## 哪些步骤能在容器里跑

| 能放进容器 | 不放进容器 |
|---|---|
| `trip map`、`web`、`bundle`、`validate`、`compare`、`weather`、`art post / qc`；构建 `qa` 版镜像后还有 `trip qa` | 调研和选酒店：它们要用你自己浏览器里的登录状态（小红书、大众点评、携程），容器里没有，也不应该有 |

所以分工是：调研在你自己电脑上、用你自己的浏览器做；出图出网页可以交给容器。

## 构建镜像

在仓库根目录运行：

```bash
docker build -f docker/Dockerfile -t trip-agent .
```

要在容器里跑网页验收，再构建带浏览器的版本（更大，因为带了 Node 和 Chromium）：

```bash
docker build -f docker/Dockerfile -t trip-agent:qa --target qa .
```

## 运行

把你电脑上的 `trips/` 文件夹挂进容器，容器生成的地图和网页会直接写回你的电脑：

```bash
docker run --rm -v "$PWD/trips:/app/trips" trip-agent build trips/<slug>
```

其他命令同理，把 `build` 换成 `validate`、`web`、`weather` 等即可。先检查环境：

```bash
docker run --rm trip-agent doctor
```

## 说明

- 镜像现在不发布到公开的镜像仓库，需要的话在本地构建。每次推送代码，GitHub 的自动流程都会构建一次镜像并在里面跑检查，确保它能用。
- Mac 和 Windows 上，Docker Desktop 会在后台跑一个轻量的 Linux 虚拟机，挂载文件夹的读写会比直接在电脑上跑慢一点。
- 在公司里使用 Docker Desktop 可能需要付费授权，个人使用免费。

---
← [常见问题 · 负责任地使用](./10-faq.md) · [目录](./README.md)
