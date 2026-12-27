---
id: ff_firefly-tutorial-08-faq_md_449398c7
title: Firefly 博客搭建教程（八）：常见问题 FAQ
source_type: firefly
source_path: firefly-tutorial-08-faq.md
source_hash: sha256:bdf3d5d3a393479ff098ed1980f6146d484acfe399fdca371b9b73dffa72403c
visibility: public
updated_at: '2026-11-07'
tags:
- 教程
- 博客
- FAQ
- 排错
status: active
supersedes: []
layer: raw
published_at: '2026-11-07'
description: 搭建过程中最常见的报错与异常汇总：安装、构建、404、样式错乱、图片 403、搜索无结果、字体下载失败、部署与相册恢复。
---


这是系列教程的最后一篇。前面七篇按顺序操作，大部分情况都能顺利完成；这一篇按"现象"组织，遇到问题时直接查对应章节。

## 8.1 排查问题的通用顺序

遇到异常时，先按下面的顺序缩小范围：

1. **确认命令**：你敲的是 `pnpm` 还是 `npm`？是在项目根目录执行吗？
2. **确认版本**：`node -v` 是否 >= 22.23.0，`pnpm -v` 是否为 11.22.0。
3. **确认本地**：`pnpm dev` 能看到问题吗？还是只有线上有问题？
4. **确认构建**：`pnpm build` 能通过吗？完整报错是什么？
5. **确认同步**：改的文件是否真的推送/上传到线上，是否重新构建了？

很多"线上不生效"的问题，最后都发现是**没有重新构建**或**文件没有同步**。

## 8.2 安装与依赖

| 现象 | 原因 | 处理方式 |
| --- | --- | --- |
| `'git' 不是内部或外部命令` | 安装后没有重开终端 | 关闭所有终端重开，或重启电脑 |
| `'node' 不是内部或外部命令` | Node 没装好或 PATH 异常 | 重新安装 Node 22 LTS，装完重开终端 |
| `'pnpm' 不是内部或外部命令` | 没有启用 Corepack | 执行 `corepack enable` 和 `corepack prepare pnpm@11.22.0 --activate`；仍不行用 `npm i -g pnpm@11.22.0` |
| `ERR_PNPM_UNSUPPORTED_ENGINE` | Node 版本低于 22.23.0 | 升级 Node |
| 安装时报 `only-allow pnpm` | 用了 npm 或 yarn | 删除 `node_modules`，改用 `pnpm install` |
| `pnpm install` 很慢或超时 | 网络访问默认源不稳定 | `pnpm config set registry https://registry.npmmirror.com` 后重试 |
| `corepack enable` 权限不足 | Windows 需要管理员权限 | 用管理员终端执行 |
| PowerShell 提示"禁止运行脚本" | 执行策略过严 | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`，重开终端 |

## 8.3 本地预览

| 现象 | 原因 | 处理方式 |
| --- | --- | --- |
| 页面空白 | 开发服务器还在启动，或编译报错 | 看终端输出；等几秒刷新 |
| 端口 4321 被占用 | 其他程序占用 | `pnpm dev --port 4322` |
| 修改后页面没变化 | 浏览器缓存或改错文件 | `Ctrl + F5` 强制刷新，确认文件路径 |
| 搜索页搜不到文章 | Pagefind 索引只在构建后生成 | 执行 `pnpm build`，用 `pnpm preview` 预览 |
| 草稿文章出现在列表 | 开发模式会显示草稿 | 正常现象，正式构建会排除 |
| 图片全部裂开 | 模板资源不完整 | 重新克隆或重新解压模板 |

## 8.4 构建失败

### 8.4.1 先看完整报错

```powershell
pnpm build
```

不要只看最后一行。向上找第一条 `Error` 或 `InvalidContentEntryDataError`，那通常才是根因。

辅助检查：

```powershell
pnpm check
pnpm type-check
```

### 8.4.2 常见构建错误

| 报错 | 原因 | 处理方式 |
| --- | --- | --- |
| `InvalidContentEntryDataError` | frontmatter 缺字段或类型错误 | 补齐 `title`、`published`，检查日期格式 |
| `Required` | 必填字段缺失 | 对照第 4 篇字段表补齐 |
| 日期相关报错 | `published` 加了引号或格式错误 | 写成 `2026-11-07`，不加引号 |
| 语法错误 | 配置文件少逗号、多逗号、引号不配对 | 按报错行号检查 |
| `CannotFetchFontFile` | 访问字体 CDN 失败 | 重试；持续失败检查网络或改用本地字体 |
| 内存不足、进程被杀 | 图片太多或服务器内存太小 | 加 Swap、减少 `src/assets` 图片、临时关闭 OG 图 |
| 构建超时 | 首次构建需要下载大量资源 | 重试；精简图片；换网络环境 |

### 8.4.3 内存不足的处理

**服务器加了 Swap 后仍然被杀：**

```bash
free -h
```

如果可用内存和 Swap 都接近耗尽，说明构建确实吃紧。可以：

- 减少 `src/assets` 下的图片数量
- 临时关闭 OG 图生成：`siteConfig.post.generateOgImages = false`
- 升级服务器配置

**本地电脑构建很慢**：属于正常现象。完整构建包含 LQIP、字体子集和 Pagefind，比 `pnpm dev` 慢很多。

### 8.4.4 构建输出里的正常警告

下面的提示**不是错误**：

```text
No files found matching "**/*.md" in directory "src/content/dynamic"
No files found matching "**/*.{md,mdx}" in directory "src/content/projects"
```

它表示这两个内容目录是空的。只要 `dist/index.html` 生成成功，就可以忽略。

## 8.5 页面 404、样式错乱、图片 403

### 8.5.1 页面 404

| 场景 | 原因 | 处理方式 |
| --- | --- | --- |
| 整站 404 | Nginx `root` 指错，或 `dist/index.html` 不存在 | 检查 Nginx 配置和构建产物 |
| 只有新文章 404 | 文件没同步，或没有重新构建 | 上传/推送后执行 `pnpm build` |
| 链接少尾斜杠导致异常 | 站点使用 `trailingSlash: "always"` | 站内链接带 `/`，例如 `/posts/hello/` |
| GitHub Pages 资源 404 | 项目页带子路径，`base` 没配置 | 改用 Vercel/Cloudflare，或正确配置 `base` |
| 关闭的页面返回 404 | `pages` 开关为 `false` | 这是预期行为，需要就改成 `true` |

### 8.5.2 样式错乱

| 原因 | 处理方式 |
| --- | --- |
| 直接修改了 `dist/` | 改 `src/`，重新构建 |
| 浏览器缓存了旧 CSS | 强制刷新，或换无痕窗口 |
| Nginx 缓存了旧资源 | 检查 `/_astro/` 的缓存配置 |
| 构建不完整 | 重新执行 `pnpm build` |
| 部署了错误的产物目录 | 确认发布的是 `dist/` |

### 8.5.3 图片 403

| 原因 | 处理方式 |
| --- | --- |
| 文件权限不足 | 确保 Nginx 运行用户能读构建产物：`sudo chmod -R a+rX dist/gallery` |
| 目录不存在 | 检查 `public/gallery/<相册id>/` 是否真的上传了 |
| 外部图片防盗链 | 在 `siteConfig.imageOptimization.noReferrerDomains` 添加域名 |
| 图片路径大小写不一致 | Linux 区分大小写，改成与文件完全一致 |

## 8.6 新文章不显示、搜索无结果

### 8.6.1 新文章不显示

按顺序检查：

1. 文件是否在 `src/content/posts/` 下？
2. `draft` 是否为 `true`？
3. `published` 是否是合法日期？
4. 是否执行了 `pnpm build`？
5. 线上：文件是否同步到服务器/仓库，平台是否重新构建？
6. 首页是否被分页挤到第 2 页？

### 8.6.2 搜索无结果

| 场景 | 原因 | 处理方式 |
| --- | --- | --- |
| 本地开发时搜不到 | 开发模式没有 Pagefind 索引 | 正常现象 |
| 构建后仍搜不到 | 只跑了 `astro build` | 执行完整 `pnpm build` |
| 线上搜不到 | 平台构建命令不是 `pnpm build` | 在平台设置里改成 `pnpm build` |
| 只有部分文章搜不到 | 文章是草稿或被加密 | 检查 `draft` 和 `password` |

## 8.7 字体下载失败

报错里出现：

```text
CannotFetchFontFile
```

说明构建时访问字体 CDN 失败。处理顺序：

1. 重新执行 `pnpm build`，多数是临时网络问题。
2. 检查本机或服务器的网络、代理、DNS。
3. 如果长期失败，改用本地字体：
   - 把字体文件放到 `public/assets/fonts/`
   - 在 `fontConfig.ts` 的 `fontsList` 添加 `provider: "local"` 的定义
   - 在 `selected` 或区域字段引用对应的 `cssVariable`
4. 修改字体配置后重启 `pnpm dev`。

## 8.8 部署相关问题

### 8.8.1 云服务器

| 现象 | 排查顺序 |
| --- | --- |
| 首页 502 / 无法连接 | `sudo systemctl status nginx` → 安全组 80 → `ufw status` |
| 首页 404 | Nginx `root` 是否为 `/var/www/blog_firefly/dist` → `ls dist/index.html` |
| 修改后线上不变 | 是否 `git fetch` + `git reset` → 是否 `pnpm build` |
| `git pull` 冲突 | 用第 5 篇的浅拉取方式 `git fetch --depth 1` + `git reset --hard FETCH_HEAD` |
| 相册、音乐 404 | 文件是否上传 → 是否重新构建 |
| 图片 403 | 文件权限 → Nginx 用户可读 |
| 服务器磁盘满 | `df -h`，清理旧 `dist.bak` 和临时文件 |

查看 Nginx 日志：

```bash
sudo tail -n 50 /var/log/nginx/error.log
sudo tail -n 50 /var/log/nginx/access.log
```

### 8.8.2 免费托管

| 现象 | 排查顺序 |
| --- | --- |
| 构建失败 | 平台 Deployments → 查看完整日志 |
| 构建成功但页面 404 | Output Directory 是否为 `dist` |
| 相册为空、音乐 404 | 文件是否提交进 Git，是否 push 成功 |
| RSS 指向旧地址 | `site_url` 是否改成免费域名 |
| 搜索无结果 | Build Command 是否为 `pnpm build` |
| Cloudflare 构建异常 | 是否误设了 `CF_WORKERS` 环境变量 |
| Node 版本过低 | Vercel 设置 Node 22.x；Cloudflare 设置 `NODE_VERSION=22` 和 `PNPM_VERSION=11.22.0` |
| 文件过大推送失败 | GitHub 单文件上限 100 MB，压缩或改用图床 |
| 构建超时 | 减少图片，临时关闭 OG 图生成 |

## 8.9 域名与 HTTPS

| 现象 | 原因 | 处理方式 |
| --- | --- | --- |
| 域名打不开 | DNS 未生效或记录错误 | `ping your-domain.com`，检查 A/CNAME 记录 |
| 打开是旧站点 | 浏览器或 CDN 缓存 | 强制刷新，等待 DNS 缓存过期 |
| certbot 失败 | 80 端口不可用或域名未解析 | 放行 80，确认解析生效后重试 |
| HTTPS 能开但资源混合内容 | `site_url` 还是 `http://` | 改成 `https://` 并重新构建 |
| 国内服务器绑定域名无法访问 | 未完成 ICP 备案 | 完成备案，或改用海外服务器/免费托管 |
| 分享卡片图片不更新 | OG 图缓存或 `site_url` 未改 | 重新构建，检查 canonical 和 OG 地址 |

## 8.10 相册被 `git clean -fdx` 删除后怎么救

这是最危险的操作之一。先说结论：

- 如果相册没有入库（服务器路线的默认做法），`public/gallery` 不在 Git 里，`git checkout`、`git restore` 都**无法恢复**
- `git clean -fdx` 删除的是未跟踪文件，Linux 上没有回收站
- 能恢复的前提是：你有备份

### 恢复顺序

1. **服务器备份**：检查 `~/firefly-gallery-*.tar.gz`：

```bash
ls ~/firefly-gallery-*.tar.gz
```

解压恢复（把文件名换成 `ls` 实际列出的那个）：

```bash
cd /var/www/blog_firefly
tar -xzf ~/firefly-gallery-2026-11-07.tar.gz
pnpm build
```

2. **本地电脑副本**：如果本地 `public/gallery` 还有一份，用 `scp` 重新上传：

```powershell
PS> scp -r .\public\gallery\* ubuntu@<服务器IP>:/var/www/blog_firefly/public/gallery/
```

3. **对象存储或网盘**：从云端备份下载后重新上传。

4. **都没有**：文件无法通过 Git 或命令恢复，只能从原始照片重新整理。

### 如何避免再次发生

- 给 `public/gallery` 做定期压缩备份，并下载到本地
- 音乐目录 `public/assets/music` 同样处理
- 在服务器上永远不要执行 `git clean -fdx`
- 清理磁盘前先确认目录是否被 Git 跟踪

## 8.11 求助时该提供什么信息

如果自己排查不出来，向别人求助时请一次性提供：

1. **你在做什么**：哪一篇教程、哪一步、执行的完整命令
2. **环境信息**：

```powershell
node -v
pnpm -v
git --version
```

3. **完整报错**：从第一条 `Error` 到最后一行，不要只截一句话
4. **改过什么**：最近修改了哪个文件，改前是什么样
5. **问题范围**：本地 `pnpm dev` 有问题，还是只有线上有问题
6. **线上信息**（如果相关）：Nginx 配置、平台构建日志、浏览器控制台报错

信息越完整，越容易一次定位。

## 8.12 最后的提醒

回顾整个系列，最容易出问题的其实不是技术，而是这三件事：

1. **改了内容没有重新构建**
2. **文件没有同步到线上**
3. **执行了危险命令，或者没有备份**

记住三条红线：

- 不在服务器执行 `git clean -fdx`
- 不直接修改 `dist/`
- 相册和音乐要单独备份

做到这三点，剩下的问题基本都能按本篇的表格解决。

系列教程到这里结束。祝你的博客写得长久、用得顺手。
