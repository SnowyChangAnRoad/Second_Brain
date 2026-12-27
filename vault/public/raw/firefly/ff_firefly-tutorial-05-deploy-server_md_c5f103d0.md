---
id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
title: Firefly 博客搭建教程（五）：部署上线：云服务器 + Nginx
source_type: firefly
source_path: firefly-tutorial-05-deploy-server.md
source_hash: sha256:5722427eb565ff50dc35d2ab5c255d755919534c0e6ccefd341ceb350042690c
visibility: public
updated_at: '2026-11-07'
tags:
- 教程
- 部署
- Nginx
- Linux
status: active
supersedes: []
layer: raw
published_at: '2026-11-07'
description: 面向 Windows 用户的云服务器部署全流程：买服务器、SSH 登录、安装 Node/pnpm/Nginx、拉代码构建、配置 Nginx、验收、日常更新、备份回滚。
---


这一篇把博客真正放到公网上。你需要一台云服务器，最终会得到一个可以通过 IP 或域名访问的站点。

这是两条部署路线中的第一条。如果你暂时不想买服务器，请直接阅读第 6 篇的免费部署；两条路线**只需要选一条**。

本篇的命令分两类：

- 以 `PS>` 开头的，在你 Windows 电脑的 PowerShell 里执行
- 其余命令，在服务器的 SSH 终端里执行

## 5.1 买服务器、选系统、放行端口

### 服务器配置

| 项目 | 建议 |
| --- | --- |
| CPU / 内存 | 2 核 2 GB 起步；1 GB 也能跑，但构建容易内存不足 |
| 系统盘 | 40 GB 以上 |
| 操作系统 | Ubuntu 22.04 或 24.04 LTS（新手首选） |
| 地域 | 离你和主要读者近的机房 |
| 带宽 | 个人博客 1 到 3 Mbps 固定带宽足够 |

云厂商的选择不影响本教程，阿里云、腾讯云、华为云或其它厂商都可以。新用户通常有低价活动机。

> 使用公网 IP 直接访问**不需要域名备案**。只有绑定国内服务器域名时才涉及备案，第 7 篇会讲。

### 安全组放行端口

在云厂商控制台找到"安全组"或"防火墙"，放行：

| 端口 | 协议 | 用途 |
| --- | --- | --- |
| 22 | TCP | SSH 登录 |
| 80 | TCP | HTTP 访问 |
| 443 | TCP | 后续启用 HTTPS（可选） |

如果服务器系统自带 `ufw`，还需要在系统内放行：

```bash
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw status
```

CentOS / Rocky Linux 使用 `firewalld`：

```bash
sudo firewall-cmd --permanent --add-service=ssh
sudo firewall-cmd --permanent --add-service=http
sudo firewall-cmd --permanent --add-service=https
sudo firewall-cmd --reload
```

## 5.2 从 Windows 登录服务器

Windows 10/11 自带 SSH 客户端。先确认：

```powershell
PS> ssh -V
```

有版本输出即可。然后登录（把 `<服务器IP>` 换成你的公网 IP）：

```powershell
PS> ssh ubuntu@<服务器IP>
```

首次连接会提示是否信任主机指纹，输入 `yes` 回车。

### 用户名不对怎么办

不同云厂商的默认用户不同：

- 部分 Ubuntu 镜像：`ubuntu`
- 大多数国内镜像：`root`
- CentOS 系：可能是 `root` 或 `centos`

控制台一般会标注默认登录用户名。把命令里的 `ubuntu` 替换成实际用户名即可。如果使用 `root`：

```powershell
PS> ssh root@<服务器IP>
```

登录后验证：

```bash
whoami
```

确认当前用户和预期一致。

> 日常操作建议使用普通用户，只有安装软件、改 Nginx、重启服务时才加 `sudo`。如果你只有 `root`，命令可以不加 `sudo`，但操作要更谨慎。

## 5.3 在服务器安装运行环境

需要安装：Git、Node.js 22、pnpm、Nginx。

### Ubuntu / Debian

```bash
sudo apt update
sudo apt install -y git rsync nginx curl

curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
sudo apt install -y nodejs

sudo corepack enable
sudo corepack prepare pnpm@11.22.0 --activate
```

### CentOS / Rocky Linux / AlmaLinux

```bash
sudo dnf install -y git rsync nginx curl

curl -fsSL https://rpm.nodesource.com/setup_22.x | sudo bash -
sudo dnf install -y nodejs

sudo corepack enable
sudo corepack prepare pnpm@11.22.0 --activate
```

### 验证

```bash
node -v      # 必须 >= v22.23.0
pnpm -v      # 应为 11.22.0
nginx -v
git --version
```

### 内存只有 1 GB 时加 Swap

`pnpm build` 比较吃内存。如果服务器内存只有 1 GB，建议先加 2 GB Swap，否则构建可能被系统杀掉：

```bash
free -h

sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
free -h
```

## 5.4 拉取代码

### 准备目录

```bash
sudo mkdir -p /var/www/blog_firefly
sudo chown -R $(whoami):$(whoami) /var/www/blog_firefly
```

这样后续克隆、安装、构建都不需要 `sudo`。

### 浅克隆你的仓库

把 `<你的仓库地址>` 换成第 2 篇 Fork 后得到的地址：

```bash
git clone --depth 1 <你的仓库地址> /var/www/blog_firefly
cd /var/www/blog_firefly
git log --oneline -1
```

`--depth 1` 只下载最新提交，速度更快，占用空间更小。

### 克隆太慢的三个备选

1. **Gitee 导入**：在 Gitee 新建仓库 → 导入已有仓库 → 从 Gitee 克隆。
2. **下载压缩包**：在 GitHub 页面下载 ZIP，上传到服务器后解压。
3. **第三方加速地址**：临时使用 `ghproxy` 一类的前缀，地址可能失效。

### 确认代码完整

```bash
ls
```

应该看到 `package.json`、`astro.config.mjs`、`src`、`public`、`scripts` 等。

### 先改 site_url

`src/config/siteConfig.ts` 里的 `site_url` 必须改成最终访问地址。如果暂时只有 IP：

```ts
site_url: "http://<服务器IP>",
```

推荐在**本地改好并 push**，再在服务器更新，避免服务器和本地出现两份不同的配置。

服务器是浅克隆，更新方式不是普通的 `git pull`：

```bash
cd /var/www/blog_firefly
git branch --show-current          # 记下分支名，例如 main 或 master
git fetch --depth 1 origin <分支名>
git reset --hard FETCH_HEAD
```

## 5.5 上传不进 Git 的资源

如果你的相册、音乐文件没有提交进 Git，需要单独上传，否则构建出来的相册是空的、音乐会 404。

**不使用相册和音乐可以跳过本节。** 但请记得把 `siteConfig.pages.gallery` 设为 `false`。

### 在服务器创建目录

```bash
mkdir -p /var/www/blog_firefly/public/gallery
mkdir -p /var/www/blog_firefly/public/assets/music
```

### 在 Windows PowerShell 上传

```powershell
PS> scp -r .\public\gallery\* ubuntu@<服务器IP>:/var/www/blog_firefly/public/gallery/
PS> scp -r .\public\assets\music\* ubuntu@<服务器IP>:/var/www/blog_firefly/public/assets/music/
```

如果用户名是 `root`，把 `ubuntu@` 换掉。

上传后确认：

```bash
ls -R /var/www/blog_firefly/public/gallery | head
ls /var/www/blog_firefly/public/assets/music | head
```

> 相册和音乐体积通常较大，建议长期在本地或对象存储保留一份备份，它们不受 Git 保护。

## 5.6 构建

```bash
cd /var/www/blog_firefly
pnpm install --frozen-lockfile
pnpm build
```

`pnpm build` 会依次完成：

1. 生成图片占位数据（LQIP）
2. 生成静态页面到 `dist/`
3. 裁剪未使用的看板娘资源
4. 字体子集化
5. 生成 Pagefind 搜索索引

首次构建耗时较长，并且需要访问外网下载字体。出现 `No files found matching "**/*.md"` 的提示通常是正常的，它来自空的内容目录，不代表失败。

构建完成后检查：

```bash
ls dist/index.html
ls dist/posts
ls dist/pagefind
ls dist/gallery     # 仅在启用相册时检查
```

如果 `dist/index.html` 存在，说明构建成功。

## 5.7 配置 Nginx

### 写配置文件

```bash
sudo nano /etc/nginx/conf.d/blog_firefly.conf
```

写入下面内容，把 `<服务器IP>` 换成你的公网 IP：

```nginx
server {
    listen 80;
    server_name <服务器IP>;

    root /var/www/blog_firefly/dist;
    index index.html;
    charset utf-8;

    gzip on;
    gzip_comp_level 5;
    gzip_min_length 1024;
    gzip_types text/plain text/css application/javascript application/json application/xml image/svg+xml;

    location /_astro/ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    location /gallery/ {
        expires 30d;
        add_header Cache-Control "public";
    }

    location / {
        try_files $uri $uri/ =404;
    }

    error_page 404 /404.html;
    location = /404.html {
        internal;
    }
}
```

保存方法：`Ctrl + O` 回车确认，`Ctrl + X` 退出。

### 检查并启用

```bash
sudo nginx -t
sudo systemctl enable nginx
sudo systemctl reload nginx
```

`nginx -t` 必须显示 `syntax is ok` 和 `test is successful`，否则不要 reload，按报错行号检查。

### 80 端口被占用

如果已有默认站点占用 80 端口，移走它的启用链接即可：

```bash
sudo ls /etc/nginx/sites-enabled/
sudo rm /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl reload nginx
```

不要删除 `/etc/nginx/sites-available/` 下的文件，那只会在需要时重新启用。

## 5.8 线上验收

### 命令行检查

```bash
curl -I http://<服务器IP>/
curl -I http://<服务器IP>/posts/<你的第一篇文章>/
curl -I http://<服务器IP>/rss.xml
curl -I http://<服务器IP>/sitemap-index.xml
```

预期都返回 `HTTP/1.1 200 OK`。

再访问一个不存在的地址：

```bash
curl -I http://<服务器IP>/not-exist-page
```

预期返回 404，并显示自定义 404 页面。

### 浏览器逐项确认

- 首页能打开，文章卡片正常
- 文章详情页能打开，换行、表格、代码块正常
- 关于页正常
- 相册页正常（如果启用了）
- 搜索页能搜到文章
- 移动端页面正常
- 查看网页源码，canonical 链接是 `http://<服务器IP>/...`

## 5.9 日常更新流程

静态博客和传统博客最大的区别：**改了内容必须重新构建才会生效**。

### 推荐：Git 流程

在本地 Windows：

```powershell
PS> pnpm dev
PS> pnpm build
PS> git add .
PS> git commit -m "post: 新增文章"
PS> git push
```

在服务器：

```bash
cd /var/www/blog_firefly
rm -rf dist.bak
cp -a dist dist.bak
git fetch --depth 1 origin <分支名>
git reset --hard FETCH_HEAD
pnpm install --frozen-lockfile   # 依赖有变化时才需要
pnpm build
```

`dist.bak` 是上一版产物，出问题时可以快速回滚。

### 备选：直接上传文章

只改了几篇 Markdown 时，也可以跳过 Git：

```powershell
PS> scp -r .\src\content\posts\* ubuntu@<服务器IP>:/var/www/blog_firefly/src/content/posts/
```

然后在服务器执行：

```bash
cd /var/www/blog_firefly
pnpm build
```

注意：`scp` 不会删除服务器上多出来的旧文章。删除文章需要手动删服务器文件，或在服务器上执行 `git reset --hard`。

### 其他更新

| 修改内容 | 操作 |
| --- | --- |
| 新增相册图片 | 上传到 `public/gallery/<相册id>/`，再 `pnpm build` |
| 修改站点配置 | 本地改好 push，服务器 `git fetch` 后 `pnpm build` |
| 修改依赖 | 服务器 `pnpm install --frozen-lockfile` 后再构建 |
| 删除文章 | 删除对应 `.md`，服务器同步后重新构建 |
| 修改相册名称或封面 | 改 `src/config/galleryConfig.ts`，同步后重新构建 |

## 5.10 备份与回滚

### 备份

```bash
cd /var/www/blog_firefly

# 相册原图，最重要（未启用相册可跳过）
tar -czf ~/firefly-gallery-$(date +%F).tar.gz public/gallery

# 上一版构建产物（先删旧备份，避免 dist 被复制成 dist.bak/dist）
rm -rf dist.bak
cp -a dist dist.bak

# Nginx 配置
sudo cp /etc/nginx/conf.d/blog_firefly.conf ~/firefly-nginx-$(date +%F).conf
```

建议把压缩包下载到本地电脑保存。

### 回滚构建产物

新构建页面异常时：

```bash
cd /var/www/blog_firefly
rm -rf dist
mv dist.bak dist
sudo systemctl reload nginx
```

### 回滚代码

浅克隆默认只有最新一次提交，`git log` 看不到更早的历史。需要先拉取更多历史：

```bash
cd /var/www/blog_firefly
git fetch --deepen=20 origin <分支名>
git log --oneline -5
git checkout <上一个正常提交>
pnpm install --frozen-lockfile
pnpm build
```

如果只想快速恢复页面，优先用上一节的 `dist.bak` 回滚产物，不必改代码版本。

## 5.11 三条红线

1. **禁止在服务器执行 `git clean -fdx`。** 它会删除未入库的相册原图和音乐文件。
2. **不要直接修改 `dist/`。** `dist/` 是构建产物，下次构建会被覆盖。要改内容就改 `src/`，然后重新构建。
3. **相册和音乐如果没有入库，就不受 Git 保护。** 换服务器、重装系统、清理仓库前，务必先备份这两类文件。

## 5.12 常见问题

| 现象 | 排查方向 |
| --- | --- |
| 首页 502 或无法连接 | Nginx 是否启动、安全组和系统防火墙是否放行 80 |
| 首页 404 | Nginx `root` 是否指向 `dist`，`dist/index.html` 是否存在 |
| 相册为空或封面 404 | 图片是否上传成功，上传后是否重新构建 |
| 图片 403 | 目录权限，确保 Nginx 用户可读 |
| 新文章不显示 | 是否同步到服务器，是否重新执行 `pnpm build` |
| 搜索无结果 | 是否执行了完整 `pnpm build`，而不是只跑 `astro build` |
| `pnpm build` 被杀 | 内存不足，加 Swap 或升级服务器 |
| 样式错乱 | 是否直接改了 `dist/`，或浏览器缓存未刷新 |
| 字体下载失败 | 服务器访问字体 CDN 临时失败，重试即可 |

## 5.13 本篇检查清单

- [ ] 服务器已创建，系统为 Ubuntu 22.04/24.04 或同级别发行版
- [ ] 安全组和系统防火墙已放行 22、80
- [ ] 能从 Windows 用 `ssh` 登录服务器
- [ ] Node >= 22.23.0、pnpm 11.22.0、Nginx 均已安装
- [ ] 代码已克隆到 `/var/www/blog_firefly`
- [ ] `site_url` 已改为最终访问地址
- [ ] 相册、音乐已按需上传
- [ ] `pnpm install --frozen-lockfile` 和 `pnpm build` 成功
- [ ] Nginx 配置通过 `nginx -t` 并已 reload
- [ ] 首页、文章页、RSS、Sitemap、404 均验证通过
- [ ] 已做第一份相册备份

## 5.14 下一篇做什么

服务器路线到这里就完成了。下一篇讲另一条路线：**免费托管**。

如果你已经成功上线，第 6 篇可以作为了解；如果你还没买服务器，或者想给博客多一个备用部署方式，第 6 篇会带你在不花钱的情况下把站点发布到 Vercel 或 Cloudflare Pages。
