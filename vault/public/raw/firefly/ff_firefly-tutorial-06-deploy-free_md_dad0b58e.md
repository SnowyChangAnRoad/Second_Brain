---
id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
title: Firefly 博客搭建教程（六）：免费的部署
source_type: firefly
source_path: firefly-tutorial-06-deploy-free.md
source_hash: sha256:4499e79100536122761011d84c7acb0cd3e7c9521d735b3ec088b685215eb012
visibility: public
updated_at: '2026-11-07'
tags:
- 教程
- 部署
- Vercel
- Cloudflare
status: active
supersedes: []
layer: raw
published_at: '2026-11-07'
description: 不买服务器也能上线：用 Vercel 或 Cloudflare Pages 做免费托管。包含部署前准备、完整操作步骤、验收清单、日常更新和免费方案的坑。
---


第 5 篇需要买服务器、装 Nginx、维护系统。这一篇是它的替代方案：**不买服务器，把 GitHub 仓库交给免费托管平台，由平台自动构建并发布。**

两条路线只需要选一条。免费路线适合想零成本先上线、内容以文字和轻量图片为主的个人博客。

## 6.1 免费托管到底帮你做了什么

平台只做三件事：

```text
从 GitHub 拉取你的仓库
        │
        ▼
在云端执行 pnpm build
        │
        ▼
把 dist/ 发布到平台提供的域名
```

所以你不需要：

- 云服务器
- SSH 登录
- 安装 Node、pnpm、Nginx
- 自己申请 HTTPS 证书
- 使用平台子域名时的域名备案

代价是：

- 不能像第 5 篇那样用 `scp` 把本地文件直接传到服务器
- 相册图片、音乐文件必须提交进 Git 仓库
- 构建时长、带宽、并发数受免费额度限制
- 构建环境和日志由平台管理，你只能看日志，不能进系统

## 6.2 选哪个平台

| 对比项 | Vercel | Cloudflare Pages | 云服务器 |
| --- | --- | --- | --- |
| 登录方式 | GitHub 账号 | GitHub 账号 | 云厂商控制台 |
| Astro 识别 | 自动识别 | 需要手动选 Astro | 自行安装 |
| 构建命令 | `pnpm build` | `pnpm build` | `pnpm build` |
| 产物目录 | `dist` | `dist` | `dist` |
| HTTPS | 自动 | 自动 | 需要 certbot |
| 免费域名 | `*.vercel.app` | `*.pages.dev` | 需自备域名或 IP |
| 运维成本 | 无 | 无 | 自己维护 |
| 相册/音乐 | 必须进 Git | 必须进 Git | 可单独上传 |
| 国内访问 | 一般 | 一般 | 取决于机房 |

选择建议：

- **Vercel 作为主线**：注册和导入最简单，Astro 能被自动识别。
- **Cloudflare Pages 作为备选**：免费额度宽松，但需要多填几步配置。
- **GitHub Pages 不建议作为主线**：项目页会带上仓库名的子路径，需要额外改 `base`，图片和链接容易 404。

## 6.3 部署前必须完成的三件事

### 第一件：确认 site_url

打开 `src/config/siteConfig.ts`，把 `site_url` 改成最终地址。

问题在于：免费域名要等第一次部署完成后才知道。所以顺序是：

1. 先用占位地址 `https://example.com` 部署一次
2. 拿到 `https://<项目名>.vercel.app` 或 `https://<项目名>.pages.dev`
3. 把 `site_url` 改成这个真实地址
4. 提交并推送，触发第二次部署

`site_url` 影响 RSS、Sitemap、canonical 和分享卡片，**不能忘**。

### 第二件：把要展示的资源提交进 Git

免费平台只认 Git 仓库里的文件。检查：

- 相册图片是否在 `public/gallery/<相册id>/` 下，并且已经 `git add`
- 音乐文件是否在 `public/assets/music/` 下，并且已经 `git add`
- 如果暂时不用这些功能，就把 `siteConfig.pages.gallery` 设为 `false`

如果仓库的 `.gitignore` 忽略了这两个目录（有些定制仓库会这样做），需要先取消忽略，或者改用图床、对象存储。

### 第三件：本地先构建通过

```powershell
pnpm build
pnpm preview
```

本地都过不了，云端一定过不了。先在本机把错误解决掉，能省下大量排查时间。

## 6.4 把代码推到自己的 GitHub

第 2 篇已经 Fork 的话，直接使用你的仓库。没有 Fork 的先 Fork 上游 `CuteLeaf/Firefly`。

在本地执行：

```powershell
git status
git add .
git commit -m "chore: 初始化我的博客"
git push
```

打开 GitHub 网页，确认文件确实更新了。免费平台只会读取你**推送成功后**的代码。

## 6.5 Vercel 部署（主线）

### 第一次部署

1. 打开 <https://vercel.com>，选择 **Continue with GitHub** 登录。
2. 进入控制台，点 **Add New Project**。
3. 在仓库列表里找到你的 Firefly 仓库，点 **Import**。
4. 确认配置：

| 配置项 | 值 |
| --- | --- |
| Framework Preset | Astro |
| Build Command | `pnpm build` |
| Output Directory | `dist` |
| Install Command | `pnpm install` |
| Node.js Version | 22.x |

5. 点 **Deploy**，等待构建日志跑完。

如果仓库里自带 `vercel.json`，平台会直接读取其中的构建配置；没有这个文件也能自动识别 Astro。

### 拿到域名并回填

部署成功后，你会得到一个类似下面的地址：

```text
https://your-blog-name.vercel.app
```

回到本地，把 `siteConfig.site_url` 改成这个地址：

```ts
site_url: "https://your-blog-name.vercel.app",
```

然后：

```powershell
git add .
git commit -m "chore: 设置站点地址"
git push
```

Vercel 会自动重新构建。等它完成后，刷新线上页面。

### 修改项目名

如果默认域名不好看，可以在 Vercel 项目设置里修改项目名或绑定自定义域名。修改后记得同步更新 `site_url`。

## 6.6 Cloudflare Pages 部署（备选）

### 第一次部署

1. 打开 <https://dash.cloudflare.com>，用 GitHub 账号登录。
2. 进入 **Workers & Pages**，点 **Create**，选择 **Pages**。
3. 选择 **Connect to Git**，授权并选中你的 Firefly 仓库。
4. 填写构建配置：

| 配置项 | 值 |
| --- | --- |
| Framework preset | Astro |
| Build command | `pnpm build` |
| Build output directory | `dist` |

5. 在环境变量里添加：

```text
NODE_VERSION = 22
PNPM_VERSION = 11.22.0
```

项目固定使用 pnpm 11.22.0，显式指定可以避免平台默认的 pnpm 版本和 `pnpm-lock.yaml` 不匹配。

6. 点 **Save and Deploy**，等待构建完成。

### 一个必须注意的点

**不要设置 `CF_WORKERS` 环境变量。**

项目在 `astro.config.mjs` 里通过这个变量判断是否启用 Cloudflare 适配器。本教程使用的是纯静态输出，设置它会让构建方式和产物结构发生变化，反而增加出错概率。

### 拿到域名并回填

部署成功后地址类似：

```text
https://your-blog-name.pages.dev
```

把 `siteConfig.site_url` 改成这个地址，提交并推送，等待平台重新构建。

## 6.7 部署后验收清单

无论用哪个平台，逐项检查：

- [ ] 首页能打开，文章卡片显示正常
- [ ] 文章详情页能打开，换行、表格、代码块正常
- [ ] 关于页正常
- [ ] 相册页正常（如果启用了）
- [ ] 音乐能播放（如果启用了）
- [ ] `/rss.xml` 能打开
- [ ] `/sitemap-index.xml` 能打开
- [ ] `/robots.txt` 能打开
- [ ] `/search/` 能搜到文章
- [ ] 访问不存在的地址会返回自定义 404
- [ ] 手机端首页、文章页正常
- [ ] 查看网页源码，canonical 和 OG 链接是免费域名
- [ ] 浏览器标签页图标正常

如果搜索搜不到文章，先确认平台执行的是完整的 `pnpm build`，而不是只跑了 `astro build`。

## 6.8 日常更新流程

免费路线的日常流程比服务器简单：

```powershell
pnpm dev            # 本地预览
pnpm build          # 本地自检
git add .
git commit -m "post: 新增文章"
git push
```

推送后平台自动重新构建，通常几分钟内生效。

构建失败时：

1. 打开平台控制台的项目页面
2. 进入 **Deployments**
3. 点开失败的那次部署
4. 查看构建日志，按第 8 篇 FAQ 排查

常见失败原因：依赖安装失败、Node 版本不对、图片或字体下载超时、内存不足。

## 6.9 免费方案的常见坑

| 现象 | 原因 | 处理方式 |
| --- | --- | --- |
| RSS 和分享链接仍指向旧地址 | `site_url` 没改 | 改成免费域名后重新 push |
| 相册为空、音乐 404 | 文件没进 Git | `git add` 后提交推送 |
| 推送被拒绝，提示文件过大 | GitHub 单文件限制 100 MB | 压缩图片、拆分文件，或改用图床 |
| 构建时间很长或超时 | 图片太多、OG 图生成耗时 | 减少 `src/assets` 图片，或临时关闭 OG 图 |
| 构建内存不足 | 依赖或图片处理占用高 | 精简资源，必要时换回服务器 |
| 国内访问偶尔慢 | 平台线路问题 | 绑定自定义域名，或改用国内服务器 |
| 改了代码但线上没变 | push 没成功，或部署还在进行 | 看 GitHub 提交记录和平台 Deployments |
| 域名打不开 | 项目名或域名拼错 | 在平台控制台复制准确地址 |

### 控制构建耗时

如果构建经常超时，可以临时关闭 OG 图生成。打开 `src/config/siteConfig.ts`：

```ts
post: {
	// ...
	generateOgImages: false,
}
```

代价是分享卡片不再自动生成配图。

### 不要把相机原图直接入库

GitHub 单文件上限 100 MB，仓库过大也会拖慢每一次构建。建议：

- 相册图片先压缩成 WebP
- 单张控制在 1 MB 以内
- 音乐文件控制数量，或改用外部链接

## 6.10 什么时候换回云服务器

免费托管不是万能的。出现下面情况时，建议按第 5 篇改用云服务器：

- 相册原图、音乐文件体积大到不适合放进 Git
- 需要自己掌控构建环境、日志和备份
- 免费平台的构建速度或访问速度不能满足需求
- 需要长期稳定的国内访问

好消息是迁移成本很低：代码本来就在 GitHub，服务器上浅克隆一次即可。需要注意的是，**相册和音乐如果一直放在 Git 里，迁移时会被一起拉下来；如果之前是单独上传的，记得重新上传并备份。**

## 6.11 本篇检查清单

- [ ] 已确认使用 Vercel 或 Cloudflare Pages
- [ ] `site_url` 已改成最终免费域名
- [ ] 相册、音乐已提交进 Git，或已关闭对应页面
- [ ] 本地 `pnpm build` 通过
- [ ] 代码已推送到自己的 GitHub 仓库
- [ ] 平台构建成功，拿到免费域名
- [ ] 首页、文章页、RSS、Sitemap、搜索、404 均验证通过
- [ ] 知道日常更新只需要 `git push`
- [ ] 知道构建失败要去哪里看日志

## 6.12 下一篇做什么

博客已经上线了，接下来是可选功能。第 7 篇按需选学：

- 绑定自己的域名并启用 HTTPS
- 相册功能
- 本地音乐播放器
- 评论系统与访问统计
- 背景壁纸、字体、特效开关

不需要全部做，挑你感兴趣的章节看即可。
