---
id: ff_firefly-tutorial-07-advanced_md_78cd29d1
title: Firefly 博客搭建教程（七）：进阶（按需选学）
source_type: firefly
source_path: firefly-tutorial-07-advanced.md
source_hash: sha256:5d4378403c99939c35de77c72531333553a61a7cb492003c761ae41fd057fc6d
visibility: public
updated_at: '2026-11-07'
tags:
- 教程
- 博客
- 进阶
- 配置
status: active
supersedes: []
layer: raw
published_at: '2026-11-07'
description: 可选功能合集：绑定域名与 HTTPS、相册、本地音乐、评论与统计、背景壁纸、字体和特效开关。挑需要的章节看即可。
---


前六篇已经把博客搭建、定制、写作和部署跑通了。这一篇是**可选功能合集**，不需要从头读到尾，挑你感兴趣的章节看。

每一节都遵循同一个流程：改配置 → 放资源 → 本地预览 → 重新构建 → 同步到线上。

## 7.1 绑定域名与启用 HTTPS

### 7.1.1 先弄清你的部署路线

| 部署方式 | 绑定域名要改哪里 | HTTPS |
| --- | --- | --- |
| 云服务器 + Nginx | DNS + Nginx + certbot | 手动申请证书 |
| Vercel | 项目设置 → Domains | 自动 |
| Cloudflare Pages | 项目设置 → Custom domains | 自动 |

无论哪种方式，最后都要回到 `src/config/siteConfig.ts` 修改：

```ts
site_url: "https://your-domain.com",
```

改完必须重新构建，否则 RSS、Sitemap、canonical 仍然指向旧地址。

### 7.1.2 国内服务器需要备案

如果使用中国大陆的服务器，并且要绑定域名，需要先完成 ICP 备案。只使用公网 IP 访问不涉及备案。

海外服务器、Vercel、Cloudflare Pages 不需要备案。

### 7.1.3 云服务器：DNS + Nginx + certbot

**第一步：解析域名**

在域名服务商控制台添加 A 记录：

```text
主机记录    @        记录值 <服务器IP>
主机记录    www      记录值 <服务器IP>
```

等待解析生效，可以用 `ping your-domain.com` 检查。

**第二步：修改 Nginx**

打开 `/etc/nginx/conf.d/blog_firefly.conf`，**只修改 `server_name` 这一行**，其余 gzip、缓存和 404 配置保持不动：

```nginx
server_name your-domain.com www.your-domain.com;
```

检查并重载：

```bash
sudo nginx -t
sudo systemctl reload nginx
```

**第三步：申请证书**

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com -d www.your-domain.com
```

按提示选择是否自动跳转 HTTPS，建议选跳转。

**第四步：重新构建**

```bash
cd /var/www/blog_firefly
git fetch --depth 1 origin <分支名>
git reset --hard FETCH_HEAD
pnpm build
```

把 `<分支名>` 换成你的分支，例如 `main` 或 `master`。

最后确认：

```bash
curl -I https://your-domain.com/
```

### 7.1.4 Vercel：添加域名

1. 打开 Vercel 项目 → **Settings** → **Domains**。
2. 输入你的域名，点 **Add**。
3. 按页面提示在域名服务商处添加记录：
   - 根域名通常添加 A 记录
   - `www` 通常添加 CNAME 记录
4. 等待验证通过，Vercel 会自动签发 HTTPS 证书。
5. 回填 `site_url` 并 push。

### 7.1.5 Cloudflare Pages：添加域名

1. 打开 Cloudflare Pages 项目 → **Custom domains**。
2. 添加你的域名。
3. 按提示添加 CNAME 记录，或在 Cloudflare 托管 DNS。
4. HTTPS 会自动生效。
5. 回填 `site_url` 并 push。

## 7.2 相册功能

### 7.2.1 开启相册页

在 `src/config/siteConfig.ts` 的 `pages` 中确认：

```ts
gallery: true,
```

### 7.2.2 相册目录规则

所有相册图片都放在：

```text
public/gallery/<相册id>/
```

例如：

```text
public/gallery/travel/
├─ 01.jpg
├─ 02.jpg
├─ cover.jpg
```

规则：

- 支持 `jpg`、`png`、`webp`、`avif`、`gif`
- 相册目录名必须和配置里的 `id` 完全一致
- 封面优先级：配置里的 `cover` > 目录下的 `cover.*` > 第一张图片
- 图片会按文件名排序，建议用 `01-xxx.jpg` 这种命名

### 7.2.3 配置相册

打开 `src/config/galleryConfig.ts`：

```ts
export const galleryConfig: GalleryConfig = {
	albums: [
		{
			id: "travel",
			name: "旅行记录",
			description: "2026 年走过的地方",
			date: "2026-10-01",
			location: "云南",
			tags: ["旅行", "风景"],
			cover: "/gallery/travel/cover.jpg",
		},
	],
	columnWidth: 240,
};
```

字段说明：

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `id` | 是 | 相册目录名和 URL 标识 |
| `name` | 是 | 相册显示名称 |
| `description` | 否 | 相册描述 |
| `date` | 否 | 日期，格式 `YYYY-MM-DD` |
| `location` | 否 | 拍摄地点 |
| `tags` | 否 | 标签，用于筛选 |
| `cover` | 否 | 封面路径，不填会自动查找 |
| `password` | 否 | 访问密码 |
| `passwordHint` | 否 | 密码提示 |

> `password` 属于页面级访问控制，适合"不想被随手翻到"的照片，不适合存放真正敏感的内容。

### 7.2.4 上传图片

**云服务器路线：**

```powershell
PS> scp -r .\public\gallery\travel\* ubuntu@<服务器IP>:/var/www/blog_firefly/public/gallery/travel/
```

**免费托管路线：**

```powershell
git add public/gallery/travel
git commit -m "feat: 新增旅行相册"
git push
```

然后在服务器或平台重新构建。

### 7.2.5 图片优化建议

- 上传前压缩成 WebP，单张控制在 1 MB 以内
- 不要直接放相机原图
- 一个相册 20 到 40 张为宜
- `columnWidth` 越小列数越多，越大列数越少

## 7.3 本地音乐播放器

### 7.3.1 两种模式

打开 `src/config/musicConfig.ts`：

```ts
mode: "local",   // 使用本地音乐
// mode: "meting" // 使用 Meting API
```

- `local`：你自己的 MP3 文件，稳定可控
- `meting`：通过第三方 API 拉取网易云等平台的歌单，不需要本地文件，但依赖 API 可用性

下面只讲 `local` 模式。

### 7.3.2 准备音乐文件

目录约定：

```text
public/assets/music/
├─ song1.mp3
├─ song2.mp3
└─ cover/
   ├─ song1.jpg
   └─ song2.jpg
```

### 7.3.3 配置播放列表

```ts
local: {
	playlist: [
		{
			name: "歌曲名",
			artist: "歌手",
			url: "/assets/music/song1.mp3",
			cover: "/assets/music/cover/song1.jpg",
			lrc: "",
		},
	],
},
```

歌词有两种写法：

```ts
// 1. 指向 LRC 文件
lrc: "/assets/music/lrc/song1.lrc",

// 2. 直接写歌词字符串
lrc: "[00:00.00]第一句歌词\n[00:03.00]第二句歌词",
```

### 7.3.4 显示位置

```ts
showInNavbar: false,   // 导航栏入口
showInSidebar: true,   // 侧边栏组件
```

侧边栏还要在 `sidebarConfig.ts` 的 `leftComponents` 中启用 `music` 组件。

### 7.3.5 部署注意

- 音乐和封面体积较大，不建议全部提交进 Git
- 云服务器路线用 `scp` 上传，并长期备份
- 免费托管路线必须提交进 Git，注意 GitHub 100 MB 单文件限制
- 只使用你有权分发的音乐

## 7.4 评论系统与访问统计

### 7.4.1 选择评论系统

打开 `src/config/commentConfig.ts`，`type` 可选：

```ts
type: "none",     // 不启用
type: "giscus",   // GitHub Discussions，免费，推荐
type: "twikoo",   // 需要后端
type: "waline",   // 需要后端
type: "artalk",   // 需要后端
type: "disqus",   // 国外服务
```

静态博客最省事的是 **Giscus**：不需要服务器，评论存在 GitHub Discussions 里。

### 7.4.2 配置 Giscus

**第一步：开启 Discussions**

打开你的 GitHub 仓库 → **Settings** → **General** → 勾选 **Discussions**。

**第二步：安装 Giscus App**

打开 <https://github.com/apps/giscus>，点 **Install**，选择你的博客仓库。

**第三步：获取配置**

打开 <https://giscus.app/zh-CN>，填写仓库名，页面会生成：

- `repo`
- `repoId`
- `category`
- `categoryId`

**第四步：填入配置**

```ts
export const commentConfig: CommentConfig = {
	type: "giscus",
	// ...
	giscus: {
		repo: "<你的用户名>/<你的仓库名>",
		repoId: "<生成的 repoId>",
		category: "General",
		categoryId: "<生成的 categoryId>",
		mapping: "title",
		strict: "0",
		reactionsEnabled: "1",
		emitMetadata: "1",
		inputPosition: "top",
		lang: "zh-CN",
		loading: "lazy",
	},
};
```

### 7.4.3 单篇文章关闭评论

在文章 frontmatter 中：

```yaml
comment: false
```

### 7.4.4 访问统计

打开 `src/config/analyticsConfig.ts`，按需填写：

```ts
// Google Analytics
googleAnalyticsId: "",

// Microsoft Clarity
microsoftClarityId: "",

// Umami
umamiAnalytics: {
	websiteId: "",
	scriptUrl: "https://cloud.umami.is/script.js",
},

// 51la
la51Analytics: {
	Id: "",
},
```

建议只启用一个，避免重复统计和拖慢页面。国内访问为主可以考虑 51la 或自建 Umami；海外访问为主可以用 Google Analytics。

## 7.5 背景壁纸、字体与特效

### 7.5.1 壁纸模式

打开 `src/config/backgroundWallpaper.ts`：

```ts
mode: "banner",   // 横幅壁纸
// mode: "fullscreen", // 全屏壁纸
// mode: "overlay",    // 覆盖透明
// mode: "none",       // 纯色背景
```

### 7.5.2 换图片

```ts
src: {
	desktop: ["assets/images/DesktopWallpaper/my-bg.avif"],
	mobile: ["assets/images/MobileWallpaper/my-bg.avif"],
},
```

路径规则：

| 写法 | 示例 | 是否压缩 |
| --- | --- | --- |
| `src/assets` 相对路径 | `assets/images/DesktopWallpaper/my-bg.avif` | 是 |
| `public` 绝对路径 | `/assets/images/my-bg.avif` | 否 |
| 远程地址 | `https://example.com/bg.jpg` | 否 |

也可以配置多张图片，每次刷新随机显示一张。

> 不要覆盖模板自带的 `d1` 到 `d6`、`m1` 到 `m6`，以后更新模板可能被覆盖。用自己的文件名。

### 7.5.3 首页横幅文字

```ts
homeText: {
	enable: true,
	title: "你的主标题",
	subtitle: ["第一句副标题", "第二句副标题"],
	typewriter: {
		enable: true,
		speed: 80,
		deleteSpeed: 50,
		pauseTime: 2000,
	},
	links: [
		{ name: "GitHub", icon: "fa7-brands:github", url: "https://github.com/<你的用户名>", showName: true },
		{ name: "RSS", icon: "fa7-solid:rss", url: "/rss/" },
	],
},
```

### 7.5.4 字体

打开 `src/config/fontConfig.ts`：

```ts
export const fontConfig: FontSelectionConfig = {
	enable: true,
	// 使用系统中文字体
	selected: ["system"],
	// 各区域单独指定
	bannerTitleFont: "--font-zen-maru-gothic",
	bannerSubtitleFont: "--font-inter",
	codeFont: "--font-jetbrains-mono",
};
```

添加本地字体：

1. 把字体文件放到 `public/assets/fonts/`
2. 在 `fontsList` 中添加定义
3. 在 `fontConfig.selected` 或区域字段引用对应的 `cssVariable`

注意：

- 修改字体配置后需要**重启开发服务器**
- 字体子集化在 `pnpm build` 时执行
- 字体文件越大，构建越慢

### 7.5.5 樱花特效

打开 `src/config/effectsConfig.ts`：

```ts
export const sakuraConfig: SakuraConfig = {
	enable: false,
	sakuraNum: 21,
	size: { min: 0.5, max: 1.1 },
	opacity: { min: 0.3, max: 0.9 },
};
```

把 `enable` 改为 `true` 即可开启。

> 特效会持续运行动画，低端手机和旧电脑上可能影响流畅度。页面卡顿时优先关闭水波纹和樱花。

### 7.5.6 统一验证

所有改动完成后：

```powershell
pnpm check
pnpm build
pnpm preview
```

确认没有问题后，按第 5 篇或第 6 篇的方式同步到线上。

## 7.6 本篇检查清单

- [ ] 域名已解析到正确地址
- [ ] HTTPS 能正常访问，HTTP 能跳转
- [ ] `site_url` 已改成正式域名并重新构建
- [ ] 相册页能打开，图片顺序正确
- [ ] 音乐能在侧边栏或导航栏播放
- [ ] 评论系统能加载并能提交测试评论
- [ ] 统计后台能看到访问数据
- [ ] 壁纸、横幅文字、字体符合预期
- [ ] 特效开启后页面不卡顿
- [ ] `pnpm build` 通过

## 7.7 下一篇做什么

最后一篇是 FAQ，集中解决搭建过程中最常见的报错和异常：

- 构建失败、内存不足
- 404、样式错乱、图片 403
- 新文章不显示、搜索无结果
- 字体下载失败
- 误删相册后的恢复方式

遇到问题时可以先查那一篇。
