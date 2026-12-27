---
id: ff_firefly-tutorial-03-customize_md_9f9e9e3f
title: Firefly 博客搭建教程（三）：改成你的博客
source_type: firefly
source_path: firefly-tutorial-03-customize.md
source_hash: sha256:e49c12c2a9494317debd4707e096eddeca8ca751769754a3adaf003b3336e108
visibility: public
updated_at: '2026-11-07'
tags:
- 教程
- 博客
- 配置
- Windows
status: active
supersedes: []
layer: raw
published_at: '2026-11-07'
description: 把模板里的示例身份信息全部换成你自己的：站点标题、描述、主题色、头像、签名、导航栏、侧边栏、关于页和 favicon。
---


前两篇已经把模板跑起来了，但页面上现在还是模板作者的信息。这一篇只做一件事：**往模板里放你的信息，把它改成你的博客**。

Firefly 的设计原则是"配置驱动"，所以你不需要改页面组件，只需要改 `src/config` 下的几个文件。每改一项，刷新浏览器就能看到效果。

> 本篇所有改动都在本地，不会影响线上。建议改完一小节就刷新一次页面，出问题能立刻定位是哪一处改错了。

## 3.1 站点身份：siteConfig.ts

打开 `src/config/siteConfig.ts`，找到 `export const siteConfig`。下面这些字段必须改成你自己的：

```ts
export const siteConfig: SiteConfig = {
	// 站点标题，浏览器标签页和导航栏都会显示
	title: "你的博客名",

	// 站点副标题
	subtitle: "记录与技术",

	// 站点地址，部署前先填占位域名，部署后必须改成真实地址
	site_url: "https://example.com",

	// 站点描述，会出现在搜索引擎结果和分享卡片里
	description: "这是我的个人博客，记录学习、生活和照片。",

	// 站点关键词
	keywords: ["个人博客", "技术", "生活"],

	// 主题色
	themeColor: {
		// 色相，0 到 360
		hue: 165,
		// "light" 亮色，"dark" 暗色，"system" 跟随系统
		defaultMode: "system",
	},

	// 站点开始日期，用于统计运行天数
	siteStartDate: "2026-11-07",
};
```

### 字段说明

| 字段 | 作用 | 建议 |
| --- | --- | --- |
| `title` | 站点主标题 | 2 到 10 个字，别太长 |
| `subtitle` | 副标题 | 一句话说明博客定位 |
| `site_url` | 站点绝对地址 | 现在填占位值，部署时再改 |
| `description` | 站点描述 | 30 到 80 字，影响 SEO 和分享卡片 |
| `keywords` | 关键词数组 | 3 到 6 个即可 |
| `themeColor.hue` | 主题色相 | 红色 0、青色 200、蓝绿 250、粉色 345 |
| `themeColor.defaultMode` | 默认明暗模式 | 不确定就保持 `system` |
| `siteStartDate` | 建站日期 | 格式 `YYYY-MM-DD` |

### site_url 为什么重要

`site_url` 不只是显示用的，它决定了：

- RSS 和 Atom 里的文章链接
- Sitemap 里的页面地址
- 每个页面的 canonical 链接
- 分享卡片的图片和跳转地址

**本地预览时可以先填 `https://example.com` 占位，但正式部署前必须改成真实地址，否则搜索引擎和分享卡片都会指向错误的地方。**

### 页面开关

同一个文件顶部有一个 `pages` 配置，控制哪些页面可以访问：

```ts
const pages = resolvePageToggles({
	friends: false,
	guestbook: false,
	dynamic: false,
	projects: false,
	gallery: true,
	booknav: false,
	bilibili: false,
	bangumi: false,
	vndb: false,
	mal: false,
	sponsor: false,
});
```

规则很简单：

- 设为 `true`：页面可以访问，导航栏显示入口（前提是配置了内容）。
- 设为 `false`：页面返回 404，导航栏自动隐藏入口。

新手建议先只开 `gallery: true`，其余保持 `false`，等第 7 篇讲到对应功能再打开。

## 3.2 个人信息：profileConfig.ts

打开 `src/config/profileConfig.ts`：

```ts
export const profileConfig: ProfileConfig = {
	// 头像
	avatar: "assets/images/avatar.png",

	// 名字
	name: "你的昵称",

	// 个人签名
	bio: "一句话介绍你自己",

	// 社交链接
	links: [
		{
			name: "GitHub",
			icon: "fa7-brands:github",
			url: "https://github.com/<你的用户名>",
			showName: true,
		},
		{
			name: "RSS",
			icon: "fa7-solid:rss",
			url: "/rss/",
			showName: false,
		},
	],
};
```

### 头像路径的三种写法

| 写法 | 示例 | 是否压缩 | 适用场景 |
| --- | --- | --- | --- |
| `src/assets` 相对路径 | `assets/images/avatar.png` | 是 | 推荐，构建时自动优化 |
| `public` 绝对路径 | `/assets/images/avatar.webp` | 否 | 需要固定 URL 时 |
| 远程地址 | `https://example.com/avatar.jpg` | 否 | 头像放在图床 |

推荐把头像图片放到 `src/assets/images/avatar.png`，配置里写 `assets/images/avatar.png`（**注意不要以 `/` 开头**）。

### 社交链接图标

`icon` 的值来自 Iconify 图标库。打开 <https://icones.js.org/>，搜索平台名称，复制图标名即可，例如：

```text
fa7-brands:github
fa7-brands:bilibili
fa7-solid:envelope
material-symbols:link
```

站内页面的链接直接写路径，例如 `/about/`、`/rss/`。外部链接写完整 URL。

## 3.3 导航栏与侧边栏

### 导航栏：navBarConfig.ts

打开 `src/config/navBarConfig.ts`，默认导航由 `getDynamicNavBarConfig` 生成：

```ts
links.push(LinkPresets.Home);           // 主页

links.push({                             // 文章（带子菜单）
	name: "文章",
	url: "#",
	icon: "material-symbols:article",
	children: [
		LinkPresets.Archive,               // 归档
		LinkPresets.Categories,            // 分类
		LinkPresets.Tags,                  // 标签
		LinkPresets.Series,                // 系列
	],
});

links.push(LinkPresets.Gallery);        // 相册
links.push(LinkPresets.About);          // 关于
links.push({                             // RSS
	name: "RSS",
	url: "/rss/",
	icon: "fa7-solid:rss",
});
```

三个常用操作：

**删除一个入口**：把对应的 `links.push(...)` 整段注释掉。

**调整顺序**：`links` 数组的顺序就是导航栏从左到右的顺序。

**添加一个外部链接**：

```ts
links.push({
	name: "GitHub",
	url: "https://github.com/<你的用户名>",
	icon: "fa7-brands:github",
	external: true,
});
```

`external: true` 表示新窗口打开外部链接。

### 侧边栏：sidebarConfig.ts

打开 `src/config/sidebarConfig.ts`：

```ts
export const sidebarLayoutConfig: SidebarLayoutConfig = {
	// 是否启用侧边栏
	enable: true,

	// 位置："left" 左侧，"right" 右侧，"both" 双侧
	position: "both",

	// 平板端显示哪一侧
	tabletSidebar: "left",

	// 文章详情页隐藏侧边栏
	hideSidebarOnPostPage: false,

	// 左侧组件
	leftComponents: [
		{ type: "profile", enable: true, position: "top", showOnPostPage: true },
		{ type: "announcement", enable: true, position: "top", showOnPostPage: true },
		{ type: "music", enable: true, position: "top", showOnPostPage: true },
		{ type: "categories", enable: true, position: "sticky", showOnPostPage: true },
		{ type: "tags", enable: true, position: "sticky", showOnPostPage: true },
	],

	// 右侧组件
	rightComponents: [
		{ type: "dynamic", enable: true, position: "top", showOnPostPage: true },
		{ type: "stats", enable: true, position: "top", showOnPostPage: false },
		{ type: "siteInfo", enable: true, position: "top", showOnPostPage: false },
		{ type: "calendar", enable: true, position: "sticky", showOnPostPage: false },
		{ type: "sidebarToc", enable: true, position: "sticky", showOnPostPage: true },
	],
};
```

可用的组件类型：

| 位置 | 类型 | 作用 |
| --- | --- | --- |
| 左侧 | `profile` | 头像、昵称、签名、社交链接 |
| 左侧 | `announcement` | 公告卡片 |
| 左侧 | `music` | 音乐播放器 |
| 左侧 | `categories` | 分类列表 |
| 左侧 | `tags` | 标签云 |
| 右侧 | `dynamic` | 最新动态 |
| 右侧 | `stats` | 站点统计 |
| 右侧 | `siteInfo` | 站点信息 |
| 右侧 | `calendar` | 日历与文章热力图 |
| 右侧 | `sidebarToc` | 文章目录 |
| 右侧 | `advertisement` | 广告位 |

常用字段：

- `enable`：是否启用该组件
- `position`：`top` 固定在顶部，`sticky` 跟随页面滚动
- `showOnPostPage`：是否在文章详情页显示

组件顺序同样由数组顺序决定。如果某项功能页面是关闭的（例如 `pages.dynamic = false`），建议把对应的侧边栏组件也设为 `enable: false`，避免出现空卡片。

公告内容不在 `sidebarConfig.ts` 里，而在 `src/config/announcementConfig.ts` 中修改 `content`、`link` 等字段。

## 3.4 关于页：about.md

打开 `src/content/spec/about.md`，直接改 Markdown 正文：

```markdown
# 关于

你好，我是你的昵称，这里记录我的文章与照片。

## 关于本站

本站使用 Astro 与 Firefly 模板构建，是一个纯静态的个人博客。
```

几点说明：

- 文件第一行的 `# 关于` 是正文标题，不是 frontmatter。
- 这个页面永远存在，不受 `pages` 开关影响。
- 你可以继续加图片、链接、列表，写法和第 4 篇的 Markdown 完全一样。

## 3.5 替换 favicon 与导航栏 Logo

### favicon

打开 `src/config/siteConfig.ts`，找到 `favicon`：

```ts
favicon: [
	{
		src: "/favicon/firefly-32.png",
	},
],
```

最简单的方式：把你的图标命名为 `firefly-32.png`，覆盖 `public/favicon/firefly-32.png`。这样连配置都不用改。

要求：

- 必须是 **PNG** 格式（开启 OG 图功能时，配置里需要包含 PNG 图标）
- 建议尺寸 32×32 或 64×64
- 文件名大小写要和配置完全一致

### 导航栏 Logo

还是 `siteConfig.ts`，找到 `navbar.logo`：

```ts
logo: {
	type: "image",
	value: "assets/images/logo/firefly-light.png",
	valueDark: "assets/images/logo/firefly-dark.png",
	alt: "Logo",
},
```

两种改法：

1. **保留文件名**：直接把你的图片覆盖到 `src/assets/images/logo/firefly-light.png` 和 `firefly-dark.png`。
2. **改配置**：把 `value` 和 `valueDark` 指向你的新文件名。

如果你不想用图片，也可以换成图标：

```ts
logo: {
	type: "icon",
	value: "material-symbols:home-pin-outline",
},
```

导航栏标题在同一个位置：

```ts
navbar: {
	title: "你的博客名",
	// ...
}
```

## 3.6 改完后的验证

每改完一小节，刷新 `http://localhost:4321` 检查：

- 浏览器标签页标题变了
- 导航栏标题和 Logo 变了
- 左侧边栏头像、昵称、签名变了
- `/about/` 页面显示你写的内容
- 主题色发生了变化

全部改完后，执行一次完整检查：

```powershell
pnpm check
```

这条命令会检查 TypeScript、Astro 模板和内容集合。没有报错再执行完整构建：

```powershell
pnpm build
```

首次构建可能需要几分钟，并且会联网下载字体。构建成功后预览（先按 `Ctrl + C` 停掉 `pnpm dev`，避免 4321 端口被占用）：

```powershell
pnpm preview
```

然后逐项确认：

- 首页文章卡片正常
- 文章详情页正常
- 关于页正常
- 搜索页能搜到文章
- RSS 页面能打开

## 3.7 常见问题

| 现象 | 原因 | 处理方式 |
| --- | --- | --- |
| 改完页面没变化 | 浏览器缓存或改错了文件 | 按 `Ctrl + F5` 强制刷新，确认文件名和路径 |
| 终端出现红色语法错误 | 少逗号、多逗号、引号不配对 | 按报错行号检查，TypeScript 对逗号很敏感 |
| 头像不显示 | 路径写错或图片没放进目录 | `assets/...` 不能带前导 `/`；`public` 路径必须带 `/` |
| favicon 不更新 | 浏览器缓存 | 强制刷新，或换个浏览器验证 |
| `pnpm build` 失败 | 网络下载字体失败 | 重新执行一次；持续失败看第 8 篇 FAQ |
| 主题色没生效 | 改错字段 | 确认改的是 `themeColor.hue`，值在 0 到 360 之间 |

## 3.8 本篇检查清单

- [ ] `title`、`subtitle`、`description`、`keywords` 已改成自己的
- [ ] `site_url` 已填占位地址，并记住部署时要改
- [ ] 主题色和明暗模式符合喜好
- [ ] `pages` 里只开启了确实要用的页面
- [ ] 头像、昵称、签名、社交链接已替换
- [ ] 导航栏和侧边栏没有多余入口
- [ ] 关于页已改成自己的内容
- [ ] favicon 和导航栏 Logo 已替换
- [ ] `pnpm check` 和 `pnpm build` 均通过

## 3.9 下一篇做什么

博客已经变成你的了，但它还是空的。下一篇开始写内容：

- 在 `src/content/posts/` 新建第一篇文章
- 逐字段搞懂 frontmatter
- 学会常用的 Markdown 写法
- 给文章配封面图
- 用 `draft` 管理草稿
- 让文章出现在分类、标签、归档和搜索里
- 删掉模板自带的示例文章
