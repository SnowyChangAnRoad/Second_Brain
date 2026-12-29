---
id: wiki_public_ff_firefly-tutorial-08-faq_md_449398c7
title: Firefly 博客搭建教程（八）：常见问题 FAQ（编译）
source_type: wiki
source_path: firefly-tutorial-08-faq.md
source_hash: sha256:9ea318d488756bd78842d2cd0e4d55a49c7d658e02b0f6ab6f99fd9e0b562881
visibility: public
updated_at: '2026-11-07'
tags:
- 教程
- 博客
- FAQ
- 排错
status: active
supersedes: []
layer: wiki
summary: 这是 Firefly 博客搭建系列教程的最后一篇 FAQ，按现象整理了排查顺序、安装依赖、本地预览、构建失败、404 与样式图片问题、文章与搜索、字体下载、部署、域名
  HTTPS、相册误删恢复及求助信息等常见问题。文中强调线上不生效多因未重新构建或文件未同步，并提醒不要执行 git clean -fdx、不要直接修改 dist/，相册和音乐要单独备份。
entities:
- Firefly
- Node
- pnpm
- npm
- yarn
- Corepack
- PowerShell
- Pagefind
- Nginx
- GitHub Pages
- Vercel
- Cloudflare
- GitHub
- certbot
- Swap
- OG 图
- LQIP
- fontConfig.ts
- siteConfig
- dist/
- public/gallery
- public/assets/music
- src/assets
- src/content/posts/
- src/content/dynamic
- src/content/projects
extra:
  m3:
    version: 1
    raw_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
    fingerprint: sha256:51e9f21de12d771fc404cb8610b726e9822220e19bec0283b3555b141426b788
    facts:
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 排查问题
      - Firefly 博客排查问题
      - 通用顺序
      - 确认命令、版本、本地、构建、同步
      - 遇到异常时，Firefly 博客排查问题应先确认命令、版本、本地、构建和同步。
      - null
      - null
      - 遇到异常时，先按下面的顺序缩小范围：
      fact:
        fact_id: fact_8484d67aa430924a87c342875e6e1f46e8b71eb10c033bacd9172255b85be02b
        topic: 排查问题
        subject: Firefly 博客排查问题
        predicate: 通用顺序
        object: 确认命令、版本、本地、构建、同步
        statement: 遇到异常时，Firefly 博客排查问题应先确认命令、版本、本地、构建和同步。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: 遇到异常时，先按下面的顺序缩小范围：
        evidence_anchor: L6-L6
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 环境版本
      - Firefly 博客 Node 版本
      - 最低要求
      - 22.23.0
      - Firefly 博客要求 Node 版本不低于 22.23.0。
      - null
      - null
      - '`node -v` 是否 >= 22.23.0，`pnpm -v` 是否为 11.22.0。'
      fact:
        fact_id: fact_0b93ba6381176973e9a2212c47276e2983d99e6e7558fc4def2bcac38e950aa1
        topic: 环境版本
        subject: Firefly 博客 Node 版本
        predicate: 最低要求
        object: 22.23.0
        statement: Firefly 博客要求 Node 版本不低于 22.23.0。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: '`node -v` 是否 >= 22.23.0，`pnpm -v` 是否为 11.22.0。'
        evidence_anchor: L9-L9
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 环境版本
      - Firefly 博客 pnpm 版本
      - 要求
      - 11.22.0
      - Firefly 博客要求 pnpm 版本为 11.22.0。
      - null
      - null
      - '`node -v` 是否 >= 22.23.0，`pnpm -v` 是否为 11.22.0。'
      fact:
        fact_id: fact_28efcde95ae573b681efd69267dece286e5df079cacbe4d3feb65700612ffd8d
        topic: 环境版本
        subject: Firefly 博客 pnpm 版本
        predicate: 要求
        object: 11.22.0
        statement: Firefly 博客要求 pnpm 版本为 11.22.0。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: '`node -v` 是否 >= 22.23.0，`pnpm -v` 是否为 11.22.0。'
        evidence_anchor: L9-L9
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 排查问题
      - Firefly 博客线上不生效
      - 常见原因
      - 没有重新构建或文件没有同步
      - 很多线上不生效的问题，最后都发现是没有重新构建或文件没有同步。
      - null
      - null
      - 很多"线上不生效"的问题，最后都发现是**没有重新构建**或**文件没有同步**。
      fact:
        fact_id: fact_010a37e6fc37d30d24075db3a543556c069d3701163c26fbf0f3ae4ea4a950a3
        topic: 排查问题
        subject: Firefly 博客线上不生效
        predicate: 常见原因
        object: 没有重新构建或文件没有同步
        statement: 很多线上不生效的问题，最后都发现是没有重新构建或文件没有同步。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: 很多"线上不生效"的问题，最后都发现是**没有重新构建**或**文件没有同步**。
        evidence_anchor: L14-L14
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 安装与依赖
      - Firefly 博客 pnpm 安装
      - 推荐命令
      - pnpm install
      - 安装依赖时报 only-allow pnpm 时，应删除 node_modules 并改用 pnpm install。
      - null
      - null
      - '| 安装时报 `only-allow pnpm` | 用了 npm 或 yarn | 删除 `node_modules`，改用 `pnpm install`
        |'
      fact:
        fact_id: fact_9ea7d6848db6b1dfac00bd72e591e429817ae09ae4aef08316fdf9b6f5723f03
        topic: 安装与依赖
        subject: Firefly 博客 pnpm 安装
        predicate: 推荐命令
        object: pnpm install
        statement: 安装依赖时报 only-allow pnpm 时，应删除 node_modules 并改用 pnpm install。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: '| 安装时报 `only-allow pnpm` | 用了 npm 或 yarn | 删除 `node_modules`，改用
          `pnpm install` |'
        evidence_anchor: L24-L24
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 安装与依赖
      - Firefly 博客 pnpm 安装
      - 默认源不稳定时的处理
      - 设置 npmmirror registry
      - pnpm install 很慢或超时时，可执行 pnpm config set registry https://registry.npmmirror.com
        后重试。
      - null
      - null
      - '| `pnpm install` 很慢或超时 | 网络访问默认源不稳定 | `pnpm config set registry https://registry.npmmirror.com`
        后重试 |'
      fact:
        fact_id: fact_9424fc8f5d915e2f7339d018b056ad8f00c4eb73df79886039eecf00627cb971
        topic: 安装与依赖
        subject: Firefly 博客 pnpm 安装
        predicate: 默认源不稳定时的处理
        object: 设置 npmmirror registry
        statement: pnpm install 很慢或超时时，可执行 pnpm config set registry https://registry.npmmirror.com
          后重试。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: '| `pnpm install` 很慢或超时 | 网络访问默认源不稳定 | `pnpm config set registry
          https://registry.npmmirror.com` 后重试 |'
        evidence_anchor: L25-L25
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 本地预览
      - Firefly 博客本地预览
      - 端口 4321 被占用时的处理
      - pnpm dev --port 4322
      - 本地预览端口 4321 被占用时，可用 pnpm dev --port 4322 启动。
      - null
      - null
      - '| 端口 4321 被占用 | 其他程序占用 | `pnpm dev --port 4322` |'
      fact:
        fact_id: fact_5d6072241974bde2329f48504c95e8148217ac2b97e4d34794586b2403fabf03
        topic: 本地预览
        subject: Firefly 博客本地预览
        predicate: 端口 4321 被占用时的处理
        object: pnpm dev --port 4322
        statement: 本地预览端口 4321 被占用时，可用 pnpm dev --port 4322 启动。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: '| 端口 4321 被占用 | 其他程序占用 | `pnpm dev --port 4322` |'
        evidence_anchor: L34-L34
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 本地预览
      - Firefly 博客搜索页
      - Pagefind 索引生成时机
      - 构建后
      - Pagefind 索引只在构建后生成，搜索页搜不到文章时可执行 pnpm build 并用 pnpm preview 预览。
      - null
      - null
      - '| 搜索页搜不到文章 | Pagefind 索引只在构建后生成 | 执行 `pnpm build`，用 `pnpm preview` 预览 |'
      fact:
        fact_id: fact_7bb1a6d9552fe3b35a5632fa746261f60d6c1403f88514f1bd81c48c7559ebce
        topic: 本地预览
        subject: Firefly 博客搜索页
        predicate: Pagefind 索引生成时机
        object: 构建后
        statement: Pagefind 索引只在构建后生成，搜索页搜不到文章时可执行 pnpm build 并用 pnpm preview 预览。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: '| 搜索页搜不到文章 | Pagefind 索引只在构建后生成 | 执行 `pnpm build`，用 `pnpm
          preview` 预览 |'
        evidence_anchor: L36-L36
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 本地预览
      - Firefly 博客开发模式
      - 草稿文章显示
      - 会显示
      - 开发模式会显示草稿文章，正式构建会排除草稿。
      - null
      - null
      - '| 草稿文章出现在列表 | 开发模式会显示草稿 | 正常现象，正式构建会排除 |'
      fact:
        fact_id: fact_ea631cfd90f654e2d17e50e3a642b363aa06c72e9e73f481eb266c080f7d8e0b
        topic: 本地预览
        subject: Firefly 博客开发模式
        predicate: 草稿文章显示
        object: 会显示
        statement: 开发模式会显示草稿文章，正式构建会排除草稿。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: '| 草稿文章出现在列表 | 开发模式会显示草稿 | 正常现象，正式构建会排除 |'
        evidence_anchor: L37-L37
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 构建失败
      - Firefly 博客构建
      - 根因定位方式
      - 向上找第一条 Error 或 InvalidContentEntryDataError
      - 构建失败时不要只看最后一行，应向上找第一条 Error 或 InvalidContentEntryDataError。
      - null
      - null
      - 不要只看最后一行。向上找第一条 `Error` 或 `InvalidContentEntryDataError`，那通常才是根因。
      fact:
        fact_id: fact_1174ef074a64b9dd7596245f2f22716a22d0360d6f51ca3b93716f150728107d
        topic: 构建失败
        subject: Firefly 博客构建
        predicate: 根因定位方式
        object: 向上找第一条 Error 或 InvalidContentEntryDataError
        statement: 构建失败时不要只看最后一行，应向上找第一条 Error 或 InvalidContentEntryDataError。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: 不要只看最后一行。向上找第一条 `Error` 或 `InvalidContentEntryDataError`，那通常才是根因。
        evidence_anchor: L48-L48
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 构建失败
      - Firefly 博客构建
      - 日期字段格式
      - 2026-11-07，不加引号
      - published 日期应写成 2026-11-07 且不加引号。
      - null
      - null
      - '| 日期相关报错 | `published` 加了引号或格式错误 | 写成 `2026-11-07`，不加引号 |'
      fact:
        fact_id: fact_452cafde8408c5cc7e610df246c46533bc5c778f0b6d2e4ecf9815bb18ed3bf1
        topic: 构建失败
        subject: Firefly 博客构建
        predicate: 日期字段格式
        object: 2026-11-07，不加引号
        statement: published 日期应写成 2026-11-07 且不加引号。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: '| 日期相关报错 | `published` 加了引号或格式错误 | 写成 `2026-11-07`，不加引号 |'
        evidence_anchor: L63-L63
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 构建失败
      - Firefly 博客构建
      - 内存不足时的临时处理
      - 关闭 OG 图生成
      - 构建内存不足时，可临时关闭 OG 图生成，即设置 siteConfig.post.generateOgImages = false。
      - null
      - null
      - '- 临时关闭 OG 图生成：`siteConfig.post.generateOgImages = false`'
      fact:
        fact_id: fact_aa9e71d0424947c466067290ba1310b9fa74a308fb8544ff3d09a8b76cf07667
        topic: 构建失败
        subject: Firefly 博客构建
        predicate: 内存不足时的临时处理
        object: 关闭 OG 图生成
        statement: 构建内存不足时，可临时关闭 OG 图生成，即设置 siteConfig.post.generateOgImages = false。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: '- 临时关闭 OG 图生成：`siteConfig.post.generateOgImages = false`'
        evidence_anchor: L80-L80
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 构建失败
      - Firefly 博客构建输出
      - 空内容目录警告
      - 不是错误
      - 构建输出中提示 src/content/dynamic 和 src/content/projects 没有匹配文件不是错误，只要 dist/index.html
        生成成功即可忽略。
      - null
      - null
      - 它表示这两个内容目录是空的。只要 `dist/index.html` 生成成功，就可以忽略。
      fact:
        fact_id: fact_3fe4b07f8ca1e6b2601d32d70334e99577b6ea18a457d5ec58efaf1e7f9db1bd
        topic: 构建失败
        subject: Firefly 博客构建输出
        predicate: 空内容目录警告
        object: 不是错误
        statement: 构建输出中提示 src/content/dynamic 和 src/content/projects 没有匹配文件不是错误，只要
          dist/index.html 生成成功即可忽略。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: 它表示这两个内容目录是空的。只要 `dist/index.html` 生成成功，就可以忽略。
        evidence_anchor: L94-L94
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 页面 404
      - Firefly 博客站点
      - 尾斜杠配置
      - 'trailingSlash: "always"'
      - '站点使用 trailingSlash: "always" 时，站内链接应带尾斜杠，例如 /posts/hello/。'
      - null
      - null
      - '| 链接少尾斜杠导致异常 | 站点使用 `trailingSlash: "always"` | 站内链接带 `/`，例如 `/posts/hello/`
        |'
      fact:
        fact_id: fact_d1a30b3645dce89c96dcc575fa266335776e3707042d6050107f967d5b325b3b
        topic: 页面 404
        subject: Firefly 博客站点
        predicate: 尾斜杠配置
        object: 'trailingSlash: "always"'
        statement: '站点使用 trailingSlash: "always" 时，站内链接应带尾斜杠，例如 /posts/hello/。'
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: '| 链接少尾斜杠导致异常 | 站点使用 `trailingSlash: "always"` | 站内链接带 `/`，例如
          `/posts/hello/` |'
        evidence_anchor: L104-L104
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 页面 404
      - Firefly 博客页面
      - 关闭页面返回 404
      - 预期行为
      - pages 开关为 false 时，关闭的页面返回 404 是预期行为。
      - null
      - null
      - '| 关闭的页面返回 404 | `pages` 开关为 `false` | 这是预期行为，需要就改成 `true` |'
      fact:
        fact_id: fact_91f8de11777a02e396d91778b5f0781ec299dd8a6582264fd25d8c4abe104848
        topic: 页面 404
        subject: Firefly 博客页面
        predicate: 关闭页面返回 404
        object: 预期行为
        statement: pages 开关为 false 时，关闭的页面返回 404 是预期行为。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: '| 关闭的页面返回 404 | `pages` 开关为 `false` | 这是预期行为，需要就改成 `true`
          |'
        evidence_anchor: L106-L106
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 样式错乱
      - Firefly 博客样式
      - 修改位置
      - src/
      - 样式错乱时不应直接修改 dist/，应改 src/ 并重新构建。
      - null
      - null
      - '| 直接修改了 `dist/` | 改 `src/`，重新构建 |'
      fact:
        fact_id: fact_6d6b6c4dd037fc2a5f846eae09170f766014ac9c2525945f586fd3a4e5e8677b
        topic: 样式错乱
        subject: Firefly 博客样式
        predicate: 修改位置
        object: src/
        statement: 样式错乱时不应直接修改 dist/，应改 src/ 并重新构建。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: '| 直接修改了 `dist/` | 改 `src/`，重新构建 |'
        evidence_anchor: L112-L112
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 图片 403
      - Firefly 博客图片
      - 外部图片防盗链处理
      - 添加域名到 noReferrerDomains
      - 外部图片防盗链导致 403 时，可在 siteConfig.imageOptimization.noReferrerDomains 添加域名。
      - null
      - null
      - '| 外部图片防盗链 | 在 `siteConfig.imageOptimization.noReferrerDomains` 添加域名 |'
      fact:
        fact_id: fact_33f219cfc375d8476dbb138ba5391f8c05fc4eaf0c214eb626ff5958a2816ffe
        topic: 图片 403
        subject: Firefly 博客图片
        predicate: 外部图片防盗链处理
        object: 添加域名到 noReferrerDomains
        statement: 外部图片防盗链导致 403 时，可在 siteConfig.imageOptimization.noReferrerDomains
          添加域名。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: '| 外部图片防盗链 | 在 `siteConfig.imageOptimization.noReferrerDomains`
          添加域名 |'
        evidence_anchor: L124-L124
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 搜索无结果
      - Firefly 博客本地开发搜索
      - Pagefind 索引
      - 没有
      - 本地开发模式没有 Pagefind 索引，因此搜不到是正常现象。
      - null
      - null
      - '| 本地开发时搜不到 | 开发模式没有 Pagefind 索引 | 正常现象 |'
      fact:
        fact_id: fact_aa6ff20edbea070e763fa56169f3e49ea811a3c365b7b6fb79738132bd78b44b
        topic: 搜索无结果
        subject: Firefly 博客本地开发搜索
        predicate: Pagefind 索引
        object: 没有
        statement: 本地开发模式没有 Pagefind 索引，因此搜不到是正常现象。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: '| 本地开发时搜不到 | 开发模式没有 Pagefind 索引 | 正常现象 |'
        evidence_anchor: L144-L144
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 搜索无结果
      - Firefly 博客线上搜索
      - 平台构建命令
      - pnpm build
      - 线上搜不到时，平台构建命令应设置为 pnpm build。
      - null
      - null
      - '| 线上搜不到 | 平台构建命令不是 `pnpm build` | 在平台设置里改成 `pnpm build` |'
      fact:
        fact_id: fact_98c2d6436791c35b34babc5004e8693ed9ec44931fd798242523dc6c20748bfd
        topic: 搜索无结果
        subject: Firefly 博客线上搜索
        predicate: 平台构建命令
        object: pnpm build
        statement: 线上搜不到时，平台构建命令应设置为 pnpm build。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: '| 线上搜不到 | 平台构建命令不是 `pnpm build` | 在平台设置里改成 `pnpm build` |'
        evidence_anchor: L146-L146
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 字体下载失败
      - Firefly 博客字体下载
      - 长期失败的处理
      - 改用本地字体
      - '字体 CDN 长期下载失败时，可把字体文件放到 public/assets/fonts/，并在 fontConfig.ts 的 fontsList
        添加 provider: "local" 的定义。'
      - null
      - null
      - "3. 如果长期失败，改用本地字体：\n   - 把字体文件放到 `public/assets/fonts/`\n   - 在 `fontConfig.ts`\
        \ 的 `fontsList` 添加 `provider: \"local\"` 的定义"
      fact:
        fact_id: fact_62a102e69bdbc8c1b08285f1c3468c760e248f3828d8a46420c150d0ea370825
        topic: 字体下载失败
        subject: Firefly 博客字体下载
        predicate: 长期失败的处理
        object: 改用本地字体
        statement: '字体 CDN 长期下载失败时，可把字体文件放到 public/assets/fonts/，并在 fontConfig.ts
          的 fontsList 添加 provider: "local" 的定义。'
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: "3. 如果长期失败，改用本地字体：\n   - 把字体文件放到 `public/assets/fonts/`\n\
          \   - 在 `fontConfig.ts` 的 `fontsList` 添加 `provider: \"local\"` 的定义"
        evidence_anchor: L161-L163
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 部署
      - Firefly 博客云服务器
      - Nginx root 路径
      - /var/www/blog_firefly/dist
      - 云服务器首页 404 时，应检查 Nginx 的 root 是否为 /var/www/blog_firefly/dist。
      - null
      - null
      - '| 首页 404 | Nginx `root` 是否为 `/var/www/blog_firefly/dist` → `ls dist/index.html`
        |'
      fact:
        fact_id: fact_84ef8aa10ce257953310fc33c4c8eea7a219e4b316a882787400b468dba1ca3d
        topic: 部署
        subject: Firefly 博客云服务器
        predicate: Nginx root 路径
        object: /var/www/blog_firefly/dist
        statement: 云服务器首页 404 时，应检查 Nginx 的 root 是否为 /var/www/blog_firefly/dist。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: '| 首页 404 | Nginx `root` 是否为 `/var/www/blog_firefly/dist`
          → `ls dist/index.html` |'
        evidence_anchor: L174-L174
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 部署
      - Firefly 博客免费托管
      - Output Directory
      - dist
      - 免费托管构建成功但页面 404 时，应检查 Output Directory 是否为 dist。
      - null
      - null
      - '| 构建成功但页面 404 | Output Directory 是否为 `dist` |'
      fact:
        fact_id: fact_a02b2b22c96236344245d4faf74704b004909b6f4d041f7fd1b4f6fbe1f65f14
        topic: 部署
        subject: Firefly 博客免费托管
        predicate: Output Directory
        object: dist
        statement: 免费托管构建成功但页面 404 时，应检查 Output Directory 是否为 dist。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: '| 构建成功但页面 404 | Output Directory 是否为 `dist` |'
        evidence_anchor: L193-L193
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 部署
      - Firefly 博客免费托管
      - Cloudflare 环境变量
      - NODE_VERSION=22 和 PNPM_VERSION=11.22.0
      - Cloudflare 上 Node 版本过低时，应设置 NODE_VERSION=22 和 PNPM_VERSION=11.22.0。
      - null
      - null
      - '| Node 版本过低 | Vercel 设置 Node 22.x；Cloudflare 设置 `NODE_VERSION=22` 和 `PNPM_VERSION=11.22.0`
        |'
      fact:
        fact_id: fact_69500073b5bfb8be9c7d38f6215c8094618c44b18055a755af56fb057d251b9e
        topic: 部署
        subject: Firefly 博客免费托管
        predicate: Cloudflare 环境变量
        object: NODE_VERSION=22 和 PNPM_VERSION=11.22.0
        statement: Cloudflare 上 Node 版本过低时，应设置 NODE_VERSION=22 和 PNPM_VERSION=11.22.0。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: '| Node 版本过低 | Vercel 设置 Node 22.x；Cloudflare 设置 `NODE_VERSION=22`
          和 `PNPM_VERSION=11.22.0` |'
        evidence_anchor: L198-L198
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 部署
      - Firefly 博客免费托管
      - GitHub 单文件上限
      - 100 MB
      - GitHub 单文件上限为 100 MB，文件过大推送失败时应压缩或改用图床。
      - null
      - null
      - '| 文件过大推送失败 | GitHub 单文件上限 100 MB，压缩或改用图床 |'
      fact:
        fact_id: fact_4b276bf4641d3c68b54ebf81fe36a8792cb7f08679a3f4c7dd3b92e71bb3f5c5
        topic: 部署
        subject: Firefly 博客免费托管
        predicate: GitHub 单文件上限
        object: 100 MB
        statement: GitHub 单文件上限为 100 MB，文件过大推送失败时应压缩或改用图床。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: '| 文件过大推送失败 | GitHub 单文件上限 100 MB，压缩或改用图床 |'
        evidence_anchor: L199-L199
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 域名与 HTTPS
      - Firefly 博客 HTTPS 资源
      - site_url 协议
      - https://
      - HTTPS 能打开但资源出现混合内容时，应把 site_url 从 http:// 改成 https:// 并重新构建。
      - null
      - null
      - '| HTTPS 能开但资源混合内容 | `site_url` 还是 `http://` | 改成 `https://` 并重新构建 |'
      fact:
        fact_id: fact_6d9d8c2dea5aaa8ac80bdca84bc5b647f0eff66f8236c1c6e9adc98c5321a123
        topic: 域名与 HTTPS
        subject: Firefly 博客 HTTPS 资源
        predicate: site_url 协议
        object: https://
        statement: HTTPS 能打开但资源出现混合内容时，应把 site_url 从 http:// 改成 https:// 并重新构建。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: '| HTTPS 能开但资源混合内容 | `site_url` 还是 `http://` | 改成 `https://`
          并重新构建 |'
        evidence_anchor: L209-L209
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 相册恢复
      - Firefly 博客相册
      - 未入库时的恢复方式
      - 无法通过 Git 恢复
      - 如果相册没有入库，public/gallery 不在 Git 里，git checkout 和 git restore 都无法恢复。
      - null
      - null
      - '- 如果相册没有入库（服务器路线的默认做法），`public/gallery` 不在 Git 里，`git checkout`、`git restore`
        都**无法恢复**'
      fact:
        fact_id: fact_ec8d3bf44767ef7bdc778e1d5446862859ed60d5d0967ae28479093b780b32db
        topic: 相册恢复
        subject: Firefly 博客相册
        predicate: 未入库时的恢复方式
        object: 无法通过 Git 恢复
        statement: 如果相册没有入库，public/gallery 不在 Git 里，git checkout 和 git restore 都无法恢复。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: '- 如果相册没有入库（服务器路线的默认做法），`public/gallery` 不在 Git 里，`git checkout`、`git
          restore` 都**无法恢复**'
        evidence_anchor: L217-L217
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 相册恢复
      - Firefly 博客相册
      - 恢复前提
      - 有备份
      - 相册被 git clean -fdx 删除后，能恢复的前提是有备份。
      - null
      - null
      - '- 能恢复的前提是：你有备份'
      fact:
        fact_id: fact_28b1cb530a1581dd979eee07e0ac8839f6c72417a40362b9d9aaeb472ea6a0c2
        topic: 相册恢复
        subject: Firefly 博客相册
        predicate: 恢复前提
        object: 有备份
        statement: 相册被 git clean -fdx 删除后，能恢复的前提是有备份。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: '- 能恢复的前提是：你有备份'
        evidence_anchor: L219-L219
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 备份
      - Firefly 博客相册和音乐
      - 备份要求
      - 单独备份
      - 相册和音乐要单独备份，public/gallery 和 public/assets/music 应定期压缩备份并下载到本地。
      - null
      - null
      - '- 给 `public/gallery` 做定期压缩备份，并下载到本地

        - 音乐目录 `public/assets/music` 同样处理'
      fact:
        fact_id: fact_3c59b47a7cf110e7961a6e44993d8f80002b59c2d377e1121939da8b64426b0f
        topic: 备份
        subject: Firefly 博客相册和音乐
        predicate: 备份要求
        object: 单独备份
        statement: 相册和音乐要单独备份，public/gallery 和 public/assets/music 应定期压缩备份并下载到本地。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: '- 给 `public/gallery` 做定期压缩备份，并下载到本地

          - 音乐目录 `public/assets/music` 同样处理'
        evidence_anchor: L249-L250
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 相册恢复
      - Firefly 博客服务器
      - 禁止执行的危险命令
      - git clean -fdx
      - 在服务器上永远不要执行 git clean -fdx。
      - null
      - null
      - '- 在服务器上永远不要执行 `git clean -fdx`'
      fact:
        fact_id: fact_94148265ee1e786508c2dc3c9663e9225797467ccb821b63b2fd4cf8992c9c0a
        topic: 相册恢复
        subject: Firefly 博客服务器
        predicate: 禁止执行的危险命令
        object: git clean -fdx
        statement: 在服务器上永远不要执行 git clean -fdx。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: '- 在服务器上永远不要执行 `git clean -fdx`'
        evidence_anchor: L251-L251
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    - identity:
      - ff_firefly-tutorial-08-faq_md_449398c7
      - 求助信息
      - Firefly 博客求助
      - 应提供的信息
      - 操作、环境、完整报错、改动、问题范围、线上信息
      - 向别人求助时应一次性提供正在做什么、环境信息、完整报错、改过什么、问题范围和线上信息。
      - null
      - null
      - 如果自己排查不出来，向别人求助时请一次性提供：
      fact:
        fact_id: fact_858fa4957b30a1ef288f9a2bfe1b2145e382bd0de26c97b612d340abc6b08985
        topic: 求助信息
        subject: Firefly 博客求助
        predicate: 应提供的信息
        object: 操作、环境、完整报错、改动、问题范围、线上信息
        statement: 向别人求助时应一次性提供正在做什么、环境信息、完整报错、改过什么、问题范围和线上信息。
        visibility: public
        source_doc_id: ff_firefly-tutorial-08-faq_md_449398c7
        evidence_quote: 如果自己排查不出来，向别人求助时请一次性提供：
        evidence_anchor: L256-L256
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:18+00:00'
        updated_at: '2026-12-29T08:35:18+00:00'
    reviews: []
---

## 摘要

这是 Firefly 博客搭建系列教程的最后一篇 FAQ，按现象整理了排查顺序、安装依赖、本地预览、构建失败、404 与样式图片问题、文章与搜索、字体下载、部署、域名 HTTPS、相册误删恢复及求助信息等常见问题。文中强调线上不生效多因未重新构建或文件未同步，并提醒不要执行 git clean -fdx、不要直接修改 dist/，相册和音乐要单独备份。

## 主张

- 遇到异常时，Firefly 博客排查问题应先确认命令、版本、本地、构建和同步。（`fact_8484d67aa430924a87c342875e6e1f46e8b71eb10c033bacd9172255b85be02b`，`L6-L6`，现行）
- Firefly 博客要求 Node 版本不低于 22.23.0。（`fact_0b93ba6381176973e9a2212c47276e2983d99e6e7558fc4def2bcac38e950aa1`，`L9-L9`，现行）
- Firefly 博客要求 pnpm 版本为 11.22.0。（`fact_28efcde95ae573b681efd69267dece286e5df079cacbe4d3feb65700612ffd8d`，`L9-L9`，现行）
- 很多线上不生效的问题，最后都发现是没有重新构建或文件没有同步。（`fact_010a37e6fc37d30d24075db3a543556c069d3701163c26fbf0f3ae4ea4a950a3`，`L14-L14`，现行）
- 安装依赖时报 only-allow pnpm 时，应删除 node_modules 并改用 pnpm install。（`fact_9ea7d6848db6b1dfac00bd72e591e429817ae09ae4aef08316fdf9b6f5723f03`，`L24-L24`，现行）
- pnpm install 很慢或超时时，可执行 pnpm config set registry https://registry.npmmirror.com 后重试。（`fact_9424fc8f5d915e2f7339d018b056ad8f00c4eb73df79886039eecf00627cb971`，`L25-L25`，现行）
- 本地预览端口 4321 被占用时，可用 pnpm dev --port 4322 启动。（`fact_5d6072241974bde2329f48504c95e8148217ac2b97e4d34794586b2403fabf03`，`L34-L34`，现行）
- Pagefind 索引只在构建后生成，搜索页搜不到文章时可执行 pnpm build 并用 pnpm preview 预览。（`fact_7bb1a6d9552fe3b35a5632fa746261f60d6c1403f88514f1bd81c48c7559ebce`，`L36-L36`，现行）
- 开发模式会显示草稿文章，正式构建会排除草稿。（`fact_ea631cfd90f654e2d17e50e3a642b363aa06c72e9e73f481eb266c080f7d8e0b`，`L37-L37`，现行）
- 构建失败时不要只看最后一行，应向上找第一条 Error 或 InvalidContentEntryDataError。（`fact_1174ef074a64b9dd7596245f2f22716a22d0360d6f51ca3b93716f150728107d`，`L48-L48`，现行）
- published 日期应写成 2026-11-07 且不加引号。（`fact_452cafde8408c5cc7e610df246c46533bc5c778f0b6d2e4ecf9815bb18ed3bf1`，`L63-L63`，现行）
- 构建内存不足时，可临时关闭 OG 图生成，即设置 siteConfig.post.generateOgImages = false。（`fact_aa9e71d0424947c466067290ba1310b9fa74a308fb8544ff3d09a8b76cf07667`，`L80-L80`，现行）
- 构建输出中提示 src/content/dynamic 和 src/content/projects 没有匹配文件不是错误，只要 dist/index.html 生成成功即可忽略。（`fact_3fe4b07f8ca1e6b2601d32d70334e99577b6ea18a457d5ec58efaf1e7f9db1bd`，`L94-L94`，现行）
- 站点使用 trailingSlash: "always" 时，站内链接应带尾斜杠，例如 /posts/hello/。（`fact_d1a30b3645dce89c96dcc575fa266335776e3707042d6050107f967d5b325b3b`，`L104-L104`，现行）
- pages 开关为 false 时，关闭的页面返回 404 是预期行为。（`fact_91f8de11777a02e396d91778b5f0781ec299dd8a6582264fd25d8c4abe104848`，`L106-L106`，现行）
- 样式错乱时不应直接修改 dist/，应改 src/ 并重新构建。（`fact_6d6b6c4dd037fc2a5f846eae09170f766014ac9c2525945f586fd3a4e5e8677b`，`L112-L112`，现行）
- 外部图片防盗链导致 403 时，可在 siteConfig.imageOptimization.noReferrerDomains 添加域名。（`fact_33f219cfc375d8476dbb138ba5391f8c05fc4eaf0c214eb626ff5958a2816ffe`，`L124-L124`，现行）
- 本地开发模式没有 Pagefind 索引，因此搜不到是正常现象。（`fact_aa6ff20edbea070e763fa56169f3e49ea811a3c365b7b6fb79738132bd78b44b`，`L144-L144`，现行）
- 线上搜不到时，平台构建命令应设置为 pnpm build。（`fact_98c2d6436791c35b34babc5004e8693ed9ec44931fd798242523dc6c20748bfd`，`L146-L146`，现行）
- 字体 CDN 长期下载失败时，可把字体文件放到 public/assets/fonts/，并在 fontConfig.ts 的 fontsList 添加 provider: "local" 的定义。（`fact_62a102e69bdbc8c1b08285f1c3468c760e248f3828d8a46420c150d0ea370825`，`L161-L163`，现行）
- 云服务器首页 404 时，应检查 Nginx 的 root 是否为 /var/www/blog_firefly/dist。（`fact_84ef8aa10ce257953310fc33c4c8eea7a219e4b316a882787400b468dba1ca3d`，`L174-L174`，现行）
- 免费托管构建成功但页面 404 时，应检查 Output Directory 是否为 dist。（`fact_a02b2b22c96236344245d4faf74704b004909b6f4d041f7fd1b4f6fbe1f65f14`，`L193-L193`，现行）
- Cloudflare 上 Node 版本过低时，应设置 NODE_VERSION=22 和 PNPM_VERSION=11.22.0。（`fact_69500073b5bfb8be9c7d38f6215c8094618c44b18055a755af56fb057d251b9e`，`L198-L198`，现行）
- GitHub 单文件上限为 100 MB，文件过大推送失败时应压缩或改用图床。（`fact_4b276bf4641d3c68b54ebf81fe36a8792cb7f08679a3f4c7dd3b92e71bb3f5c5`，`L199-L199`，现行）
- HTTPS 能打开但资源出现混合内容时，应把 site_url 从 http:// 改成 https:// 并重新构建。（`fact_6d9d8c2dea5aaa8ac80bdca84bc5b647f0eff66f8236c1c6e9adc98c5321a123`，`L209-L209`，现行）
- 如果相册没有入库，public/gallery 不在 Git 里，git checkout 和 git restore 都无法恢复。（`fact_ec8d3bf44767ef7bdc778e1d5446862859ed60d5d0967ae28479093b780b32db`，`L217-L217`，现行）
- 相册被 git clean -fdx 删除后，能恢复的前提是有备份。（`fact_28b1cb530a1581dd979eee07e0ac8839f6c72417a40362b9d9aaeb472ea6a0c2`，`L219-L219`，现行）
- 相册和音乐要单独备份，public/gallery 和 public/assets/music 应定期压缩备份并下载到本地。（`fact_3c59b47a7cf110e7961a6e44993d8f80002b59c2d377e1121939da8b64426b0f`，`L249-L250`，现行）
- 在服务器上永远不要执行 git clean -fdx。（`fact_94148265ee1e786508c2dc3c9663e9225797467ccb821b63b2fd4cf8992c9c0a`，`L251-L251`，现行）
- 向别人求助时应一次性提供正在做什么、环境信息、完整报错、改过什么、问题范围和线上信息。（`fact_858fa4957b30a1ef288f9a2bfe1b2145e382bd0de26c97b612d340abc6b08985`，`L256-L256`，现行）

## 相关

（暂无已核实的双链）

## 来源

- 原始文档：`ff_firefly-tutorial-08-faq_md_449398c7`（`public/raw/firefly/ff_firefly-tutorial-08-faq_md_449398c7.md`）
