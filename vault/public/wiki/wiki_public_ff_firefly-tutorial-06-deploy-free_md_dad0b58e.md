---
id: wiki_public_ff_firefly-tutorial-06-deploy-free_md_dad0b58e
title: Firefly 博客搭建教程（六）：免费的部署（编译）
source_type: wiki
source_path: firefly-tutorial-06-deploy-free.md
source_hash: sha256:8b07858545f908f180be2373a424ed770380ff65d1b038128db452afb5a11721
visibility: public
updated_at: '2026-11-07'
tags:
- 教程
- 部署
- Vercel
- Cloudflare
status: active
supersedes: []
layer: wiki
summary: 文章介绍 Firefly 博客的免费部署方案：将 GitHub 仓库交给 Vercel 或 Cloudflare Pages 自动构建并发布，无需自购服务器；需先确认
  site_url、把相册和音乐资源提交进 Git 并本地构建通过，部署后再回填免费域名。文中还给出平台配置、验收清单、日常更新流程及常见问题处理。
entities:
- Firefly
- GitHub
- Vercel
- Cloudflare Pages
- Astro
- Nginx
- Node
- pnpm
- GitHub Pages
- CuteLeaf/Firefly
- Cloudflare
extra:
  m3:
    version: 1
    raw_doc_id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
    fingerprint: sha256:a7615819e9aa56f92eccfe7be734a292040d476c9f0f2ecb94ceb6d34c6afdb6
    facts:
    - identity:
      - ff_firefly-tutorial-06-deploy-free_md_dad0b58e
      - 免费托管
      - 免费托管平台
      - 核心流程
      - 拉取仓库、云端构建、发布 dist
      - 免费托管平台从 GitHub 拉取仓库，在云端执行 pnpm build，并把 dist/ 发布到平台提供的域名。
      - null
      - null
      - "从 GitHub 拉取你的仓库\n        │\n        ▼\n在云端执行 pnpm build\n        │\n    \
        \    ▼\n把 dist/ 发布到平台提供的域名"
      fact:
        fact_id: fact_d36e1fcbc8c2f374c7ee21e29e0c73f97d97f93e81c003e778abe080f49bf17d
        topic: 免费托管
        subject: 免费托管平台
        predicate: 核心流程
        object: 拉取仓库、云端构建、发布 dist
        statement: 免费托管平台从 GitHub 拉取仓库，在云端执行 pnpm build，并把 dist/ 发布到平台提供的域名。
        visibility: public
        source_doc_id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
        evidence_quote: "从 GitHub 拉取你的仓库\n        │\n        ▼\n在云端执行 pnpm build\n\
          \        │\n        ▼\n把 dist/ 发布到平台提供的域名"
        evidence_anchor: L11-L17
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:32+00:00'
        updated_at: '2026-12-29T08:34:32+00:00'
    - identity:
      - ff_firefly-tutorial-06-deploy-free_md_dad0b58e
      - 免费托管
      - 免费托管平台
      - 资源存放要求
      - 必须提交进 Git 仓库
      - 使用免费托管时，相册图片和音乐文件必须提交进 Git 仓库。
      - null
      - null
      - 相册图片、音乐文件必须提交进 Git 仓库
      fact:
        fact_id: fact_c76dfe83d6ce74c52c3f5bd9b2cf2b362f2dbab020f58e4da6001b1a97847b87
        topic: 免费托管
        subject: 免费托管平台
        predicate: 资源存放要求
        object: 必须提交进 Git 仓库
        statement: 使用免费托管时，相册图片和音乐文件必须提交进 Git 仓库。
        visibility: public
        source_doc_id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
        evidence_quote: 相册图片、音乐文件必须提交进 Git 仓库
        evidence_anchor: L31-L31
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:32+00:00'
        updated_at: '2026-12-29T08:34:32+00:00'
    - identity:
      - ff_firefly-tutorial-06-deploy-free_md_dad0b58e
      - 平台选择
      - Vercel
      - Astro 识别方式
      - 自动识别
      - Vercel 能自动识别 Astro。
      - null
      - null
      - '| Astro 识别 | 自动识别 | 需要手动选 Astro | 自行安装 |'
      fact:
        fact_id: fact_12c5b0c001a1b27b03cf28e51f088706a8e40cc70ef22c8f9b588aed472edada
        topic: 平台选择
        subject: Vercel
        predicate: Astro 识别方式
        object: 自动识别
        statement: Vercel 能自动识别 Astro。
        visibility: public
        source_doc_id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
        evidence_quote: '| Astro 识别 | 自动识别 | 需要手动选 Astro | 自行安装 |'
        evidence_anchor: L40-L40
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:32+00:00'
        updated_at: '2026-12-29T08:34:32+00:00'
    - identity:
      - ff_firefly-tutorial-06-deploy-free_md_dad0b58e
      - 平台选择
      - Cloudflare Pages
      - Astro 识别方式
      - 需要手动选 Astro
      - Cloudflare Pages 需要手动选择 Astro。
      - null
      - null
      - '| Astro 识别 | 自动识别 | 需要手动选 Astro | 自行安装 |'
      fact:
        fact_id: fact_961169664defecc0eedf5415ca30750f0924da5e35a480c1887b870866b163d9
        topic: 平台选择
        subject: Cloudflare Pages
        predicate: Astro 识别方式
        object: 需要手动选 Astro
        statement: Cloudflare Pages 需要手动选择 Astro。
        visibility: public
        source_doc_id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
        evidence_quote: '| Astro 识别 | 自动识别 | 需要手动选 Astro | 自行安装 |'
        evidence_anchor: L40-L40
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:32+00:00'
        updated_at: '2026-12-29T08:34:32+00:00'
    - identity:
      - ff_firefly-tutorial-06-deploy-free_md_dad0b58e
      - 平台选择
      - Vercel
      - 免费域名
      - '*.vercel.app'
      - Vercel 提供的免费域名形式为 *.vercel.app。
      - null
      - null
      - '| 免费域名 | `*.vercel.app` | `*.pages.dev` | 需自备域名或 IP |'
      fact:
        fact_id: fact_e1f6331f5e44c11cb611177834256e577cb9c6704bd82563d98ab22f5e4eba2d
        topic: 平台选择
        subject: Vercel
        predicate: 免费域名
        object: '*.vercel.app'
        statement: Vercel 提供的免费域名形式为 *.vercel.app。
        visibility: public
        source_doc_id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
        evidence_quote: '| 免费域名 | `*.vercel.app` | `*.pages.dev` | 需自备域名或 IP |'
        evidence_anchor: L44-L44
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:32+00:00'
        updated_at: '2026-12-29T08:34:32+00:00'
    - identity:
      - ff_firefly-tutorial-06-deploy-free_md_dad0b58e
      - 平台选择
      - Cloudflare Pages
      - 免费域名
      - '*.pages.dev'
      - Cloudflare Pages 提供的免费域名形式为 *.pages.dev。
      - null
      - null
      - '| 免费域名 | `*.vercel.app` | `*.pages.dev` | 需自备域名或 IP |'
      fact:
        fact_id: fact_edab2eb63e99bdc47194f3e58c2ec7f65a97f6eff4d7e753657a0935401901d3
        topic: 平台选择
        subject: Cloudflare Pages
        predicate: 免费域名
        object: '*.pages.dev'
        statement: Cloudflare Pages 提供的免费域名形式为 *.pages.dev。
        visibility: public
        source_doc_id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
        evidence_quote: '| 免费域名 | `*.vercel.app` | `*.pages.dev` | 需自备域名或 IP |'
        evidence_anchor: L44-L44
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:32+00:00'
        updated_at: '2026-12-29T08:34:32+00:00'
    - identity:
      - ff_firefly-tutorial-06-deploy-free_md_dad0b58e
      - 平台选择
      - GitHub Pages
      - 主线适用性
      - 不建议作为主线
      - GitHub Pages 不建议作为主线，因为项目页会带上仓库名的子路径，需要额外改 base。
      - null
      - null
      - '**GitHub Pages 不建议作为主线**：项目页会带上仓库名的子路径，需要额外改 `base`，图片和链接容易 404。'
      fact:
        fact_id: fact_c6cf18d7b25825452ce185f5bf815331d3f1de84081c9f6c30e6dc387824f997
        topic: 平台选择
        subject: GitHub Pages
        predicate: 主线适用性
        object: 不建议作为主线
        statement: GitHub Pages 不建议作为主线，因为项目页会带上仓库名的子路径，需要额外改 base。
        visibility: public
        source_doc_id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
        evidence_quote: '**GitHub Pages 不建议作为主线**：项目页会带上仓库名的子路径，需要额外改 `base`，图片和链接容易
          404。'
        evidence_anchor: L53-L53
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:32+00:00'
        updated_at: '2026-12-29T08:34:32+00:00'
    - identity:
      - ff_firefly-tutorial-06-deploy-free_md_dad0b58e
      - site_url
      - site_url
      - 首次部署取值
      - https://example.com
      - 首次部署时先用占位地址 https://example.com，拿到免费域名后再改成真实地址并重新部署。
      - null
      - null
      - '1. 先用占位地址 `https://example.com` 部署一次

        2. 拿到 `https://<项目名>.vercel.app` 或 `https://<项目名>.pages.dev`

        3. 把 `site_url` 改成这个真实地址

        4. 提交并推送，触发第二次部署'
      fact:
        fact_id: fact_6ffeb49257518a963d734a4e3757499decd25a4090e89e7d9d6accb1a890b4b3
        topic: site_url
        subject: site_url
        predicate: 首次部署取值
        object: https://example.com
        statement: 首次部署时先用占位地址 https://example.com，拿到免费域名后再改成真实地址并重新部署。
        visibility: public
        source_doc_id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
        evidence_quote: '1. 先用占位地址 `https://example.com` 部署一次

          2. 拿到 `https://<项目名>.vercel.app` 或 `https://<项目名>.pages.dev`

          3. 把 `site_url` 改成这个真实地址

          4. 提交并推送，触发第二次部署'
        evidence_anchor: L63-L66
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:32+00:00'
        updated_at: '2026-12-29T08:34:32+00:00'
    - identity:
      - ff_firefly-tutorial-06-deploy-free_md_dad0b58e
      - site_url
      - site_url
      - 影响范围
      - RSS、Sitemap、canonical 和分享卡片
      - site_url 影响 RSS、Sitemap、canonical 和分享卡片，部署前不能忘记修改。
      - null
      - null
      - '`site_url` 影响 RSS、Sitemap、canonical 和分享卡片，**不能忘**。'
      fact:
        fact_id: fact_50a6836771634f93c5b07a99a8aeb4362f7d04efd991a1815f375ab3b3f254d1
        topic: site_url
        subject: site_url
        predicate: 影响范围
        object: RSS、Sitemap、canonical 和分享卡片
        statement: site_url 影响 RSS、Sitemap、canonical 和分享卡片，部署前不能忘记修改。
        visibility: public
        source_doc_id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
        evidence_quote: '`site_url` 影响 RSS、Sitemap、canonical 和分享卡片，**不能忘**。'
        evidence_anchor: L68-L68
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:32+00:00'
        updated_at: '2026-12-29T08:34:32+00:00'
    - identity:
      - ff_firefly-tutorial-06-deploy-free_md_dad0b58e
      - 相册功能
      - siteConfig.pages.gallery
      - 关闭取值
      - 'false'
      - 如果暂时不用相册和音乐功能，就把 siteConfig.pages.gallery 设为 false。
      - null
      - null
      - 如果暂时不用这些功能，就把 `siteConfig.pages.gallery` 设为 `false`
      fact:
        fact_id: fact_9f6f8014a0a7dc627e4d11cd6aacd7a9e0ca5798ed1aea4a91be3214c7698f9e
        topic: 相册功能
        subject: siteConfig.pages.gallery
        predicate: 关闭取值
        object: 'false'
        statement: 如果暂时不用相册和音乐功能，就把 siteConfig.pages.gallery 设为 false。
        visibility: public
        source_doc_id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
        evidence_quote: 如果暂时不用这些功能，就把 `siteConfig.pages.gallery` 设为 `false`
        evidence_anchor: L76-L76
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:32+00:00'
        updated_at: '2026-12-29T08:34:32+00:00'
    - identity:
      - ff_firefly-tutorial-06-deploy-free_md_dad0b58e
      - Vercel 部署
      - Vercel 项目配置
      - Framework Preset
      - Astro
      - Vercel 部署时 Framework Preset 配置为 Astro。
      - null
      - null
      - '| Framework Preset | Astro |'
      fact:
        fact_id: fact_4abd223ab678cc44171e227d3c3875b5a94533bddc113665a89ac9bce88ab7fa
        topic: Vercel 部署
        subject: Vercel 项目配置
        predicate: Framework Preset
        object: Astro
        statement: Vercel 部署时 Framework Preset 配置为 Astro。
        visibility: public
        source_doc_id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
        evidence_quote: '| Framework Preset | Astro |'
        evidence_anchor: L115-L115
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:32+00:00'
        updated_at: '2026-12-29T08:34:32+00:00'
    - identity:
      - ff_firefly-tutorial-06-deploy-free_md_dad0b58e
      - Vercel 部署
      - Vercel 项目配置
      - Build Command
      - pnpm build
      - Vercel 部署时 Build Command 配置为 pnpm build。
      - null
      - null
      - '| Build Command | `pnpm build` |'
      fact:
        fact_id: fact_0e67a8e12ce1c3ebe2b787972d6c2086a811f5e1cafeca39710dab726729c844
        topic: Vercel 部署
        subject: Vercel 项目配置
        predicate: Build Command
        object: pnpm build
        statement: Vercel 部署时 Build Command 配置为 pnpm build。
        visibility: public
        source_doc_id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
        evidence_quote: '| Build Command | `pnpm build` |'
        evidence_anchor: L116-L116
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:32+00:00'
        updated_at: '2026-12-29T08:34:32+00:00'
    - identity:
      - ff_firefly-tutorial-06-deploy-free_md_dad0b58e
      - Vercel 部署
      - Vercel 项目配置
      - Output Directory
      - dist
      - Vercel 部署时 Output Directory 配置为 dist。
      - null
      - null
      - '| Output Directory | `dist` |'
      fact:
        fact_id: fact_1cbdfed0891a92595142c3ea0aec52e70d7b44d26fca6bacb9bd78932dea2edd
        topic: Vercel 部署
        subject: Vercel 项目配置
        predicate: Output Directory
        object: dist
        statement: Vercel 部署时 Output Directory 配置为 dist。
        visibility: public
        source_doc_id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
        evidence_quote: '| Output Directory | `dist` |'
        evidence_anchor: L117-L117
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:32+00:00'
        updated_at: '2026-12-29T08:34:32+00:00'
    - identity:
      - ff_firefly-tutorial-06-deploy-free_md_dad0b58e
      - Vercel 部署
      - Vercel 项目配置
      - Install Command
      - pnpm install
      - Vercel 部署时 Install Command 配置为 pnpm install。
      - null
      - null
      - '| Install Command | `pnpm install` |'
      fact:
        fact_id: fact_fcb31e76d7d7b5acb0d0f551ac43bb9324c1d7f2f72e00153b96f1ece6995a43
        topic: Vercel 部署
        subject: Vercel 项目配置
        predicate: Install Command
        object: pnpm install
        statement: Vercel 部署时 Install Command 配置为 pnpm install。
        visibility: public
        source_doc_id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
        evidence_quote: '| Install Command | `pnpm install` |'
        evidence_anchor: L118-L118
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:32+00:00'
        updated_at: '2026-12-29T08:34:32+00:00'
    - identity:
      - ff_firefly-tutorial-06-deploy-free_md_dad0b58e
      - Vercel 部署
      - Vercel 项目配置
      - Node.js Version
      - 22.x
      - Vercel 部署时 Node.js Version 配置为 22.x。
      - null
      - null
      - '| Node.js Version | 22.x |'
      fact:
        fact_id: fact_bb76b0194d75985e8c9e87989243f2eeb88568327ad7ccef26f3ec06a4d24279
        topic: Vercel 部署
        subject: Vercel 项目配置
        predicate: Node.js Version
        object: 22.x
        statement: Vercel 部署时 Node.js Version 配置为 22.x。
        visibility: public
        source_doc_id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
        evidence_quote: '| Node.js Version | 22.x |'
        evidence_anchor: L119-L119
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:32+00:00'
        updated_at: '2026-12-29T08:34:32+00:00'
    - identity:
      - ff_firefly-tutorial-06-deploy-free_md_dad0b58e
      - Cloudflare Pages 部署
      - Cloudflare Pages 项目配置
      - Framework preset
      - Astro
      - Cloudflare Pages 部署时 Framework preset 配置为 Astro。
      - null
      - null
      - '| Framework preset | Astro |'
      fact:
        fact_id: fact_e83d815a68e28b0b1b2b7dd71d3e12f25cc059eec84e10bb604fe23ce1d9b6b0
        topic: Cloudflare Pages 部署
        subject: Cloudflare Pages 项目配置
        predicate: Framework preset
        object: Astro
        statement: Cloudflare Pages 部署时 Framework preset 配置为 Astro。
        visibility: public
        source_doc_id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
        evidence_quote: '| Framework preset | Astro |'
        evidence_anchor: L164-L164
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:32+00:00'
        updated_at: '2026-12-29T08:34:32+00:00'
    - identity:
      - ff_firefly-tutorial-06-deploy-free_md_dad0b58e
      - Cloudflare Pages 部署
      - Cloudflare Pages 项目配置
      - Build command
      - pnpm build
      - Cloudflare Pages 部署时 Build command 配置为 pnpm build。
      - null
      - null
      - '| Build command | `pnpm build` |'
      fact:
        fact_id: fact_57119b6caa34be035e00ec8c27f389c5738c61088b68645b0ef6b7394d6a52c5
        topic: Cloudflare Pages 部署
        subject: Cloudflare Pages 项目配置
        predicate: Build command
        object: pnpm build
        statement: Cloudflare Pages 部署时 Build command 配置为 pnpm build。
        visibility: public
        source_doc_id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
        evidence_quote: '| Build command | `pnpm build` |'
        evidence_anchor: L165-L165
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:32+00:00'
        updated_at: '2026-12-29T08:34:32+00:00'
    - identity:
      - ff_firefly-tutorial-06-deploy-free_md_dad0b58e
      - Cloudflare Pages 部署
      - Cloudflare Pages 项目配置
      - Build output directory
      - dist
      - Cloudflare Pages 部署时 Build output directory 配置为 dist。
      - null
      - null
      - '| Build output directory | `dist` |'
      fact:
        fact_id: fact_cc34ac56aa614b96fce22c9f6dfaf6231a9c748a464d85786df105b8edd03091
        topic: Cloudflare Pages 部署
        subject: Cloudflare Pages 项目配置
        predicate: Build output directory
        object: dist
        statement: Cloudflare Pages 部署时 Build output directory 配置为 dist。
        visibility: public
        source_doc_id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
        evidence_quote: '| Build output directory | `dist` |'
        evidence_anchor: L166-L166
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:32+00:00'
        updated_at: '2026-12-29T08:34:32+00:00'
    - identity:
      - ff_firefly-tutorial-06-deploy-free_md_dad0b58e
      - Cloudflare Pages 部署
      - Cloudflare Pages 环境变量
      - NODE_VERSION
      - '22'
      - Cloudflare Pages 部署时环境变量 NODE_VERSION 设为 22。
      - null
      - null
      - NODE_VERSION = 22
      fact:
        fact_id: fact_8010e369b3b58cbed66eb13c1c17ac855387960d3a8a7adc69106e59af672101
        topic: Cloudflare Pages 部署
        subject: Cloudflare Pages 环境变量
        predicate: NODE_VERSION
        object: '22'
        statement: Cloudflare Pages 部署时环境变量 NODE_VERSION 设为 22。
        visibility: public
        source_doc_id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
        evidence_quote: NODE_VERSION = 22
        evidence_anchor: L171-L171
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:32+00:00'
        updated_at: '2026-12-29T08:34:32+00:00'
    - identity:
      - ff_firefly-tutorial-06-deploy-free_md_dad0b58e
      - Cloudflare Pages 部署
      - Cloudflare Pages 环境变量
      - PNPM_VERSION
      - 11.22.0
      - Cloudflare Pages 部署时环境变量 PNPM_VERSION 设为 11.22.0，项目固定使用 pnpm 11.22.0。
      - null
      - null
      - PNPM_VERSION = 11.22.0
      fact:
        fact_id: fact_544813039976b2bd4461a1d5026d2211ea338a70da2bfcd119ece1ae732e767b
        topic: Cloudflare Pages 部署
        subject: Cloudflare Pages 环境变量
        predicate: PNPM_VERSION
        object: 11.22.0
        statement: Cloudflare Pages 部署时环境变量 PNPM_VERSION 设为 11.22.0，项目固定使用 pnpm 11.22.0。
        visibility: public
        source_doc_id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
        evidence_quote: PNPM_VERSION = 11.22.0
        evidence_anchor: L172-L172
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:32+00:00'
        updated_at: '2026-12-29T08:34:32+00:00'
    - identity:
      - ff_firefly-tutorial-06-deploy-free_md_dad0b58e
      - Cloudflare Pages 部署
      - CF_WORKERS 环境变量
      - 设置要求
      - 不要设置
      - 使用纯静态输出时不要设置 CF_WORKERS 环境变量，否则构建方式和产物结构会发生变化。
      - null
      - null
      - '**不要设置 `CF_WORKERS` 环境变量。**'
      fact:
        fact_id: fact_9669697ec6d7f2871a656b7a956c67d84059e23fd22cb291ce8d755ab9c3676c
        topic: Cloudflare Pages 部署
        subject: CF_WORKERS 环境变量
        predicate: 设置要求
        object: 不要设置
        statement: 使用纯静态输出时不要设置 CF_WORKERS 环境变量，否则构建方式和产物结构会发生变化。
        visibility: public
        source_doc_id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
        evidence_quote: '**不要设置 `CF_WORKERS` 环境变量。**'
        evidence_anchor: L181-L181
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:32+00:00'
        updated_at: '2026-12-29T08:34:32+00:00'
    - identity:
      - ff_firefly-tutorial-06-deploy-free_md_dad0b58e
      - 搜索功能
      - 搜索搜不到文章
      - 排查方向
      - 确认执行完整 pnpm build
      - 如果搜索搜不到文章，应先确认平台执行的是完整的 pnpm build，而不是只跑了 astro build。
      - null
      - null
      - 如果搜索搜不到文章，先确认平台执行的是完整的 `pnpm build`，而不是只跑了 `astro build`。
      fact:
        fact_id: fact_265fb562d411682025bf5efe8facce684d34c29c1130805d78012768330216c5
        topic: 搜索功能
        subject: 搜索搜不到文章
        predicate: 排查方向
        object: 确认执行完整 pnpm build
        statement: 如果搜索搜不到文章，应先确认平台执行的是完整的 pnpm build，而不是只跑了 astro build。
        visibility: public
        source_doc_id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
        evidence_quote: 如果搜索搜不到文章，先确认平台执行的是完整的 `pnpm build`，而不是只跑了 `astro build`。
        evidence_anchor: L213-L213
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:32+00:00'
        updated_at: '2026-12-29T08:34:32+00:00'
    - identity:
      - ff_firefly-tutorial-06-deploy-free_md_dad0b58e
      - 日常更新
      - 免费路线日常更新
      - 生效方式
      - 推送后平台自动重新构建
      - 免费路线日常更新只需本地构建后 git push，推送后平台自动重新构建，通常几分钟内生效。
      - null
      - null
      - 推送后平台自动重新构建，通常几分钟内生效。
      fact:
        fact_id: fact_21f222a6b66333c7e25205b402d2ddc4742b1b7c33e5bcf53570556ddb0d5740
        topic: 日常更新
        subject: 免费路线日常更新
        predicate: 生效方式
        object: 推送后平台自动重新构建
        statement: 免费路线日常更新只需本地构建后 git push，推送后平台自动重新构建，通常几分钟内生效。
        visibility: public
        source_doc_id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
        evidence_quote: 推送后平台自动重新构建，通常几分钟内生效。
        evidence_anchor: L227-L227
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:32+00:00'
        updated_at: '2026-12-29T08:34:32+00:00'
    - identity:
      - ff_firefly-tutorial-06-deploy-free_md_dad0b58e
      - 资源入库
      - GitHub 单文件
      - 大小上限
      - 100 MB
      - GitHub 单文件上限为 100 MB，推送超过限制的文件会被拒绝。
      - null
      - null
      - '| 推送被拒绝，提示文件过大 | GitHub 单文件限制 100 MB | 压缩图片、拆分文件，或改用图床 |'
      fact:
        fact_id: fact_98e26521b2719b41abe55dfa25e803ea2737584354c6f99ba01ad6a0693f7f96
        topic: 资源入库
        subject: GitHub 单文件
        predicate: 大小上限
        object: 100 MB
        statement: GitHub 单文件上限为 100 MB，推送超过限制的文件会被拒绝。
        visibility: public
        source_doc_id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
        evidence_quote: '| 推送被拒绝，提示文件过大 | GitHub 单文件限制 100 MB | 压缩图片、拆分文件，或改用图床 |'
        evidence_anchor: L244-L244
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:32+00:00'
        updated_at: '2026-12-29T08:34:32+00:00'
    - identity:
      - ff_firefly-tutorial-06-deploy-free_md_dad0b58e
      - 构建耗时
      - OG 图生成
      - 临时关闭方式
      - 'generateOgImages: false'
      - 构建经常超时时，可在 src/config/siteConfig.ts 中把 generateOgImages 设为 false 临时关闭 OG 图生成，代价是分享卡片不再自动生成配图。
      - null
      - null
      - 如果构建经常超时，可以临时关闭 OG 图生成。打开 `src/config/siteConfig.ts`：
      fact:
        fact_id: fact_0fc80558f4072c5c78dbe41d9c86ba9db08e2b5fa18fadc957a43107bcd5e740
        topic: 构建耗时
        subject: OG 图生成
        predicate: 临时关闭方式
        object: 'generateOgImages: false'
        statement: 构建经常超时时，可在 src/config/siteConfig.ts 中把 generateOgImages 设为 false
          临时关闭 OG 图生成，代价是分享卡片不再自动生成配图。
        visibility: public
        source_doc_id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
        evidence_quote: 如果构建经常超时，可以临时关闭 OG 图生成。打开 `src/config/siteConfig.ts`：
        evidence_anchor: L253-L253
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:32+00:00'
        updated_at: '2026-12-29T08:34:32+00:00'
    - identity:
      - ff_firefly-tutorial-06-deploy-free_md_dad0b58e
      - 资源入库
      - 相册图片
      - 建议单张大小
      - 1 MB 以内
      - 建议把相册图片压缩成 WebP，单张控制在 1 MB 以内。
      - null
      - null
      - '- 相册图片先压缩成 WebP

        - 单张控制在 1 MB 以内'
      fact:
        fact_id: fact_7c49bdb9709f4010b81c48a74c150eef6df63ce8a18f40daa1f7c634000e54c9
        topic: 资源入库
        subject: 相册图片
        predicate: 建议单张大小
        object: 1 MB 以内
        statement: 建议把相册图片压缩成 WebP，单张控制在 1 MB 以内。
        visibility: public
        source_doc_id: ff_firefly-tutorial-06-deploy-free_md_dad0b58e
        evidence_quote: '- 相册图片先压缩成 WebP

          - 单张控制在 1 MB 以内'
        evidence_anchor: L268-L269
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:34:32+00:00'
        updated_at: '2026-12-29T08:34:32+00:00'
    reviews: []
---

## 摘要

文章介绍 Firefly 博客的免费部署方案：将 GitHub 仓库交给 Vercel 或 Cloudflare Pages 自动构建并发布，无需自购服务器；需先确认 site_url、把相册和音乐资源提交进 Git 并本地构建通过，部署后再回填免费域名。文中还给出平台配置、验收清单、日常更新流程及常见问题处理。

## 主张

- 免费托管平台从 GitHub 拉取仓库，在云端执行 pnpm build，并把 dist/ 发布到平台提供的域名。（`fact_d36e1fcbc8c2f374c7ee21e29e0c73f97d97f93e81c003e778abe080f49bf17d`，`L11-L17`，现行）
- 使用免费托管时，相册图片和音乐文件必须提交进 Git 仓库。（`fact_c76dfe83d6ce74c52c3f5bd9b2cf2b362f2dbab020f58e4da6001b1a97847b87`，`L31-L31`，现行）
- Vercel 能自动识别 Astro。（`fact_12c5b0c001a1b27b03cf28e51f088706a8e40cc70ef22c8f9b588aed472edada`，`L40-L40`，现行）
- Cloudflare Pages 需要手动选择 Astro。（`fact_961169664defecc0eedf5415ca30750f0924da5e35a480c1887b870866b163d9`，`L40-L40`，现行）
- Vercel 提供的免费域名形式为 *.vercel.app。（`fact_e1f6331f5e44c11cb611177834256e577cb9c6704bd82563d98ab22f5e4eba2d`，`L44-L44`，现行）
- Cloudflare Pages 提供的免费域名形式为 *.pages.dev。（`fact_edab2eb63e99bdc47194f3e58c2ec7f65a97f6eff4d7e753657a0935401901d3`，`L44-L44`，现行）
- GitHub Pages 不建议作为主线，因为项目页会带上仓库名的子路径，需要额外改 base。（`fact_c6cf18d7b25825452ce185f5bf815331d3f1de84081c9f6c30e6dc387824f997`，`L53-L53`，现行）
- 首次部署时先用占位地址 https://example.com，拿到免费域名后再改成真实地址并重新部署。（`fact_6ffeb49257518a963d734a4e3757499decd25a4090e89e7d9d6accb1a890b4b3`，`L63-L66`，现行）
- site_url 影响 RSS、Sitemap、canonical 和分享卡片，部署前不能忘记修改。（`fact_50a6836771634f93c5b07a99a8aeb4362f7d04efd991a1815f375ab3b3f254d1`，`L68-L68`，现行）
- 如果暂时不用相册和音乐功能，就把 siteConfig.pages.gallery 设为 false。（`fact_9f6f8014a0a7dc627e4d11cd6aacd7a9e0ca5798ed1aea4a91be3214c7698f9e`，`L76-L76`，现行）
- Vercel 部署时 Framework Preset 配置为 Astro。（`fact_4abd223ab678cc44171e227d3c3875b5a94533bddc113665a89ac9bce88ab7fa`，`L115-L115`，现行）
- Vercel 部署时 Build Command 配置为 pnpm build。（`fact_0e67a8e12ce1c3ebe2b787972d6c2086a811f5e1cafeca39710dab726729c844`，`L116-L116`，现行）
- Vercel 部署时 Output Directory 配置为 dist。（`fact_1cbdfed0891a92595142c3ea0aec52e70d7b44d26fca6bacb9bd78932dea2edd`，`L117-L117`，现行）
- Vercel 部署时 Install Command 配置为 pnpm install。（`fact_fcb31e76d7d7b5acb0d0f551ac43bb9324c1d7f2f72e00153b96f1ece6995a43`，`L118-L118`，现行）
- Vercel 部署时 Node.js Version 配置为 22.x。（`fact_bb76b0194d75985e8c9e87989243f2eeb88568327ad7ccef26f3ec06a4d24279`，`L119-L119`，现行）
- Cloudflare Pages 部署时 Framework preset 配置为 Astro。（`fact_e83d815a68e28b0b1b2b7dd71d3e12f25cc059eec84e10bb604fe23ce1d9b6b0`，`L164-L164`，现行）
- Cloudflare Pages 部署时 Build command 配置为 pnpm build。（`fact_57119b6caa34be035e00ec8c27f389c5738c61088b68645b0ef6b7394d6a52c5`，`L165-L165`，现行）
- Cloudflare Pages 部署时 Build output directory 配置为 dist。（`fact_cc34ac56aa614b96fce22c9f6dfaf6231a9c748a464d85786df105b8edd03091`，`L166-L166`，现行）
- Cloudflare Pages 部署时环境变量 NODE_VERSION 设为 22。（`fact_8010e369b3b58cbed66eb13c1c17ac855387960d3a8a7adc69106e59af672101`，`L171-L171`，现行）
- Cloudflare Pages 部署时环境变量 PNPM_VERSION 设为 11.22.0，项目固定使用 pnpm 11.22.0。（`fact_544813039976b2bd4461a1d5026d2211ea338a70da2bfcd119ece1ae732e767b`，`L172-L172`，现行）
- 使用纯静态输出时不要设置 CF_WORKERS 环境变量，否则构建方式和产物结构会发生变化。（`fact_9669697ec6d7f2871a656b7a956c67d84059e23fd22cb291ce8d755ab9c3676c`，`L181-L181`，现行）
- 如果搜索搜不到文章，应先确认平台执行的是完整的 pnpm build，而不是只跑了 astro build。（`fact_265fb562d411682025bf5efe8facce684d34c29c1130805d78012768330216c5`，`L213-L213`，现行）
- 免费路线日常更新只需本地构建后 git push，推送后平台自动重新构建，通常几分钟内生效。（`fact_21f222a6b66333c7e25205b402d2ddc4742b1b7c33e5bcf53570556ddb0d5740`，`L227-L227`，现行）
- GitHub 单文件上限为 100 MB，推送超过限制的文件会被拒绝。（`fact_98e26521b2719b41abe55dfa25e803ea2737584354c6f99ba01ad6a0693f7f96`，`L244-L244`，现行）
- 构建经常超时时，可在 src/config/siteConfig.ts 中把 generateOgImages 设为 false 临时关闭 OG 图生成，代价是分享卡片不再自动生成配图。（`fact_0fc80558f4072c5c78dbe41d9c86ba9db08e2b5fa18fadc957a43107bcd5e740`，`L253-L253`，现行）
- 建议把相册图片压缩成 WebP，单张控制在 1 MB 以内。（`fact_7c49bdb9709f4010b81c48a74c150eef6df63ce8a18f40daa1f7c634000e54c9`，`L268-L269`，现行）

## 相关

（暂无已核实的双链）

## 来源

- 原始文档：`ff_firefly-tutorial-06-deploy-free_md_dad0b58e`（`public/raw/firefly/ff_firefly-tutorial-06-deploy-free_md_dad0b58e.md`）
