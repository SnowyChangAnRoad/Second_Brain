---
id: ff_dev-log_md_8a7169a3
title: 开发日志
source_type: firefly
source_path: dev-log.md
source_hash: sha256:c505ca47973a739844565d276466cf8ef3ca31afe669c1c77f768c5b265a5134
visibility: public
updated_at: '2026-12-23'
tags:
- 博客
- 日志
- 开发
status: active
supersedes: []
layer: raw
published_at: '2026-08-21'
description: 这是我的开发日志，记录本项目的开发过程
---


## 2026.8 第一版博客

### 2026.8.21

使用 Trae 搭建应用框架，本地测试通过，实现 Markdown 文本展示和调用大模型 API 对话功能。

- 文章展示：列表页 + 详情页，支持 Markdown 渲染、代码高亮
- 文章管理：在 `posts/` 目录新增 `.md` 文件即可发布，无需后台
- AI 对话：仿 DeepSeek 网页版，多轮上下文、流式输出

### 2026.8.22

项目部署至云服务器，公开可浏览。

- 部署：云服务器（Linux + systemd + Nginx）

### 2026.8.23

Trae 项目更新，新增相册功能。

- 相册：相册页和详情页，图片本地保存
- 问题：图片加载过慢，后续改进

### 2026.8.24

把 `photos/`、`models/` 加入 `.gitignore`，并将大文件移出仓库，重新部署。

修复两个问题：

1. 存储型 XSS 漏洞
2. 旧 CSS 缓存覆盖新 CSS 导致的样式失效

### 2026.8.25

- AI 对话改为角色扮演：注入系统提示词，实现博客主人角色扮演

核心逻辑：

```text
chat_stream 每次调用
        ↓
load_system_prompt()
   ├─ 首次：读取 settings.SYSTEM_PROMPT_PATH
   │     ├─ 文件存在且去注释后有正文 → 作为有效提示词（去掉模板注释，节省 token）
   │     └─ 否则（不存在 / 空 / 仅注释 / IO 错误）→ 回退 FALLBACK_PROMPT
   └─ 后续：直接返回模块级缓存（进程内常驻，不重复读磁盘）
        ↓
放入 messages[0] {"role": "system", "content": "..."} → 传给 DeepSeek
```

### 2026.8.26

调整对话系统提示词：

- 减少模型出戏，避免主动承认自己是 AI
- 语言风格更自然
- 回答逻辑更符合大二学生的身份

## 2026.11~ 迁移到 Firefly 模板

### 2026.11.4 - 11.5

使用 Trae 将原博客的文章、相册**迁移到 Firefly 模板**，并部署到云服务器。

从 FastAPI 动态框架变为以 Astro 7 为核心的静态框架。

**这是博客的新生。**

设置了头像、背景图、个性签名、公告等配置。

未迁移原博客的 mini-GPT（自训练的字符级中文小模型，约 13.9M 参数，单轮对话）和 AI 对话模块（调用 DeepSeek API）。愿它们安息。

### 2026.11.6

调整部分配置，**启用音乐播放器**，上传了几首歌。

### 2026.11.8

新建图片压缩脚本，将**相册图片批量压缩**为 `.webp`，明显加快加载速度。

主页将系列文章折叠为单个块，避免单个系列占用过多空间。

Nginx 为 `location /` 设置 `Cache-Control: no-cache, must-revalidate`，避免浏览器复用旧 HTML 引用已删除的 CSS/JS；`/_astro/`、`/gallery/` 仍走长缓存。

### 2026.11.10

**启用动态功能。**

更新关于页文案。

微调按钮，移除界面上的 RSS 入口。

### 2026.11.15 - 11.16

**启用评论功能（Artalk），并开启博客访问量统计。**

留言板和每篇文章各有独立评论区。评论需填写有效邮箱（Artalk 默认要求，可在后台调整），主要用于匹配头像和接收回复通知。

自建 Umami，在后台追踪访问数据。由于站点静态性，目前站点显示的访问量更新时机是每次手动`pnpm build`构建，故**访问量更新依赖手动操作**，不够及时，有一定的缺陷。

调整首页轮播语句。

### 2026.11.21

删除了项目内一些不使用的模板功能，删除了除中英俄外的语言包，对“站点统计”标签做了小改动。

### 2026.11.29

新增bilibili视频卡片，与模板内的github卡片格式相仿。展示封面、标题、UP主、播放/点赞/收藏量与发布日期。点击卡片跳转 B 站对应视频。数据由 `pnpm bilibili-cards` 在本地抓取并缓存在 `src/constants/bilibili-data.json`，需随文章上传到服务器。

代码形如： `::bilibili{bvid="BV..."}` 

示例：

::bilibili{bvid="BV1Rv4y1w7hA"}

### 2026.12.8

发现 Umami 后台出现凌晨的国内访问，排查后当时判断为扫描器记录混入（**12.10 修正：其中一部分其实是时区偏移造成的错觉**），做了三处处理：

- **404 页不再注入统计脚本**：`Layout` / `MainGridLayout` 新增 `enableAnalytics` 开关（默认开启），`404.astro` 传 `false`，一并覆盖 Umami / GA / Clarity / 51la。原因是扫描器请求 `.env`、`/wp-json` 这类不存在的路径时，Nginx 返回自定义 404 页，页面里的统计脚本被执行，凭空产生一条假访问。
- **屏蔽自己的访问**：浏览器控制台执行 `localStorage.setItem('umami.disabled', 1)`（Umami 官方支持，按站点生效，清除站点数据后需重设）
- **清理历史数据**：删除扫描器产生的事件 53 条与空会话 35 个；再按屏幕尺寸指纹（`1707x1067`、`1463x915`）删除自己的会话 27 个、事件 263 条，只保留真实访客记录。

### 2026.12.10

查出 Umami 时间整体早 8 小时的真正原因，并清掉残留的扫描器数据：

- **根因与修复**：Umami 写库提交的是 UTC 时刻，而数据库会话时区是 `Asia/Shanghai`，被当成本地时间解析，存储整体回退 8 小时；`TZ` 环境变量只管 Node 进程，管不到数据库连接。改为 `ALTER DATABASE umami SET timezone TO 'UTC'` 并重启后，写入时间与 `date` 一致，Realtime 恢复。
- **扫描器清理**：用 Nginx 日志的 UA 与库内时间对齐（库时间 = 真实时间 − 8 小时），再叠加设备指纹（`1600x1200`、`800x600`、`en-US`）交叉验证，删除 40 个机器人会话，剩余 40 个会话 / 52 条事件。
- **前端过滤**：统计脚本加 `data-domains` 限定主机名，并用 `data-before-send` 做设备指纹校验，丢弃 `navigator.webdriver`、伪造 Android UA 等无头浏览器上报。
- **文档**：修正 `docs/` 里「数据库时区应设为东八区」的错误建议，补上根因与验证步骤。

### 2026.12.18

**域名备案完成，站点从 `http://124.223.166.233` 切换到 `https://snowy.xz.cn`。**

- **域名与证书**：裸域为主址，`www` 与旧 IP 全部 301 到裸域；用 certbot 签发 Let's Encrypt 证书，`certbot.timer` 自动续期。
- **配置改动**：`siteConfig.site_url`、`analyticsConfig` 的 `scriptUrl`/`replaysScriptUrl`/`domains`、`commentConfig` 的 `artalk.server` 共三处硬编码同步换成 https，否则 HTTPS 页面会按混合内容拦掉统计脚本和评论区。
- **评论后端**：Artalk 从 8080 独立端口改为主站 443 的 `/comments/` 反代（`proxy_pass` 结尾斜杠剥前缀），云安全组与 `ufw` 的 8080 放行一并下线；`trusted_domains` 改为新域名，否则评论区 CORS 报错。
- **页脚**：补上 ICP 备案号与公安备案号，分别链回工信部与公安备案查询页。

### 2026.12.23

**第三轮 Umami 机器人清理，过滤手段从「UA 特征」推进到「环境指纹」。**

- **定位**：凌晨国内访问全部对上云主机代理池——同一 UA 轮换多个 IP（Mac Chrome 131）、2019 年的假 iPhone UA（`iPhone OS 13_2_3`，同 IP 先前发过 `zgrab`）、AWS 伪造 iOS 却报 `1920x1080`。
- **前端过滤**：`data-before-send` 补 iOS 一致性（触摸点、屏幕宽度）、WebGL 软件渲染器（SwiftShader / llvmpipe）与 `pointer: coarse` 校验，只在 UA 自称移动端时生效。
- **Nginx 收紧**：`/stats/api/send` 由「Origin/Referer 双空拦截」升级为「至少一个必须是本站」，并要求 `Accept-Language` 非空。
- **数据审核**：全量 17 条 iOS 会话判掉 16 条（`430x932` ×14、`430x739`、`390x664`），依据是同一分钟 6 个独立会话、同页秒级重复、跨天只打首页；仅保留 1 条广州微信 WebView。
- **取舍**：不拦截「移动端无来源直访首页」，避免误伤书签和手动输入网址的访客。
