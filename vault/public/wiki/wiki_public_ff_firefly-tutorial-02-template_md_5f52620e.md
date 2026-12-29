---
id: wiki_public_ff_firefly-tutorial-02-template_md_5f52620e
title: Firefly 博客搭建教程（二）：拿到模板并本地跑起来（编译）
source_type: wiki
source_path: firefly-tutorial-02-template.md
source_hash: sha256:5f3be12440cf3075e949483e648c43b26dd0068baf409aee33042e57c20d13b7
visibility: public
updated_at: '2026-11-07'
tags:
- 教程
- 博客
- Astro
- Windows
status: active
supersedes: []
layer: wiki
summary: 本文介绍如何获取 Firefly 静态博客模板并在本地运行：可通过 Fork 后浅克隆、直接克隆官方仓库或下载 ZIP 获取模板，使用 pnpm
  安装依赖并启动本地预览。Firefly 基于 Astro 和 Svelte，项目只支持 pnpm，开发模式不生成最终构建产物。
entities:
- Firefly
- Git
- Node.js
- pnpm
- Trae
- GitHub
- Astro
- Svelte
- Markdown
- React
- Vue
- Gitee
- Pagefind
- npm
- yarn
extra:
  m3:
    version: 1
    raw_doc_id: ff_firefly-tutorial-02-template_md_5f52620e
    fingerprint: sha256:af945a6f2dc6641ea4b390f7e07f6ded0565d83cd076223910630e18fbcad6a3
    facts:
    - identity:
      - ff_firefly-tutorial-02-template_md_5f52620e
      - Firefly 模板
      - Firefly
      - 技术基础
      - Astro + Svelte
      - Firefly 是一个基于 Astro 和 Svelte 的静态博客模板。
      - null
      - null
      - Firefly 是一个基于 **Astro + Svelte** 的静态博客模板
      fact:
        fact_id: fact_a79ce7bdf41eb9f3dffb71e2eab7dc7aadc9f0fe7604f61d17d41398bcbe5137
        topic: Firefly 模板
        subject: Firefly
        predicate: 技术基础
        object: Astro + Svelte
        statement: Firefly 是一个基于 Astro 和 Svelte 的静态博客模板。
        visibility: public
        source_doc_id: ff_firefly-tutorial-02-template_md_5f52620e
        evidence_quote: Firefly 是一个基于 **Astro + Svelte** 的静态博客模板
        evidence_anchor: L12-L12
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 1.0
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:10+00:00'
        updated_at: '2026-12-29T08:31:10+00:00'
    - identity:
      - ff_firefly-tutorial-02-template_md_5f52620e
      - Firefly 模板
      - Firefly
      - 配置位置
      - src/config
      - Firefly 的标题、头像、导航和页面开关都在 src/config 中修改。
      - null
      - null
      - 标题、头像、导航、页面开关都在 `src/config` 里改
      fact:
        fact_id: fact_0552dbab5954048f4c1e72d3c41c0982aaf8150702cafd67f24cf5f7460fd4d0
        topic: Firefly 模板
        subject: Firefly
        predicate: 配置位置
        object: src/config
        statement: Firefly 的标题、头像、导航和页面开关都在 src/config 中修改。
        visibility: public
        source_doc_id: ff_firefly-tutorial-02-template_md_5f52620e
        evidence_quote: 标题、头像、导航、页面开关都在 `src/config` 里改
        evidence_anchor: L16-L16
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 1.0
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:10+00:00'
        updated_at: '2026-12-29T08:31:10+00:00'
    - identity:
      - ff_firefly-tutorial-02-template_md_5f52620e
      - Firefly 模板
      - Firefly
      - 文章形式
      - Markdown 文件
      - Firefly 的每篇文章是一个 Markdown 文件，不需要后台和数据库。
      - null
      - null
      - 每篇文章就是一个 Markdown 文件，不需要后台和数据库
      fact:
        fact_id: fact_1b09892ca1e63ce01e1b3b0a020deaba597c872f1edf9b9cc0e61334971c8e24
        topic: Firefly 模板
        subject: Firefly
        predicate: 文章形式
        object: Markdown 文件
        statement: Firefly 的每篇文章是一个 Markdown 文件，不需要后台和数据库。
        visibility: public
        source_doc_id: ff_firefly-tutorial-02-template_md_5f52620e
        evidence_quote: 每篇文章就是一个 Markdown 文件，不需要后台和数据库
        evidence_anchor: L17-L17
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 1.0
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:10+00:00'
        updated_at: '2026-12-29T08:31:10+00:00'
    - identity:
      - ff_firefly-tutorial-02-template_md_5f52620e
      - Firefly 模板
      - Firefly
      - 构建产物
      - HTML/CSS/JS 文件
      - Firefly 构建后输出 HTML、CSS 和 JS 文件，可放在任何静态托管上。
      - null
      - null
      - 构建后是一堆 HTML/CSS/JS 文件，任何静态托管都能放
      fact:
        fact_id: fact_e7aa97e01d7c103f22e7cff310277b353110e308ad7651d71842051b78361e4a
        topic: Firefly 模板
        subject: Firefly
        predicate: 构建产物
        object: HTML/CSS/JS 文件
        statement: Firefly 构建后输出 HTML、CSS 和 JS 文件，可放在任何静态托管上。
        visibility: public
        source_doc_id: ff_firefly-tutorial-02-template_md_5f52620e
        evidence_quote: 构建后是一堆 HTML/CSS/JS 文件，任何静态托管都能放
        evidence_anchor: L18-L18
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 1.0
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:10+00:00'
        updated_at: '2026-12-29T08:31:10+00:00'
    - identity:
      - ff_firefly-tutorial-02-template_md_5f52620e
      - Firefly 模板
      - Firefly 官方仓库
      - 地址
      - https://github.com/CuteLeaf/Firefly
      - Firefly 的官方仓库地址是 https://github.com/CuteLeaf/Firefly。
      - null
      - null
      - '官方仓库地址是：


        ```text

        https://github.com/CuteLeaf/Firefly

        ```'
      fact:
        fact_id: fact_013db375bcd93c157c846b893327142710feeb0ef7812ba867b2f59bf3ad5865
        topic: Firefly 模板
        subject: Firefly 官方仓库
        predicate: 地址
        object: https://github.com/CuteLeaf/Firefly
        statement: Firefly 的官方仓库地址是 https://github.com/CuteLeaf/Firefly。
        visibility: public
        source_doc_id: ff_firefly-tutorial-02-template_md_5f52620e
        evidence_quote: '官方仓库地址是：


          ```text

          https://github.com/CuteLeaf/Firefly

          ```'
        evidence_anchor: L24-L28
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 1.0
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:10+00:00'
        updated_at: '2026-12-29T08:31:10+00:00'
    - identity:
      - ff_firefly-tutorial-02-template_md_5f52620e
      - Firefly 模板
      - 方式 A 的浅克隆命令
      - 作用
      - 只下载最新一次提交
      - 方式 A 中 git clone 的 --depth 1 参数表示只下载最新一次提交，不下载全部历史。
      - null
      - null
      - '`--depth 1` 表示只下载最新一次提交，不下载全部历史。'
      fact:
        fact_id: fact_d4a1f933cee77fce9a065d95b414747f6302ef2b0469f8c7349643abba67b054
        topic: Firefly 模板
        subject: 方式 A 的浅克隆命令
        predicate: 作用
        object: 只下载最新一次提交
        statement: 方式 A 中 git clone 的 --depth 1 参数表示只下载最新一次提交，不下载全部历史。
        visibility: public
        source_doc_id: ff_firefly-tutorial-02-template_md_5f52620e
        evidence_quote: '`--depth 1` 表示只下载最新一次提交，不下载全部历史。'
        evidence_anchor: L51-L51
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 1.0
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:10+00:00'
        updated_at: '2026-12-29T08:31:10+00:00'
    - identity:
      - ff_firefly-tutorial-02-template_md_5f52620e
      - Firefly 模板
      - 方式 C 解压后的项目根目录
      - package.json 位置
      - D:\blog\firefly
      - 方式 C 解压后应确认 package.json 直接位于 D:\blog\firefly 下，而不是多套一层 Firefly-main 目录。
      - null
      - null
      - 确认解压后 `package.json` 直接位于 `D:\blog\firefly` 下，而不是多套一层 `Firefly-main` 目录。
      fact:
        fact_id: fact_bf73347d9d4824beeb76d4e9a13cc20518e757bf2176121b8134401cd905f22f
        topic: Firefly 模板
        subject: 方式 C 解压后的项目根目录
        predicate: package.json 位置
        object: D:\blog\firefly
        statement: 方式 C 解压后应确认 package.json 直接位于 D:\blog\firefly 下，而不是多套一层 Firefly-main
          目录。
        visibility: public
        source_doc_id: ff_firefly-tutorial-02-template_md_5f52620e
        evidence_quote: 确认解压后 `package.json` 直接位于 `D:\blog\firefly` 下，而不是多套一层 `Firefly-main`
          目录。
        evidence_anchor: L68-L68
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 1.0
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:10+00:00'
        updated_at: '2026-12-29T08:31:10+00:00'
    - identity:
      - ff_firefly-tutorial-02-template_md_5f52620e
      - Firefly 模板
      - 方式 C 的压缩包
      - 建议用途
      - 临时看效果
      - 下载压缩包的方式只建议用来临时看效果。
      - null
      - null
      - 这个方式最简单，但后续更新模板要重新下载，也不方便部署。**只建议用来临时看效果。**
      fact:
        fact_id: fact_85be27d6b8128fce41fd79498455e6b16dec111ce035089c919dfc9c5f987a56
        topic: Firefly 模板
        subject: 方式 C 的压缩包
        predicate: 建议用途
        object: 临时看效果
        statement: 下载压缩包的方式只建议用来临时看效果。
        visibility: public
        source_doc_id: ff_firefly-tutorial-02-template_md_5f52620e
        evidence_quote: 这个方式最简单，但后续更新模板要重新下载，也不方便部署。**只建议用来临时看效果。**
        evidence_anchor: L70-L70
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 1.0
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:10+00:00'
        updated_at: '2026-12-29T08:31:10+00:00'
    - identity:
      - ff_firefly-tutorial-02-template_md_5f52620e
      - Firefly 模板
      - Firefly 项目
      - 依赖安装命令
      - pnpm install
      - Firefly 项目使用 pnpm install 安装依赖。
      - null
      - null
      - '确认当前目录是项目根目录（命令行提示符里能看到 `firefly`），执行：


        ```powershell

        pnpm install

        ```'
      fact:
        fact_id: fact_8a497898bfba6347038332ab9dd903ac9bfb6c8fe5ca8f5993a2d09f2944075f
        topic: Firefly 模板
        subject: Firefly 项目
        predicate: 依赖安装命令
        object: pnpm install
        statement: Firefly 项目使用 pnpm install 安装依赖。
        visibility: public
        source_doc_id: ff_firefly-tutorial-02-template_md_5f52620e
        evidence_quote: '确认当前目录是项目根目录（命令行提示符里能看到 `firefly`），执行：


          ```powershell

          pnpm install

          ```'
        evidence_anchor: L91-L95
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 1.0
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:10+00:00'
        updated_at: '2026-12-29T08:31:10+00:00'
    - identity:
      - ff_firefly-tutorial-02-template_md_5f52620e
      - Firefly 模板
      - Firefly 本地预览
      - 启动命令
      - pnpm dev
      - Firefly 本地预览通过 pnpm dev 启动。
      - null
      - null
      - '执行：


        ```powershell

        pnpm dev

        ```'
      fact:
        fact_id: fact_5148fae5bc29685794a84c15a67553811f894e27218e4573c1c82235b05fad20
        topic: Firefly 模板
        subject: Firefly 本地预览
        predicate: 启动命令
        object: pnpm dev
        statement: Firefly 本地预览通过 pnpm dev 启动。
        visibility: public
        source_doc_id: ff_firefly-tutorial-02-template_md_5f52620e
        evidence_quote: '执行：


          ```powershell

          pnpm dev

          ```'
        evidence_anchor: L112-L116
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 1.0
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:10+00:00'
        updated_at: '2026-12-29T08:31:10+00:00'
    - identity:
      - ff_firefly-tutorial-02-template_md_5f52620e
      - Firefly 模板
      - Firefly 本地预览
      - 默认访问地址
      - http://localhost:4321
      - Firefly 本地预览默认运行在 http://localhost:4321。
      - null
      - null
      - 这时打开浏览器，访问 <http://localhost:4321>，你会看到 Firefly 的首页，带有演示文章和示例图片。
      fact:
        fact_id: fact_91185dbb931361df9f0a615a3e862fa063884428bde1830a3e9c9e2e2e20435c
        topic: Firefly 模板
        subject: Firefly 本地预览
        predicate: 默认访问地址
        object: http://localhost:4321
        statement: Firefly 本地预览默认运行在 http://localhost:4321。
        visibility: public
        source_doc_id: ff_firefly-tutorial-02-template_md_5f52620e
        evidence_quote: 这时打开浏览器，访问 <http://localhost:4321>，你会看到 Firefly 的首页，带有演示文章和示例图片。
        evidence_anchor: L125-L125
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 1.0
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:10+00:00'
        updated_at: '2026-12-29T08:31:10+00:00'
    - identity:
      - ff_firefly-tutorial-02-template_md_5f52620e
      - Firefly 模板
      - Firefly 本地预览
      - 端口被占用时的启动命令
      - pnpm dev --port 4322
      - 如果 4321 端口被占用，可以用 pnpm dev --port 4322 换端口启动。
      - null
      - null
      - '如果 4321 端口被占用，可以换端口启动：


        ```powershell

        pnpm dev --port 4322

        ```'
      fact:
        fact_id: fact_8affda067f8cac4581b7f5bae2afda6d35563eb43a164b5ef9899e4deaaf1c73
        topic: Firefly 模板
        subject: Firefly 本地预览
        predicate: 端口被占用时的启动命令
        object: pnpm dev --port 4322
        statement: 如果 4321 端口被占用，可以用 pnpm dev --port 4322 换端口启动。
        visibility: public
        source_doc_id: ff_firefly-tutorial-02-template_md_5f52620e
        evidence_quote: '如果 4321 端口被占用，可以换端口启动：


          ```powershell

          pnpm dev --port 4322

          ```'
        evidence_anchor: L132-L136
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 1.0
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:10+00:00'
        updated_at: '2026-12-29T08:31:10+00:00'
    - identity:
      - ff_firefly-tutorial-02-template_md_5f52620e
      - Firefly 模板
      - Firefly 开发模式
      - Pagefind 索引生成时机
      - pnpm build 后
      - Firefly 开发模式下搜索页搜不到文章，因为 Pagefind 索引只在 pnpm build 后生成。
      - null
      - null
      - 搜索页搜不到文章 | Pagefind 索引只在 `pnpm build` 后生成
      fact:
        fact_id: fact_c9e5bf9d4d50596877577b1a95882c335cb6b0dadc42422a8514dcfa2b55ab40
        topic: Firefly 模板
        subject: Firefly 开发模式
        predicate: Pagefind 索引生成时机
        object: pnpm build 后
        statement: Firefly 开发模式下搜索页搜不到文章，因为 Pagefind 索引只在 pnpm build 后生成。
        visibility: public
        source_doc_id: ff_firefly-tutorial-02-template_md_5f52620e
        evidence_quote: 搜索页搜不到文章 | Pagefind 索引只在 `pnpm build` 后生成
        evidence_anchor: L144-L144
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 1.0
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:10+00:00'
        updated_at: '2026-12-29T08:31:10+00:00'
    - identity:
      - ff_firefly-tutorial-02-template_md_5f52620e
      - Firefly 模板
      - Firefly 开发模式
      - 草稿文章显示
      - 会显示草稿
      - Firefly 开发模式会显示草稿文章，正式构建会自动排除草稿。
      - null
      - null
      - 草稿文章在列表里出现了 | 开发模式会显示草稿，正式构建会自动排除
      fact:
        fact_id: fact_26350fb3bdeba84c121ca53e8ac7bd73c8ece67df185375a77a07c6a9fbf94cd
        topic: Firefly 模板
        subject: Firefly 开发模式
        predicate: 草稿文章显示
        object: 会显示草稿
        statement: Firefly 开发模式会显示草稿文章，正式构建会自动排除草稿。
        visibility: public
        source_doc_id: ff_firefly-tutorial-02-template_md_5f52620e
        evidence_quote: 草稿文章在列表里出现了 | 开发模式会显示草稿，正式构建会自动排除
        evidence_anchor: L145-L145
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 1.0
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:10+00:00'
        updated_at: '2026-12-29T08:31:10+00:00'
    - identity:
      - ff_firefly-tutorial-02-template_md_5f52620e
      - Firefly 模板
      - Firefly 开发模式
      - dist 目录生成
      - 不生成
      - Firefly 开发模式不生成 dist/ 目录，只提供实时页面。
      - null
      - null
      - 看不到最终产物 | 开发模式不生成 `dist/`，只提供实时页面
      fact:
        fact_id: fact_93d070e290bc5788becc9fb8030b49436b69b21bc07549bb6134f19bd5d02f68
        topic: Firefly 模板
        subject: Firefly 开发模式
        predicate: dist 目录生成
        object: 不生成
        statement: Firefly 开发模式不生成 dist/ 目录，只提供实时页面。
        visibility: public
        source_doc_id: ff_firefly-tutorial-02-template_md_5f52620e
        evidence_quote: 看不到最终产物 | 开发模式不生成 `dist/`，只提供实时页面
        evidence_anchor: L146-L146
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 1.0
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:10+00:00'
        updated_at: '2026-12-29T08:31:10+00:00'
    - identity:
      - ff_firefly-tutorial-02-template_md_5f52620e
      - Firefly 模板
      - Firefly 项目
      - 站点配置目录
      - src/config/
      - Firefly 的全部站点配置位于 src/config/，用于修改标题、头像、导航和页面开关。
      - null
      - null
      - '`src/config/` | 全部站点配置 | 改标题、头像、导航、页面开关'
      fact:
        fact_id: fact_9367521b496a9c40aa81ef59b02d7a5e79abf5f9dcac26f7469e01246681b058
        topic: Firefly 模板
        subject: Firefly 项目
        predicate: 站点配置目录
        object: src/config/
        statement: Firefly 的全部站点配置位于 src/config/，用于修改标题、头像、导航和页面开关。
        visibility: public
        source_doc_id: ff_firefly-tutorial-02-template_md_5f52620e
        evidence_quote: '`src/config/` | 全部站点配置 | 改标题、头像、导航、页面开关'
        evidence_anchor: L156-L156
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 1.0
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:10+00:00'
        updated_at: '2026-12-29T08:31:10+00:00'
    - identity:
      - ff_firefly-tutorial-02-template_md_5f52620e
      - Firefly 模板
      - Firefly 项目
      - 文章目录
      - src/content/posts/
      - Firefly 的所有文章位于 src/content/posts/，通过新建 .md 文件写文章。
      - null
      - null
      - '`src/content/posts/` | 所有文章 | 新建 `.md` 文件写文章'
      fact:
        fact_id: fact_2087ffe90a0b2b4f6e6c08fb908ed28dea5ea2648b3de9b931d396720a56e596
        topic: Firefly 模板
        subject: Firefly 项目
        predicate: 文章目录
        object: src/content/posts/
        statement: Firefly 的所有文章位于 src/content/posts/，通过新建 .md 文件写文章。
        visibility: public
        source_doc_id: ff_firefly-tutorial-02-template_md_5f52620e
        evidence_quote: '`src/content/posts/` | 所有文章 | 新建 `.md` 文件写文章'
        evidence_anchor: L157-L157
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 1.0
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:10+00:00'
        updated_at: '2026-12-29T08:31:10+00:00'
    - identity:
      - ff_firefly-tutorial-02-template_md_5f52620e
      - Firefly 模板
      - Firefly 项目
      - 静态资源目录
      - public/
      - Firefly 的 public/ 目录中的静态资源会原样复制到网站。
      - null
      - null
      - '`public/` | 原样复制到网站的静态资源 | 放相册图片、音乐、favicon'
      fact:
        fact_id: fact_a1709ff0d24e8f7a6b01b60d58624d86e53280f0f5f9804bbae5cd91e0c2a33a
        topic: Firefly 模板
        subject: Firefly 项目
        predicate: 静态资源目录
        object: public/
        statement: Firefly 的 public/ 目录中的静态资源会原样复制到网站。
        visibility: public
        source_doc_id: ff_firefly-tutorial-02-template_md_5f52620e
        evidence_quote: '`public/` | 原样复制到网站的静态资源 | 放相册图片、音乐、favicon'
        evidence_anchor: L159-L159
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 1.0
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:10+00:00'
        updated_at: '2026-12-29T08:31:10+00:00'
    - identity:
      - ff_firefly-tutorial-02-template_md_5f52620e
      - Firefly 模板
      - Firefly 项目
      - 图片自动压缩目录
      - src/assets/
      - 放在 src/assets/ 的图片会被自动压缩，适合头像、Logo 和封面。
      - null
      - null
      - '`src/assets/`：放在这里的图片会被自动压缩，适合头像、Logo、封面。'
      fact:
        fact_id: fact_6fb5fd11b99c3e6986ae225b50748f742a912e20458b078607871e51b47cc36d
        topic: Firefly 模板
        subject: Firefly 项目
        predicate: 图片自动压缩目录
        object: src/assets/
        statement: 放在 src/assets/ 的图片会被自动压缩，适合头像、Logo 和封面。
        visibility: public
        source_doc_id: ff_firefly-tutorial-02-template_md_5f52620e
        evidence_quote: '`src/assets/`：放在这里的图片会被自动压缩，适合头像、Logo、封面。'
        evidence_anchor: L164-L164
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 1.0
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:10+00:00'
        updated_at: '2026-12-29T08:31:10+00:00'
    - identity:
      - ff_firefly-tutorial-02-template_md_5f52620e
      - Firefly 模板
      - Firefly 项目
      - 文章头部字段配置
      - src/content.config.ts
      - src/content.config.ts 规定文章头部可以写哪些字段。
      - null
      - null
      - '`src/content.config.ts`：规定文章头部可以写哪些字段，第 4 篇会详细讲。'
      fact:
        fact_id: fact_5ad1899d34f363b2f675e80e7a69a01fc73a4700ac9cfc8f33d62b25cebbed95
        topic: Firefly 模板
        subject: Firefly 项目
        predicate: 文章头部字段配置
        object: src/content.config.ts
        statement: src/content.config.ts 规定文章头部可以写哪些字段。
        visibility: public
        source_doc_id: ff_firefly-tutorial-02-template_md_5f52620e
        evidence_quote: '`src/content.config.ts`：规定文章头部可以写哪些字段，第 4 篇会详细讲。'
        evidence_anchor: L165-L165
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 1.0
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:10+00:00'
        updated_at: '2026-12-29T08:31:10+00:00'
    - identity:
      - ff_firefly-tutorial-02-template_md_5f52620e
      - Firefly 模板
      - Firefly 项目
      - 包管理器限制
      - 只支持 pnpm
      - Firefly 项目只支持 pnpm，使用 npm 或 yarn 安装会被直接拒绝。
      - null
      - null
      - 'pnpm 和 npm、yarn 一样都是包管理器，但这个项目只支持 pnpm：


        - `package.json` 里写了 `"preinstall": "npx only-allow pnpm"`，用 npm 或 yarn 安装会被直接拒绝。'
      fact:
        fact_id: fact_573eaf9500b922552b918d30d3bc51a6ca34fade932247e697347deee4f8f30a
        topic: Firefly 模板
        subject: Firefly 项目
        predicate: 包管理器限制
        object: 只支持 pnpm
        statement: Firefly 项目只支持 pnpm，使用 npm 或 yarn 安装会被直接拒绝。
        visibility: public
        source_doc_id: ff_firefly-tutorial-02-template_md_5f52620e
        evidence_quote: 'pnpm 和 npm、yarn 一样都是包管理器，但这个项目只支持 pnpm：


          - `package.json` 里写了 `"preinstall": "npx only-allow pnpm"`，用 npm 或 yarn
          安装会被直接拒绝。'
        evidence_anchor: L169-L171
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 1.0
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:10+00:00'
        updated_at: '2026-12-29T08:31:10+00:00'
    - identity:
      - ff_firefly-tutorial-02-template_md_5f52620e
      - Firefly 模板
      - Firefly 项目
      - preinstall 配置
      - npx only-allow pnpm
      - Firefly 项目的 package.json 在 preinstall 中写了 npx only-allow pnpm。
      - null
      - null
      - '`package.json` 里写了 `"preinstall": "npx only-allow pnpm"`'
      fact:
        fact_id: fact_2040b8cf4139d04f67cd68f6abaabc211074ef24fb36afe4317ad5e4d0ec8df6
        topic: Firefly 模板
        subject: Firefly 项目
        predicate: preinstall 配置
        object: npx only-allow pnpm
        statement: Firefly 项目的 package.json 在 preinstall 中写了 npx only-allow pnpm。
        visibility: public
        source_doc_id: ff_firefly-tutorial-02-template_md_5f52620e
        evidence_quote: '`package.json` 里写了 `"preinstall": "npx only-allow pnpm"`'
        evidence_anchor: L171-L171
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 1.0
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:10+00:00'
        updated_at: '2026-12-29T08:31:10+00:00'
    - identity:
      - ff_firefly-tutorial-02-template_md_5f52620e
      - Firefly 模板
      - Firefly 项目
      - 锁文件
      - pnpm-lock.yaml
      - Firefly 项目自带 pnpm-lock.yaml，只有用 pnpm 才能保证依赖版本完全一致。
      - null
      - null
      - 项目自带 `pnpm-lock.yaml`，只有用 pnpm 才能保证依赖版本完全一致。
      fact:
        fact_id: fact_69cd885eb9f496fd343706a216956b676b33aa9b3098be29cb8b91c9bd143104
        topic: Firefly 模板
        subject: Firefly 项目
        predicate: 锁文件
        object: pnpm-lock.yaml
        statement: Firefly 项目自带 pnpm-lock.yaml，只有用 pnpm 才能保证依赖版本完全一致。
        visibility: public
        source_doc_id: ff_firefly-tutorial-02-template_md_5f52620e
        evidence_quote: 项目自带 `pnpm-lock.yaml`，只有用 pnpm 才能保证依赖版本完全一致。
        evidence_anchor: L172-L172
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 1.0
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:10+00:00'
        updated_at: '2026-12-29T08:31:10+00:00'
    - identity:
      - ff_firefly-tutorial-02-template_md_5f52620e
      - Firefly 模板
      - Firefly 项目
      - Node 版本要求
      - 22.23.0 以上
      - Firefly 项目要求 Node 版本升级到 22.23.0 以上，否则 pnpm install 会报 ERR_PNPM_UNSUPPORTED_ENGINE。
      - null
      - null
      - '`pnpm install` 报 `ERR_PNPM_UNSUPPORTED_ENGINE` | Node 版本太低 | 升级到 Node 22.23.0
        以上'
      fact:
        fact_id: fact_a99ded0b80ec803f5d4a0af6bb4bdde0375fa8a75e6a7a1157f52c59b373526d
        topic: Firefly 模板
        subject: Firefly 项目
        predicate: Node 版本要求
        object: 22.23.0 以上
        statement: Firefly 项目要求 Node 版本升级到 22.23.0 以上，否则 pnpm install 会报 ERR_PNPM_UNSUPPORTED_ENGINE。
        visibility: public
        source_doc_id: ff_firefly-tutorial-02-template_md_5f52620e
        evidence_quote: '`pnpm install` 报 `ERR_PNPM_UNSUPPORTED_ENGINE` | Node 版本太低
          | 升级到 Node 22.23.0 以上'
        evidence_anchor: L182-L182
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 1.0
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:10+00:00'
        updated_at: '2026-12-29T08:31:10+00:00'
    reviews: []
---

## 摘要

本文介绍如何获取 Firefly 静态博客模板并在本地运行：可通过 Fork 后浅克隆、直接克隆官方仓库或下载 ZIP 获取模板，使用 pnpm 安装依赖并启动本地预览。Firefly 基于 Astro 和 Svelte，项目只支持 pnpm，开发模式不生成最终构建产物。

## 主张

- Firefly 是一个基于 Astro 和 Svelte 的静态博客模板。（`fact_a79ce7bdf41eb9f3dffb71e2eab7dc7aadc9f0fe7604f61d17d41398bcbe5137`，`L12-L12`，现行）
- Firefly 的标题、头像、导航和页面开关都在 src/config 中修改。（`fact_0552dbab5954048f4c1e72d3c41c0982aaf8150702cafd67f24cf5f7460fd4d0`，`L16-L16`，现行）
- Firefly 的每篇文章是一个 Markdown 文件，不需要后台和数据库。（`fact_1b09892ca1e63ce01e1b3b0a020deaba597c872f1edf9b9cc0e61334971c8e24`，`L17-L17`，现行）
- Firefly 构建后输出 HTML、CSS 和 JS 文件，可放在任何静态托管上。（`fact_e7aa97e01d7c103f22e7cff310277b353110e308ad7651d71842051b78361e4a`，`L18-L18`，现行）
- Firefly 的官方仓库地址是 https://github.com/CuteLeaf/Firefly。（`fact_013db375bcd93c157c846b893327142710feeb0ef7812ba867b2f59bf3ad5865`，`L24-L28`，现行）
- 方式 A 中 git clone 的 --depth 1 参数表示只下载最新一次提交，不下载全部历史。（`fact_d4a1f933cee77fce9a065d95b414747f6302ef2b0469f8c7349643abba67b054`，`L51-L51`，现行）
- 方式 C 解压后应确认 package.json 直接位于 D:\blog\firefly 下，而不是多套一层 Firefly-main 目录。（`fact_bf73347d9d4824beeb76d4e9a13cc20518e757bf2176121b8134401cd905f22f`，`L68-L68`，现行）
- 下载压缩包的方式只建议用来临时看效果。（`fact_85be27d6b8128fce41fd79498455e6b16dec111ce035089c919dfc9c5f987a56`，`L70-L70`，现行）
- Firefly 项目使用 pnpm install 安装依赖。（`fact_8a497898bfba6347038332ab9dd903ac9bfb6c8fe5ca8f5993a2d09f2944075f`，`L91-L95`，现行）
- Firefly 本地预览通过 pnpm dev 启动。（`fact_5148fae5bc29685794a84c15a67553811f894e27218e4573c1c82235b05fad20`，`L112-L116`，现行）
- Firefly 本地预览默认运行在 http://localhost:4321。（`fact_91185dbb931361df9f0a615a3e862fa063884428bde1830a3e9c9e2e2e20435c`，`L125-L125`，现行）
- 如果 4321 端口被占用，可以用 pnpm dev --port 4322 换端口启动。（`fact_8affda067f8cac4581b7f5bae2afda6d35563eb43a164b5ef9899e4deaaf1c73`，`L132-L136`，现行）
- Firefly 开发模式下搜索页搜不到文章，因为 Pagefind 索引只在 pnpm build 后生成。（`fact_c9e5bf9d4d50596877577b1a95882c335cb6b0dadc42422a8514dcfa2b55ab40`，`L144-L144`，现行）
- Firefly 开发模式会显示草稿文章，正式构建会自动排除草稿。（`fact_26350fb3bdeba84c121ca53e8ac7bd73c8ece67df185375a77a07c6a9fbf94cd`，`L145-L145`，现行）
- Firefly 开发模式不生成 dist/ 目录，只提供实时页面。（`fact_93d070e290bc5788becc9fb8030b49436b69b21bc07549bb6134f19bd5d02f68`，`L146-L146`，现行）
- Firefly 的全部站点配置位于 src/config/，用于修改标题、头像、导航和页面开关。（`fact_9367521b496a9c40aa81ef59b02d7a5e79abf5f9dcac26f7469e01246681b058`，`L156-L156`，现行）
- Firefly 的所有文章位于 src/content/posts/，通过新建 .md 文件写文章。（`fact_2087ffe90a0b2b4f6e6c08fb908ed28dea5ea2648b3de9b931d396720a56e596`，`L157-L157`，现行）
- Firefly 的 public/ 目录中的静态资源会原样复制到网站。（`fact_a1709ff0d24e8f7a6b01b60d58624d86e53280f0f5f9804bbae5cd91e0c2a33a`，`L159-L159`，现行）
- 放在 src/assets/ 的图片会被自动压缩，适合头像、Logo 和封面。（`fact_6fb5fd11b99c3e6986ae225b50748f742a912e20458b078607871e51b47cc36d`，`L164-L164`，现行）
- src/content.config.ts 规定文章头部可以写哪些字段。（`fact_5ad1899d34f363b2f675e80e7a69a01fc73a4700ac9cfc8f33d62b25cebbed95`，`L165-L165`，现行）
- Firefly 项目只支持 pnpm，使用 npm 或 yarn 安装会被直接拒绝。（`fact_573eaf9500b922552b918d30d3bc51a6ca34fade932247e697347deee4f8f30a`，`L169-L171`，现行）
- Firefly 项目的 package.json 在 preinstall 中写了 npx only-allow pnpm。（`fact_2040b8cf4139d04f67cd68f6abaabc211074ef24fb36afe4317ad5e4d0ec8df6`，`L171-L171`，现行）
- Firefly 项目自带 pnpm-lock.yaml，只有用 pnpm 才能保证依赖版本完全一致。（`fact_69cd885eb9f496fd343706a216956b676b33aa9b3098be29cb8b91c9bd143104`，`L172-L172`，现行）
- Firefly 项目要求 Node 版本升级到 22.23.0 以上，否则 pnpm install 会报 ERR_PNPM_UNSUPPORTED_ENGINE。（`fact_a99ded0b80ec803f5d4a0af6bb4bdde0375fa8a75e6a7a1157f52c59b373526d`，`L182-L182`，现行）

## 相关

（暂无已核实的双链）

## 来源

- 原始文档：`ff_firefly-tutorial-02-template_md_5f52620e`（`public/raw/firefly/ff_firefly-tutorial-02-template_md_5f52620e.md`）
