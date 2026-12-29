---
id: wiki_public_ff_firefly-tutorial-07-advanced_md_78cd29d1
title: Firefly 博客搭建教程（七）：进阶（按需选学）（编译）
source_type: wiki
source_path: firefly-tutorial-07-advanced.md
source_hash: sha256:231dd3ba0f306b084907c23ff842c7a920091bca1305590ffcb4c773283d50cb
visibility: public
updated_at: '2026-11-07'
tags:
- 教程
- 博客
- 进阶
- 配置
status: active
supersedes: []
layer: wiki
summary: 本文是 Firefly 博客搭建教程的进阶可选功能合集，介绍绑定域名与启用 HTTPS、相册、本地音乐播放器、评论系统与访问统计、背景壁纸、字体和特效等配置方法，并给出统一验证与检查清单。
entities:
- Firefly
- Nginx
- certbot
- Vercel
- Cloudflare Pages
- GitHub
- Giscus
- GitHub Discussions
- Google Analytics
- Microsoft Clarity
- Umami
- 51la
- Meting API
- 网易云
extra:
  m3:
    version: 1
    raw_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
    fingerprint: sha256:ce164a923817866e13526a331caf9011a9334c151b2f43d1dbcb4a60f05d89d0
    facts:
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 域名绑定
      - 云服务器 + Nginx 部署方式
      - HTTPS 证书申请方式
      - 手动申请证书
      - 云服务器 + Nginx 部署方式需要手动申请 HTTPS 证书。
      - null
      - null
      - '| 云服务器 + Nginx | DNS + Nginx + certbot | 手动申请证书 |'
      fact:
        fact_id: fact_c29aae8253d7f211fa30e938634d1ae91760d78b3fa10ba0f1a9e10af910ec46
        topic: 域名绑定
        subject: 云服务器 + Nginx 部署方式
        predicate: HTTPS 证书申请方式
        object: 手动申请证书
        statement: 云服务器 + Nginx 部署方式需要手动申请 HTTPS 证书。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: '| 云服务器 + Nginx | DNS + Nginx + certbot | 手动申请证书 |'
        evidence_anchor: L12-L12
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 域名绑定
      - Vercel 部署方式
      - HTTPS 证书签发方式
      - 自动
      - Vercel 部署方式的 HTTPS 证书会自动签发。
      - null
      - null
      - '| Vercel | 项目设置 → Domains | 自动 |'
      fact:
        fact_id: fact_1398974d4570ac66f150134137cd80ba7b0cb67146c7f8b9f09afdb724a7945c
        topic: 域名绑定
        subject: Vercel 部署方式
        predicate: HTTPS 证书签发方式
        object: 自动
        statement: Vercel 部署方式的 HTTPS 证书会自动签发。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: '| Vercel | 项目设置 → Domains | 自动 |'
        evidence_anchor: L13-L13
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 域名绑定
      - Cloudflare Pages 部署方式
      - HTTPS 证书签发方式
      - 自动
      - Cloudflare Pages 部署方式的 HTTPS 证书会自动签发。
      - null
      - null
      - '| Cloudflare Pages | 项目设置 → Custom domains | 自动 |'
      fact:
        fact_id: fact_753b5574ae6dcdfd66cac8ab8aaa624682507ab1d913a70ecd9732fb08ee8508
        topic: 域名绑定
        subject: Cloudflare Pages 部署方式
        predicate: HTTPS 证书签发方式
        object: 自动
        statement: Cloudflare Pages 部署方式的 HTTPS 证书会自动签发。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: '| Cloudflare Pages | 项目设置 → Custom domains | 自动 |'
        evidence_anchor: L14-L14
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 域名绑定
      - Firefly 博客
      - 绑定域名后需修改的配置项
      - site_url
      - 无论采用哪种部署方式，绑定域名后都要回到 src/config/siteConfig.ts 修改 site_url。
      - null
      - null
      - 无论哪种方式，最后都要回到 `src/config/siteConfig.ts` 修改：
      fact:
        fact_id: fact_3a7ae785fad061ed8549695e5d1ab92f8a616a1c4f9b01b3998833fc68191184
        topic: 域名绑定
        subject: Firefly 博客
        predicate: 绑定域名后需修改的配置项
        object: site_url
        statement: 无论采用哪种部署方式，绑定域名后都要回到 src/config/siteConfig.ts 修改 site_url。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: 无论哪种方式，最后都要回到 `src/config/siteConfig.ts` 修改：
        evidence_anchor: L16-L16
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 域名绑定
      - Firefly 博客
      - 修改 site_url 后的必要操作
      - 重新构建
      - 修改 site_url 后必须重新构建，否则 RSS、Sitemap、canonical 仍指向旧地址。
      - null
      - null
      - 改完必须重新构建，否则 RSS、Sitemap、canonical 仍然指向旧地址。
      fact:
        fact_id: fact_ea6bda9c82dd5b595004c1ed5734e3b1e68988ef9a676f0eabda24d0ea8e001a
        topic: 域名绑定
        subject: Firefly 博客
        predicate: 修改 site_url 后的必要操作
        object: 重新构建
        statement: 修改 site_url 后必须重新构建，否则 RSS、Sitemap、canonical 仍指向旧地址。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: 改完必须重新构建，否则 RSS、Sitemap、canonical 仍然指向旧地址。
        evidence_anchor: L22-L22
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 域名绑定
      - 中国大陆服务器绑定域名
      - 备案要求
      - 需要 ICP 备案
      - 使用中国大陆服务器并绑定域名时，需要先完成 ICP 备案。
      - null
      - null
      - 如果使用中国大陆的服务器，并且要绑定域名，需要先完成 ICP 备案。
      fact:
        fact_id: fact_86dbfeedf65b4fb7678bf1d6fe43d8915b1df20187e74d9469448dc6da1a474d
        topic: 域名绑定
        subject: 中国大陆服务器绑定域名
        predicate: 备案要求
        object: 需要 ICP 备案
        statement: 使用中国大陆服务器并绑定域名时，需要先完成 ICP 备案。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: 如果使用中国大陆的服务器，并且要绑定域名，需要先完成 ICP 备案。
        evidence_anchor: L26-L26
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 域名绑定
      - 中国大陆服务器仅使用公网 IP 访问
      - 备案要求
      - 不涉及备案
      - 中国大陆服务器只使用公网 IP 访问时不涉及备案。
      - null
      - null
      - 只使用公网 IP 访问不涉及备案。
      fact:
        fact_id: fact_2c78e825d08f813a400dca01fded2ee033ede83e3346370292d0a43aa28c9697
        topic: 域名绑定
        subject: 中国大陆服务器仅使用公网 IP 访问
        predicate: 备案要求
        object: 不涉及备案
        statement: 中国大陆服务器只使用公网 IP 访问时不涉及备案。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: 只使用公网 IP 访问不涉及备案。
        evidence_anchor: L26-L26
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 域名绑定
      - 海外服务器、Vercel、Cloudflare Pages
      - 备案要求
      - 不需要备案
      - 海外服务器、Vercel 和 Cloudflare Pages 不需要备案。
      - null
      - null
      - 海外服务器、Vercel、Cloudflare Pages 不需要备案。
      fact:
        fact_id: fact_5c77e8dd4e4f9dc2e3f9f3588c08e87ce422055186f69b3f19a71c6911743d39
        topic: 域名绑定
        subject: 海外服务器、Vercel、Cloudflare Pages
        predicate: 备案要求
        object: 不需要备案
        statement: 海外服务器、Vercel 和 Cloudflare Pages 不需要备案。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: 海外服务器、Vercel、Cloudflare Pages 不需要备案。
        evidence_anchor: L28-L28
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 域名绑定
      - 云服务器 Nginx 配置
      - 需要修改的配置项
      - server_name
      - 云服务器路线修改 Nginx 配置时只修改 server_name 这一行，其余 gzip、缓存和 404 配置保持不动。
      - null
      - null
      - 打开 `/etc/nginx/conf.d/blog_firefly.conf`，**只修改 `server_name` 这一行**，其余 gzip、缓存和
        404 配置保持不动：
      fact:
        fact_id: fact_7c4a5bd1c53e0bf669ddea07625c4e5e41b8cd9eff850b7976ff9746c5cbe9ac
        topic: 域名绑定
        subject: 云服务器 Nginx 配置
        predicate: 需要修改的配置项
        object: server_name
        statement: 云服务器路线修改 Nginx 配置时只修改 server_name 这一行，其余 gzip、缓存和 404 配置保持不动。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: 打开 `/etc/nginx/conf.d/blog_firefly.conf`，**只修改 `server_name`
          这一行**，其余 gzip、缓存和 404 配置保持不动：
        evidence_anchor: L45-L45
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 相册功能
      - Firefly 相册页
      - 开启配置项
      - 'gallery: true'
      - '在 src/config/siteConfig.ts 的 pages 中确认 gallery: true 即可开启相册页。'
      - null
      - null
      - '在 `src/config/siteConfig.ts` 的 `pages` 中确认：


        ```ts

        gallery: true,

        ```'
      fact:
        fact_id: fact_70b26efd80c0721a27e2569090129ff9faefd99566837ab43910ee88cf6ae416
        topic: 相册功能
        subject: Firefly 相册页
        predicate: 开启配置项
        object: 'gallery: true'
        statement: '在 src/config/siteConfig.ts 的 pages 中确认 gallery: true 即可开启相册页。'
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: '在 `src/config/siteConfig.ts` 的 `pages` 中确认：


          ```ts

          gallery: true,

          ```'
        evidence_anchor: L106-L110
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 相册功能
      - Firefly 相册图片
      - 存放目录
      - public/gallery/<相册id>/
      - 所有相册图片都放在 public/gallery/<相册id>/ 目录下。
      - null
      - null
      - '所有相册图片都放在：


        ```text

        public/gallery/<相册id>/

        ```'
      fact:
        fact_id: fact_9f3253a6569b396f1691c09621365eba7a773cad9d9bc5685519ebaa576f8a7e
        topic: 相册功能
        subject: Firefly 相册图片
        predicate: 存放目录
        object: public/gallery/<相册id>/
        statement: 所有相册图片都放在 public/gallery/<相册id>/ 目录下。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: '所有相册图片都放在：


          ```text

          public/gallery/<相册id>/

          ```'
        evidence_anchor: L114-L118
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 相册功能
      - Firefly 相册图片
      - 支持的格式
      - jpg、png、webp、avif、gif
      - 相册图片支持 jpg、png、webp、avif 和 gif 格式。
      - null
      - null
      - '- 支持 `jpg`、`png`、`webp`、`avif`、`gif`'
      fact:
        fact_id: fact_d58a30f6b75db9c1d9e2fb8ff3147bd38429f5182d969a909ed7e2fc1b818006
        topic: 相册功能
        subject: Firefly 相册图片
        predicate: 支持的格式
        object: jpg、png、webp、avif、gif
        statement: 相册图片支持 jpg、png、webp、avif 和 gif 格式。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: '- 支持 `jpg`、`png`、`webp`、`avif`、`gif`'
        evidence_anchor: L131-L131
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 相册功能
      - Firefly 相册封面
      - 优先级
      - 配置 cover > 目录 cover.* > 第一张图片
      - 相册封面优先级为配置里的 cover 高于目录下的 cover.*，目录下的 cover.* 高于第一张图片。
      - null
      - null
      - '- 封面优先级：配置里的 `cover` > 目录下的 `cover.*` > 第一张图片'
      fact:
        fact_id: fact_dd49ec444ed3a1df8d99c89babb4141cafdb49ff5b59664c658ce307a9d31c3e
        topic: 相册功能
        subject: Firefly 相册封面
        predicate: 优先级
        object: 配置 cover > 目录 cover.* > 第一张图片
        statement: 相册封面优先级为配置里的 cover 高于目录下的 cover.*，目录下的 cover.* 高于第一张图片。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: '- 封面优先级：配置里的 `cover` > 目录下的 `cover.*` > 第一张图片'
        evidence_anchor: L133-L133
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 相册功能
      - Firefly 相册图片
      - 排序方式
      - 按文件名排序
      - 相册图片会按文件名排序，建议使用 01-xxx.jpg 这种命名。
      - null
      - null
      - '- 图片会按文件名排序，建议用 `01-xxx.jpg` 这种命名'
      fact:
        fact_id: fact_d248459794bb2440a5de47ead1d9a7740f55044272a4a6f5c91cc83d0683bb8c
        topic: 相册功能
        subject: Firefly 相册图片
        predicate: 排序方式
        object: 按文件名排序
        statement: 相册图片会按文件名排序，建议使用 01-xxx.jpg 这种命名。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: '- 图片会按文件名排序，建议用 `01-xxx.jpg` 这种命名'
        evidence_anchor: L134-L134
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 相册功能
      - Firefly 相册配置
      - 必填字段
      - id、name
      - 相册配置中 id 和 name 是必填字段。
      - null
      - null
      - '| `id` | 是 | 相册目录名和 URL 标识 |

        | `name` | 是 | 相册显示名称 |'
      fact:
        fact_id: fact_0b201e0ef6c37249c8a0457662977b1aeca1408549dda1fc9b624bb4dc98b23a
        topic: 相册功能
        subject: Firefly 相册配置
        predicate: 必填字段
        object: id、name
        statement: 相册配置中 id 和 name 是必填字段。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: '| `id` | 是 | 相册目录名和 URL 标识 |

          | `name` | 是 | 相册显示名称 |'
        evidence_anchor: L161-L162
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 相册功能
      - Firefly 相册 password 字段
      - 适用场景
      - 页面级访问控制
      - password 属于页面级访问控制，适合不想被随手翻到的照片，不适合存放真正敏感的内容。
      - null
      - null
      - '`password` 属于页面级访问控制，适合"不想被随手翻到"的照片，不适合存放真正敏感的内容。'
      fact:
        fact_id: fact_912b0ef153c6bd6a3d291818c51b5ee61caff14cbb6d769d27df8c692093d59d
        topic: 相册功能
        subject: Firefly 相册 password 字段
        predicate: 适用场景
        object: 页面级访问控制
        statement: password 属于页面级访问控制，适合不想被随手翻到的照片，不适合存放真正敏感的内容。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: '`password` 属于页面级访问控制，适合"不想被随手翻到"的照片，不适合存放真正敏感的内容。'
        evidence_anchor: L171-L171
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 相册功能
      - Firefly 相册图片
      - 优化建议
      - 压缩为 WebP 且单张 1 MB 以内
      - 上传前建议把图片压缩成 WebP，单张控制在 1 MB 以内，不要直接放相机原图。
      - null
      - null
      - '- 上传前压缩成 WebP，单张控制在 1 MB 以内

        - 不要直接放相机原图'
      fact:
        fact_id: fact_dd743d8624b72d4c5a51155c580afc030938e35b576e8d8d36df5d285fc9db8f
        topic: 相册功能
        subject: Firefly 相册图片
        predicate: 优化建议
        object: 压缩为 WebP 且单张 1 MB 以内
        statement: 上传前建议把图片压缩成 WebP，单张控制在 1 MB 以内，不要直接放相机原图。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: '- 上传前压缩成 WebP，单张控制在 1 MB 以内

          - 不要直接放相机原图'
        evidence_anchor: L193-L194
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 相册功能
      - Firefly 相册
      - 建议图片数量
      - 20 到 40 张
      - 一个相册以 20 到 40 张图片为宜。
      - null
      - null
      - '- 一个相册 20 到 40 张为宜'
      fact:
        fact_id: fact_3a08dacc1ccf71e841fb98beb1dc0f4beccd2e03263947775be2ec422326cf40
        topic: 相册功能
        subject: Firefly 相册
        predicate: 建议图片数量
        object: 20 到 40 张
        statement: 一个相册以 20 到 40 张图片为宜。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: '- 一个相册 20 到 40 张为宜'
        evidence_anchor: L195-L195
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 本地音乐播放器
      - Firefly 音乐播放器
      - 可选模式
      - local、meting
      - 音乐播放器有 local 和 meting 两种模式，local 使用自己的 MP3 文件，meting 通过第三方 API 拉取歌单。
      - null
      - null
      - '- `local`：你自己的 MP3 文件，稳定可控

        - `meting`：通过第三方 API 拉取网易云等平台的歌单，不需要本地文件，但依赖 API 可用性'
      fact:
        fact_id: fact_7b0c3ae852a5dc48599a982201b71cad166b54006e222101ebb2432c66af2129
        topic: 本地音乐播放器
        subject: Firefly 音乐播放器
        predicate: 可选模式
        object: local、meting
        statement: 音乐播放器有 local 和 meting 两种模式，local 使用自己的 MP3 文件，meting 通过第三方 API
          拉取歌单。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: '- `local`：你自己的 MP3 文件，稳定可控

          - `meting`：通过第三方 API 拉取网易云等平台的歌单，不需要本地文件，但依赖 API 可用性'
        evidence_anchor: L209-L210
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 本地音乐播放器
      - Firefly 本地音乐文件
      - 目录约定
      - public/assets/music/
      - 本地音乐文件放在 public/assets/music/ 目录下，封面放在其 cover/ 子目录。
      - null
      - null
      - "目录约定：\n\n```text\npublic/assets/music/\n├─ song1.mp3\n├─ song2.mp3\n└─ cover/\n\
        \   ├─ song1.jpg\n   └─ song2.jpg\n```"
      fact:
        fact_id: fact_697589739a6a581ddb813b4382fe91b2e07182ce5ccc2d88e4fe2bf57edc16e6
        topic: 本地音乐播放器
        subject: Firefly 本地音乐文件
        predicate: 目录约定
        object: public/assets/music/
        statement: 本地音乐文件放在 public/assets/music/ 目录下，封面放在其 cover/ 子目录。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: "目录约定：\n\n```text\npublic/assets/music/\n├─ song1.mp3\n├─\
          \ song2.mp3\n└─ cover/\n   ├─ song1.jpg\n   └─ song2.jpg\n```"
        evidence_anchor: L216-L225
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 本地音乐播放器
      - Firefly 音乐播放器
      - 歌词配置方式
      - LRC 文件或歌词字符串
      - 歌词可以指向 LRC 文件，也可以直接写歌词字符串。
      - null
      - null
      - '歌词有两种写法：


        ```ts

        // 1. 指向 LRC 文件

        lrc: "/assets/music/lrc/song1.lrc",


        // 2. 直接写歌词字符串

        lrc: "[00:00.00]第一句歌词\n[00:03.00]第二句歌词",

        ```'
      fact:
        fact_id: fact_f5b429acf0035ee01912a72eff2195deacd9b9f012128424f0dff023b60f9869
        topic: 本地音乐播放器
        subject: Firefly 音乐播放器
        predicate: 歌词配置方式
        object: LRC 文件或歌词字符串
        statement: 歌词可以指向 LRC 文件，也可以直接写歌词字符串。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: '歌词有两种写法：


          ```ts

          // 1. 指向 LRC 文件

          lrc: "/assets/music/lrc/song1.lrc",


          // 2. 直接写歌词字符串

          lrc: "[00:00.00]第一句歌词\n[00:03.00]第二句歌词",

          ```'
        evidence_anchor: L243-L251
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 本地音乐播放器
      - Firefly 音乐播放器侧边栏显示
      - 额外启用要求
      - sidebarConfig.ts 的 leftComponents 启用 music
      - 侧边栏显示音乐播放器还需在 sidebarConfig.ts 的 leftComponents 中启用 music 组件。
      - null
      - null
      - 侧边栏还要在 `sidebarConfig.ts` 的 `leftComponents` 中启用 `music` 组件。
      fact:
        fact_id: fact_7f4554a69568266d9c7fe1da5405b93b8116b16e0cdc90eabf3f4b083d82c33d
        topic: 本地音乐播放器
        subject: Firefly 音乐播放器侧边栏显示
        predicate: 额外启用要求
        object: sidebarConfig.ts 的 leftComponents 启用 music
        statement: 侧边栏显示音乐播放器还需在 sidebarConfig.ts 的 leftComponents 中启用 music 组件。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: 侧边栏还要在 `sidebarConfig.ts` 的 `leftComponents` 中启用 `music` 组件。
        evidence_anchor: L260-L260
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 本地音乐播放器
      - Firefly 音乐文件免费托管路线
      - Git 提交要求
      - 必须提交进 Git
      - 免费托管路线必须把音乐文件提交进 Git，并注意 GitHub 100 MB 单文件限制。
      - null
      - null
      - '- 免费托管路线必须提交进 Git，注意 GitHub 100 MB 单文件限制'
      fact:
        fact_id: fact_4bb9b12500e8fa17af4a01dc4e7edacd8f8c9e328987c1c363c2e69bea91da27
        topic: 本地音乐播放器
        subject: Firefly 音乐文件免费托管路线
        predicate: Git 提交要求
        object: 必须提交进 Git
        statement: 免费托管路线必须把音乐文件提交进 Git，并注意 GitHub 100 MB 单文件限制。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: '- 免费托管路线必须提交进 Git，注意 GitHub 100 MB 单文件限制'
        evidence_anchor: L266-L266
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 评论系统
      - Firefly 评论系统
      - 可选类型
      - none、giscus、twikoo、waline、artalk、disqus
      - commentConfig.ts 的 type 可选 none、giscus、twikoo、waline、artalk 和 disqus。
      - null
      - null
      - '打开 `src/config/commentConfig.ts`，`type` 可选：


        ```ts

        type: "none",     // 不启用

        type: "giscus",   // GitHub Discussions，免费，推荐

        type: "twikoo",   // 需要后端

        type: "waline",   // 需要后端

        type: "artalk",   // 需要后端

        type: "disqus",   // 国外服务

        ```'
      fact:
        fact_id: fact_da99fc70041a5ec2d24084d562c15f0c88d42842b5ad35c3f3929f748e8d718f
        topic: 评论系统
        subject: Firefly 评论系统
        predicate: 可选类型
        object: none、giscus、twikoo、waline、artalk、disqus
        statement: commentConfig.ts 的 type 可选 none、giscus、twikoo、waline、artalk 和 disqus。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: '打开 `src/config/commentConfig.ts`，`type` 可选：


          ```ts

          type: "none",     // 不启用

          type: "giscus",   // GitHub Discussions，免费，推荐

          type: "twikoo",   // 需要后端

          type: "waline",   // 需要后端

          type: "artalk",   // 需要后端

          type: "disqus",   // 国外服务

          ```'
        evidence_anchor: L273-L282
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 评论系统
      - Giscus
      - 服务器需求
      - 不需要服务器
      - Giscus 不需要服务器，评论存在 GitHub Discussions 里。
      - null
      - null
      - 静态博客最省事的是 **Giscus**：不需要服务器，评论存在 GitHub Discussions 里。
      fact:
        fact_id: fact_745656dea6c8e52b3d95ee3ebdffd0e3c2528452af616929745a3d849f23d4a3
        topic: 评论系统
        subject: Giscus
        predicate: 服务器需求
        object: 不需要服务器
        statement: Giscus 不需要服务器，评论存在 GitHub Discussions 里。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: 静态博客最省事的是 **Giscus**：不需要服务器，评论存在 GitHub Discussions 里。
        evidence_anchor: L284-L284
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 评论系统
      - Firefly 单篇文章
      - 关闭评论的配置
      - 'comment: false'
      - '在文章 frontmatter 中设置 comment: false 可关闭该篇文章的评论。'
      - null
      - null
      - '在文章 frontmatter 中：


        ```yaml

        comment: false

        ```'
      fact:
        fact_id: fact_748786921028466f965e8978de3c780c9a5e2578dbf38972b4e12cab6657bcc2
        topic: 评论系统
        subject: Firefly 单篇文章
        predicate: 关闭评论的配置
        object: 'comment: false'
        statement: '在文章 frontmatter 中设置 comment: false 可关闭该篇文章的评论。'
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: '在文章 frontmatter 中：


          ```yaml

          comment: false

          ```'
        evidence_anchor: L329-L333
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 访问统计
      - Firefly 访问统计
      - 建议启用数量
      - 一个
      - 访问统计建议只启用一个，避免重复统计和拖慢页面。
      - null
      - null
      - 建议只启用一个，避免重复统计和拖慢页面。
      fact:
        fact_id: fact_6634b471c077dc51cc3c18d2a69d77212440d2c3fe17d3601f8126307d78151f
        topic: 访问统计
        subject: Firefly 访问统计
        predicate: 建议启用数量
        object: 一个
        statement: 访问统计建议只启用一个，避免重复统计和拖慢页面。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: 建议只启用一个，避免重复统计和拖慢页面。
        evidence_anchor: L358-L358
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 访问统计
      - Firefly 访问统计国内访问为主
      - 推荐服务
      - 51la 或自建 Umami
      - 国内访问为主可以考虑 51la 或自建 Umami。
      - null
      - null
      - 国内访问为主可以考虑 51la 或自建 Umami；海外访问为主可以用 Google Analytics。
      fact:
        fact_id: fact_18730a164646b6834254a49f7d0071619c8c5f7b683c94cbc59408b27132a6ba
        topic: 访问统计
        subject: Firefly 访问统计国内访问为主
        predicate: 推荐服务
        object: 51la 或自建 Umami
        statement: 国内访问为主可以考虑 51la 或自建 Umami。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: 国内访问为主可以考虑 51la 或自建 Umami；海外访问为主可以用 Google Analytics。
        evidence_anchor: L358-L358
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 访问统计
      - Firefly 访问统计海外访问为主
      - 推荐服务
      - Google Analytics
      - 海外访问为主可以使用 Google Analytics。
      - null
      - null
      - 国内访问为主可以考虑 51la 或自建 Umami；海外访问为主可以用 Google Analytics。
      fact:
        fact_id: fact_ff5d2d883f5b8cac61cad2e30bf95352ce852dff438d61d64f70a6f909d559c8
        topic: 访问统计
        subject: Firefly 访问统计海外访问为主
        predicate: 推荐服务
        object: Google Analytics
        statement: 海外访问为主可以使用 Google Analytics。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: 国内访问为主可以考虑 51la 或自建 Umami；海外访问为主可以用 Google Analytics。
        evidence_anchor: L358-L358
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 背景壁纸
      - Firefly 壁纸模式
      - 可选值
      - banner、fullscreen、overlay、none
      - backgroundWallpaper.ts 的 mode 可选 banner、fullscreen、overlay 和 none。
      - null
      - null
      - '打开 `src/config/backgroundWallpaper.ts`：


        ```ts

        mode: "banner",   // 横幅壁纸

        // mode: "fullscreen", // 全屏壁纸

        // mode: "overlay",    // 覆盖透明

        // mode: "none",       // 纯色背景

        ```'
      fact:
        fact_id: fact_2d7495bfb8d5aa858bfcd01f7effe2ffa367fd1eb7c7484174876ca6a4d2c4e2
        topic: 背景壁纸
        subject: Firefly 壁纸模式
        predicate: 可选值
        object: banner、fullscreen、overlay、none
        statement: backgroundWallpaper.ts 的 mode 可选 banner、fullscreen、overlay 和 none。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: '打开 `src/config/backgroundWallpaper.ts`：


          ```ts

          mode: "banner",   // 横幅壁纸

          // mode: "fullscreen", // 全屏壁纸

          // mode: "overlay",    // 覆盖透明

          // mode: "none",       // 纯色背景

          ```'
        evidence_anchor: L364-L371
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 背景壁纸
      - Firefly 壁纸 src/assets 相对路径
      - 是否压缩
      - 是
      - 壁纸使用 src/assets 相对路径时会被压缩。
      - null
      - null
      - '| `src/assets` 相对路径 | `assets/images/DesktopWallpaper/my-bg.avif` | 是 |'
      fact:
        fact_id: fact_c3135c08b41808090c668fbe9c9c7429681d4230d79ff5c8308597922fd78c3b
        topic: 背景壁纸
        subject: Firefly 壁纸 src/assets 相对路径
        predicate: 是否压缩
        object: 是
        statement: 壁纸使用 src/assets 相对路径时会被压缩。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: '| `src/assets` 相对路径 | `assets/images/DesktopWallpaper/my-bg.avif`
          | 是 |'
        evidence_anchor: L386-L386
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 背景壁纸
      - Firefly 壁纸 public 绝对路径
      - 是否压缩
      - 否
      - 壁纸使用 public 绝对路径时不会被压缩。
      - null
      - null
      - '| `public` 绝对路径 | `/assets/images/my-bg.avif` | 否 |'
      fact:
        fact_id: fact_3b1cee668dee922acb957468faa65b8895d62a080a07f8086e89b5585fc6e26a
        topic: 背景壁纸
        subject: Firefly 壁纸 public 绝对路径
        predicate: 是否压缩
        object: 否
        statement: 壁纸使用 public 绝对路径时不会被压缩。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: '| `public` 绝对路径 | `/assets/images/my-bg.avif` | 否 |'
        evidence_anchor: L387-L387
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 背景壁纸
      - Firefly 壁纸远程地址
      - 是否压缩
      - 否
      - 壁纸使用远程地址时不会被压缩。
      - null
      - null
      - '| 远程地址 | `https://example.com/bg.jpg` | 否 |'
      fact:
        fact_id: fact_847fc341af05e70ff47990d41a9213b74b97137726f4510833ceee5875f8d214
        topic: 背景壁纸
        subject: Firefly 壁纸远程地址
        predicate: 是否压缩
        object: 否
        statement: 壁纸使用远程地址时不会被压缩。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: '| 远程地址 | `https://example.com/bg.jpg` | 否 |'
        evidence_anchor: L388-L388
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 背景壁纸
      - Firefly 壁纸模板自带图片
      - 使用建议
      - 不要覆盖 d1 到 d6、m1 到 m6
      - 不要覆盖模板自带的 d1 到 d6、m1 到 m6，以后更新模板可能被覆盖，应使用自己的文件名。
      - null
      - null
      - 不要覆盖模板自带的 `d1` 到 `d6`、`m1` 到 `m6`，以后更新模板可能被覆盖。用自己的文件名。
      fact:
        fact_id: fact_f56937c0a7a8b9fc6d46f2e6e6881bca8ec01fde1691c79b6358ee274c7b6844
        topic: 背景壁纸
        subject: Firefly 壁纸模板自带图片
        predicate: 使用建议
        object: 不要覆盖 d1 到 d6、m1 到 m6
        statement: 不要覆盖模板自带的 d1 到 d6、m1 到 m6，以后更新模板可能被覆盖，应使用自己的文件名。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: 不要覆盖模板自带的 `d1` 到 `d6`、`m1` 到 `m6`，以后更新模板可能被覆盖。用自己的文件名。
        evidence_anchor: L392-L392
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 字体
      - Firefly 字体配置
      - 修改后必要操作
      - 重启开发服务器
      - 修改字体配置后需要重启开发服务器。
      - null
      - null
      - '- 修改字体配置后需要**重启开发服务器**'
      fact:
        fact_id: fact_84f5bb3569884de26bf671584844d2d8a2632a748ed178a5d78e409edf1a41b6
        topic: 字体
        subject: Firefly 字体配置
        predicate: 修改后必要操作
        object: 重启开发服务器
        statement: 修改字体配置后需要重启开发服务器。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: '- 修改字体配置后需要**重启开发服务器**'
        evidence_anchor: L438-L438
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 字体
      - Firefly 字体子集化
      - 执行时机
      - pnpm build 时
      - 字体子集化在 pnpm build 时执行。
      - null
      - null
      - '- 字体子集化在 `pnpm build` 时执行'
      fact:
        fact_id: fact_a9526590dcce525aeffa6a9530cf56ee59e2fff85d95002a360c4033c6399a76
        topic: 字体
        subject: Firefly 字体子集化
        predicate: 执行时机
        object: pnpm build 时
        statement: 字体子集化在 pnpm build 时执行。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: '- 字体子集化在 `pnpm build` 时执行'
        evidence_anchor: L439-L439
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 樱花特效
      - Firefly 樱花特效
      - 默认启用状态
      - 'false'
      - sakuraConfig 的 enable 默认为 false，改为 true 即可开启樱花特效。
      - null
      - null
      - "```ts\nexport const sakuraConfig: SakuraConfig = {\n\tenable: false,\n\t\
        sakuraNum: 21,\n\tsize: { min: 0.5, max: 1.1 },\n\topacity: { min: 0.3, max:\
        \ 0.9 },\n};\n```\n\n把 `enable` 改为 `true` 即可开启。"
      fact:
        fact_id: fact_b8a0fb512d34a21244e956469bad12d8f21add3ce0d15b103479a746f2847e54
        topic: 樱花特效
        subject: Firefly 樱花特效
        predicate: 默认启用状态
        object: 'false'
        statement: sakuraConfig 的 enable 默认为 false，改为 true 即可开启樱花特效。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: "```ts\nexport const sakuraConfig: SakuraConfig = {\n\tenable:\
          \ false,\n\tsakuraNum: 21,\n\tsize: { min: 0.5, max: 1.1 },\n\topacity:\
          \ { min: 0.3, max: 0.9 },\n};\n```\n\n把 `enable` 改为 `true` 即可开启。"
        evidence_anchor: L446-L455
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 樱花特效
      - Firefly 页面卡顿
      - 优先关闭的特效
      - 水波纹和樱花
      - 页面卡顿时优先关闭水波纹和樱花特效。
      - null
      - null
      - 页面卡顿时优先关闭水波纹和樱花。
      fact:
        fact_id: fact_1dd4520141294d083a982dae03207f844b7f429022ba02ca16be270f1dab93b7
        topic: 樱花特效
        subject: Firefly 页面卡顿
        predicate: 优先关闭的特效
        object: 水波纹和樱花
        statement: 页面卡顿时优先关闭水波纹和樱花特效。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: 页面卡顿时优先关闭水波纹和樱花。
        evidence_anchor: L457-L457
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    - identity:
      - ff_firefly-tutorial-07-advanced_md_78cd29d1
      - 统一验证
      - Firefly 所有改动完成后
      - 验证命令
      - pnpm check、pnpm build、pnpm preview
      - 所有改动完成后需依次运行 pnpm check、pnpm build 和 pnpm preview 进行验证。
      - null
      - null
      - '所有改动完成后：


        ```powershell

        pnpm check

        pnpm build

        pnpm preview

        ```'
      fact:
        fact_id: fact_08553f3b3896d76e4a5f4389bbf2fac073c1d150fb412d971b68fff7c7cea4d9
        topic: 统一验证
        subject: Firefly 所有改动完成后
        predicate: 验证命令
        object: pnpm check、pnpm build、pnpm preview
        statement: 所有改动完成后需依次运行 pnpm check、pnpm build 和 pnpm preview 进行验证。
        visibility: public
        source_doc_id: ff_firefly-tutorial-07-advanced_md_78cd29d1
        evidence_quote: '所有改动完成后：


          ```powershell

          pnpm check

          pnpm build

          pnpm preview

          ```'
        evidence_anchor: L461-L467
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:55+00:00'
        updated_at: '2026-12-29T08:34:55+00:00'
    reviews: []
---

## 摘要

本文是 Firefly 博客搭建教程的进阶可选功能合集，介绍绑定域名与启用 HTTPS、相册、本地音乐播放器、评论系统与访问统计、背景壁纸、字体和特效等配置方法，并给出统一验证与检查清单。

## 主张

- 云服务器 + Nginx 部署方式需要手动申请 HTTPS 证书。（`fact_c29aae8253d7f211fa30e938634d1ae91760d78b3fa10ba0f1a9e10af910ec46`，`L12-L12`，现行）
- Vercel 部署方式的 HTTPS 证书会自动签发。（`fact_1398974d4570ac66f150134137cd80ba7b0cb67146c7f8b9f09afdb724a7945c`，`L13-L13`，现行）
- Cloudflare Pages 部署方式的 HTTPS 证书会自动签发。（`fact_753b5574ae6dcdfd66cac8ab8aaa624682507ab1d913a70ecd9732fb08ee8508`，`L14-L14`，现行）
- 无论采用哪种部署方式，绑定域名后都要回到 src/config/siteConfig.ts 修改 site_url。（`fact_3a7ae785fad061ed8549695e5d1ab92f8a616a1c4f9b01b3998833fc68191184`，`L16-L16`，现行）
- 修改 site_url 后必须重新构建，否则 RSS、Sitemap、canonical 仍指向旧地址。（`fact_ea6bda9c82dd5b595004c1ed5734e3b1e68988ef9a676f0eabda24d0ea8e001a`，`L22-L22`，现行）
- 使用中国大陆服务器并绑定域名时，需要先完成 ICP 备案。（`fact_86dbfeedf65b4fb7678bf1d6fe43d8915b1df20187e74d9469448dc6da1a474d`，`L26-L26`，现行）
- 中国大陆服务器只使用公网 IP 访问时不涉及备案。（`fact_2c78e825d08f813a400dca01fded2ee033ede83e3346370292d0a43aa28c9697`，`L26-L26`，现行）
- 海外服务器、Vercel 和 Cloudflare Pages 不需要备案。（`fact_5c77e8dd4e4f9dc2e3f9f3588c08e87ce422055186f69b3f19a71c6911743d39`，`L28-L28`，现行）
- 云服务器路线修改 Nginx 配置时只修改 server_name 这一行，其余 gzip、缓存和 404 配置保持不动。（`fact_7c4a5bd1c53e0bf669ddea07625c4e5e41b8cd9eff850b7976ff9746c5cbe9ac`，`L45-L45`，现行）
- 在 src/config/siteConfig.ts 的 pages 中确认 gallery: true 即可开启相册页。（`fact_70b26efd80c0721a27e2569090129ff9faefd99566837ab43910ee88cf6ae416`，`L106-L110`，现行）
- 所有相册图片都放在 public/gallery/<相册id>/ 目录下。（`fact_9f3253a6569b396f1691c09621365eba7a773cad9d9bc5685519ebaa576f8a7e`，`L114-L118`，现行）
- 相册图片支持 jpg、png、webp、avif 和 gif 格式。（`fact_d58a30f6b75db9c1d9e2fb8ff3147bd38429f5182d969a909ed7e2fc1b818006`，`L131-L131`，现行）
- 相册封面优先级为配置里的 cover 高于目录下的 cover.*，目录下的 cover.* 高于第一张图片。（`fact_dd49ec444ed3a1df8d99c89babb4141cafdb49ff5b59664c658ce307a9d31c3e`，`L133-L133`，现行）
- 相册图片会按文件名排序，建议使用 01-xxx.jpg 这种命名。（`fact_d248459794bb2440a5de47ead1d9a7740f55044272a4a6f5c91cc83d0683bb8c`，`L134-L134`，现行）
- 相册配置中 id 和 name 是必填字段。（`fact_0b201e0ef6c37249c8a0457662977b1aeca1408549dda1fc9b624bb4dc98b23a`，`L161-L162`，现行）
- password 属于页面级访问控制，适合不想被随手翻到的照片，不适合存放真正敏感的内容。（`fact_912b0ef153c6bd6a3d291818c51b5ee61caff14cbb6d769d27df8c692093d59d`，`L171-L171`，现行）
- 上传前建议把图片压缩成 WebP，单张控制在 1 MB 以内，不要直接放相机原图。（`fact_dd743d8624b72d4c5a51155c580afc030938e35b576e8d8d36df5d285fc9db8f`，`L193-L194`，现行）
- 一个相册以 20 到 40 张图片为宜。（`fact_3a08dacc1ccf71e841fb98beb1dc0f4beccd2e03263947775be2ec422326cf40`，`L195-L195`，现行）
- 音乐播放器有 local 和 meting 两种模式，local 使用自己的 MP3 文件，meting 通过第三方 API 拉取歌单。（`fact_7b0c3ae852a5dc48599a982201b71cad166b54006e222101ebb2432c66af2129`，`L209-L210`，现行）
- 本地音乐文件放在 public/assets/music/ 目录下，封面放在其 cover/ 子目录。（`fact_697589739a6a581ddb813b4382fe91b2e07182ce5ccc2d88e4fe2bf57edc16e6`，`L216-L225`，现行）
- 歌词可以指向 LRC 文件，也可以直接写歌词字符串。（`fact_f5b429acf0035ee01912a72eff2195deacd9b9f012128424f0dff023b60f9869`，`L243-L251`，现行）
- 侧边栏显示音乐播放器还需在 sidebarConfig.ts 的 leftComponents 中启用 music 组件。（`fact_7f4554a69568266d9c7fe1da5405b93b8116b16e0cdc90eabf3f4b083d82c33d`，`L260-L260`，现行）
- 免费托管路线必须把音乐文件提交进 Git，并注意 GitHub 100 MB 单文件限制。（`fact_4bb9b12500e8fa17af4a01dc4e7edacd8f8c9e328987c1c363c2e69bea91da27`，`L266-L266`，现行）
- commentConfig.ts 的 type 可选 none、giscus、twikoo、waline、artalk 和 disqus。（`fact_da99fc70041a5ec2d24084d562c15f0c88d42842b5ad35c3f3929f748e8d718f`，`L273-L282`，现行）
- Giscus 不需要服务器，评论存在 GitHub Discussions 里。（`fact_745656dea6c8e52b3d95ee3ebdffd0e3c2528452af616929745a3d849f23d4a3`，`L284-L284`，现行）
- 在文章 frontmatter 中设置 comment: false 可关闭该篇文章的评论。（`fact_748786921028466f965e8978de3c780c9a5e2578dbf38972b4e12cab6657bcc2`，`L329-L333`，现行）
- 访问统计建议只启用一个，避免重复统计和拖慢页面。（`fact_6634b471c077dc51cc3c18d2a69d77212440d2c3fe17d3601f8126307d78151f`，`L358-L358`，现行）
- 国内访问为主可以考虑 51la 或自建 Umami。（`fact_18730a164646b6834254a49f7d0071619c8c5f7b683c94cbc59408b27132a6ba`，`L358-L358`，现行）
- 海外访问为主可以使用 Google Analytics。（`fact_ff5d2d883f5b8cac61cad2e30bf95352ce852dff438d61d64f70a6f909d559c8`，`L358-L358`，现行）
- backgroundWallpaper.ts 的 mode 可选 banner、fullscreen、overlay 和 none。（`fact_2d7495bfb8d5aa858bfcd01f7effe2ffa367fd1eb7c7484174876ca6a4d2c4e2`，`L364-L371`，现行）
- 壁纸使用 src/assets 相对路径时会被压缩。（`fact_c3135c08b41808090c668fbe9c9c7429681d4230d79ff5c8308597922fd78c3b`，`L386-L386`，现行）
- 壁纸使用 public 绝对路径时不会被压缩。（`fact_3b1cee668dee922acb957468faa65b8895d62a080a07f8086e89b5585fc6e26a`，`L387-L387`，现行）
- 壁纸使用远程地址时不会被压缩。（`fact_847fc341af05e70ff47990d41a9213b74b97137726f4510833ceee5875f8d214`，`L388-L388`，现行）
- 不要覆盖模板自带的 d1 到 d6、m1 到 m6，以后更新模板可能被覆盖，应使用自己的文件名。（`fact_f56937c0a7a8b9fc6d46f2e6e6881bca8ec01fde1691c79b6358ee274c7b6844`，`L392-L392`，现行）
- 修改字体配置后需要重启开发服务器。（`fact_84f5bb3569884de26bf671584844d2d8a2632a748ed178a5d78e409edf1a41b6`，`L438-L438`，现行）
- 字体子集化在 pnpm build 时执行。（`fact_a9526590dcce525aeffa6a9530cf56ee59e2fff85d95002a360c4033c6399a76`，`L439-L439`，现行）
- sakuraConfig 的 enable 默认为 false，改为 true 即可开启樱花特效。（`fact_b8a0fb512d34a21244e956469bad12d8f21add3ce0d15b103479a746f2847e54`，`L446-L455`，现行）
- 页面卡顿时优先关闭水波纹和樱花特效。（`fact_1dd4520141294d083a982dae03207f844b7f429022ba02ca16be270f1dab93b7`，`L457-L457`，现行）
- 所有改动完成后需依次运行 pnpm check、pnpm build 和 pnpm preview 进行验证。（`fact_08553f3b3896d76e4a5f4389bbf2fac073c1d150fb412d971b68fff7c7cea4d9`，`L461-L467`，现行）

## 相关

（暂无已核实的双链）

## 来源

- 原始文档：`ff_firefly-tutorial-07-advanced_md_78cd29d1`（`public/raw/firefly/ff_firefly-tutorial-07-advanced_md_78cd29d1.md`）
