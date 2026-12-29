---
id: wiki_public_ff_firefly-tutorial-03-customize_md_9f9e9e3f
title: Firefly 博客搭建教程（三）：改成你的博客（编译）
source_type: wiki
source_path: firefly-tutorial-03-customize.md
source_hash: sha256:b18366f1e35326887943623d80cd48c509ff62cf95abad4e67a8bb94b5e68cd8
visibility: public
updated_at: '2026-11-07'
tags:
- 教程
- 博客
- 配置
- Windows
status: active
supersedes: []
layer: wiki
summary: 本文介绍如何通过修改 Firefly 模板的配置文件，将站点身份、个人信息、导航栏、侧边栏、关于页、favicon 和导航栏 Logo 替换为自己的内容，并给出本地验证与构建检查步骤。所有改动均在本地进行，不影响线上。
entities:
- Firefly
- Astro
- GitHub
- RSS
- Iconify
- TypeScript
extra:
  m3:
    version: 1
    raw_doc_id: ff_firefly-tutorial-03-customize_md_9f9e9e3f
    fingerprint: sha256:65369c6b7d56fd6a19fba77fbeadfe0204f5c26ce31cb256293f15ac23563110
    facts:
    - identity:
      - ff_firefly-tutorial-03-customize_md_9f9e9e3f
      - 站点配置
      - Firefly 模板
      - 配置方式
      - 配置驱动
      - Firefly 的设计原则是配置驱动，用户不需要改页面组件，只需修改 src/config 下的几个文件。
      - null
      - null
      - Firefly 的设计原则是"配置驱动"，所以你不需要改页面组件，只需要改 `src/config` 下的几个文件。
      fact:
        fact_id: fact_23526b177356062a40771c5ebb1ed3ebeead0fbb09d8d3a352dd2b79af450d2d
        topic: 站点配置
        subject: Firefly 模板
        predicate: 配置方式
        object: 配置驱动
        statement: Firefly 的设计原则是配置驱动，用户不需要改页面组件，只需修改 src/config 下的几个文件。
        visibility: public
        source_doc_id: ff_firefly-tutorial-03-customize_md_9f9e9e3f
        evidence_quote: Firefly 的设计原则是"配置驱动"，所以你不需要改页面组件，只需要改 `src/config` 下的几个文件。
        evidence_anchor: L4-L4
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:24+00:00'
        updated_at: '2026-12-29T08:31:24+00:00'
    - identity:
      - ff_firefly-tutorial-03-customize_md_9f9e9e3f
      - 站点配置
      - Firefly 模板本地改动
      - 影响范围
      - 不影响线上
      - 本篇所有改动都在本地，不会影响线上。
      - null
      - null
      - 本篇所有改动都在本地，不会影响线上。
      fact:
        fact_id: fact_131005feb8117320e1cb0b88acea02805d49f66994ac9ef9ef2f6a9f91019ba9
        topic: 站点配置
        subject: Firefly 模板本地改动
        predicate: 影响范围
        object: 不影响线上
        statement: 本篇所有改动都在本地，不会影响线上。
        visibility: public
        source_doc_id: ff_firefly-tutorial-03-customize_md_9f9e9e3f
        evidence_quote: 本篇所有改动都在本地，不会影响线上。
        evidence_anchor: L6-L6
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:24+00:00'
        updated_at: '2026-12-29T08:31:24+00:00'
    - identity:
      - ff_firefly-tutorial-03-customize_md_9f9e9e3f
      - 站点配置
      - siteConfig 的 site_url
      - 部署前要求
      - 必须改成真实地址
      - site_url 在本地预览时可先填 https://example.com 占位，但正式部署前必须改成真实地址。
      - null
      - null
      - '**本地预览时可以先填 `https://example.com` 占位，但正式部署前必须改成真实地址，否则搜索引擎和分享卡片都会指向错误的地方。**'
      fact:
        fact_id: fact_4ccd8ffe55bd304680b05acc3f5b9eedc41f7d25d5efc745cb0bbc8212982558
        topic: 站点配置
        subject: siteConfig 的 site_url
        predicate: 部署前要求
        object: 必须改成真实地址
        statement: site_url 在本地预览时可先填 https://example.com 占位，但正式部署前必须改成真实地址。
        visibility: public
        source_doc_id: ff_firefly-tutorial-03-customize_md_9f9e9e3f
        evidence_quote: '**本地预览时可以先填 `https://example.com` 占位，但正式部署前必须改成真实地址，否则搜索引擎和分享卡片都会指向错误的地方。**'
        evidence_anchor: L64-L64
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:24+00:00'
        updated_at: '2026-12-29T08:31:24+00:00'
    - identity:
      - ff_firefly-tutorial-03-customize_md_9f9e9e3f
      - 页面开关
      - pages 配置
      - true 的效果
      - 页面可访问且导航显示入口
      - pages 中某项设为 true 时，页面可以访问，导航栏显示入口，前提是配置了内容。
      - null
      - null
      - '- 设为 `true`：页面可以访问，导航栏显示入口（前提是配置了内容）。'
      fact:
        fact_id: fact_fc24433467da77232097aa9198de369f3d75d9ae78a29e73586fc1b3fb8a1fb3
        topic: 页面开关
        subject: pages 配置
        predicate: true 的效果
        object: 页面可访问且导航显示入口
        statement: pages 中某项设为 true 时，页面可以访问，导航栏显示入口，前提是配置了内容。
        visibility: public
        source_doc_id: ff_firefly-tutorial-03-customize_md_9f9e9e3f
        evidence_quote: '- 设为 `true`：页面可以访问，导航栏显示入口（前提是配置了内容）。'
        evidence_anchor: L88-L88
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:24+00:00'
        updated_at: '2026-12-29T08:31:24+00:00'
    - identity:
      - ff_firefly-tutorial-03-customize_md_9f9e9e3f
      - 页面开关
      - pages 配置
      - false 的效果
      - 页面返回 404 且导航隐藏入口
      - pages 中某项设为 false 时，页面返回 404，导航栏自动隐藏入口。
      - null
      - null
      - '- 设为 `false`：页面返回 404，导航栏自动隐藏入口。'
      fact:
        fact_id: fact_841486360c34bbca36f777a2e59fe757920696edf9096453e9dd48dfd228ffe7
        topic: 页面开关
        subject: pages 配置
        predicate: false 的效果
        object: 页面返回 404 且导航隐藏入口
        statement: pages 中某项设为 false 时，页面返回 404，导航栏自动隐藏入口。
        visibility: public
        source_doc_id: ff_firefly-tutorial-03-customize_md_9f9e9e3f
        evidence_quote: '- 设为 `false`：页面返回 404，导航栏自动隐藏入口。'
        evidence_anchor: L89-L89
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:24+00:00'
        updated_at: '2026-12-29T08:31:24+00:00'
    - identity:
      - ff_firefly-tutorial-03-customize_md_9f9e9e3f
      - 页面开关
      - pages 配置
      - 新手建议
      - 仅开启 gallery
      - 新手建议先只开启 gallery，其余页面保持 false，等第 7 篇讲到对应功能再打开。
      - null
      - null
      - '新手建议先只开 `gallery: true`，其余保持 `false`，等第 7 篇讲到对应功能再打开。'
      fact:
        fact_id: fact_d1ab44f3f83ead582df4ac85b544a2c0c095fc85ddbd0a8e66ec1a1acb496b00
        topic: 页面开关
        subject: pages 配置
        predicate: 新手建议
        object: 仅开启 gallery
        statement: 新手建议先只开启 gallery，其余页面保持 false，等第 7 篇讲到对应功能再打开。
        visibility: public
        source_doc_id: ff_firefly-tutorial-03-customize_md_9f9e9e3f
        evidence_quote: '新手建议先只开 `gallery: true`，其余保持 `false`，等第 7 篇讲到对应功能再打开。'
        evidence_anchor: L91-L91
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:24+00:00'
        updated_at: '2026-12-29T08:31:24+00:00'
    - identity:
      - ff_firefly-tutorial-03-customize_md_9f9e9e3f
      - 头像路径
      - src/assets 相对路径头像
      - 是否压缩
      - 是
      - 使用 src/assets 相对路径的头像在构建时会自动压缩优化。
      - null
      - null
      - '| `src/assets` 相对路径 | `assets/images/avatar.png` | 是 | 推荐，构建时自动优化 |'
      fact:
        fact_id: fact_90776c8931a1e5bbf9ffa59ba64ffad96d0b9ca4015fbe41ecdc7b653bef298b
        topic: 头像路径
        subject: src/assets 相对路径头像
        predicate: 是否压缩
        object: 是
        statement: 使用 src/assets 相对路径的头像在构建时会自动压缩优化。
        visibility: public
        source_doc_id: ff_firefly-tutorial-03-customize_md_9f9e9e3f
        evidence_quote: '| `src/assets` 相对路径 | `assets/images/avatar.png` | 是 | 推荐，构建时自动优化
          |'
        evidence_anchor: L130-L130
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:24+00:00'
        updated_at: '2026-12-29T08:31:24+00:00'
    - identity:
      - ff_firefly-tutorial-03-customize_md_9f9e9e3f
      - 头像路径
      - public 绝对路径头像
      - 是否压缩
      - 否
      - 使用 public 绝对路径的头像不会被压缩。
      - null
      - null
      - '| `public` 绝对路径 | `/assets/images/avatar.webp` | 否 | 需要固定 URL 时 |'
      fact:
        fact_id: fact_fbbc7d79f1e734717a87a12f3e24495553e59de25a82a8de338d20cdaf2e64d9
        topic: 头像路径
        subject: public 绝对路径头像
        predicate: 是否压缩
        object: 否
        statement: 使用 public 绝对路径的头像不会被压缩。
        visibility: public
        source_doc_id: ff_firefly-tutorial-03-customize_md_9f9e9e3f
        evidence_quote: '| `public` 绝对路径 | `/assets/images/avatar.webp` | 否 | 需要固定
          URL 时 |'
        evidence_anchor: L131-L131
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:24+00:00'
        updated_at: '2026-12-29T08:31:24+00:00'
    - identity:
      - ff_firefly-tutorial-03-customize_md_9f9e9e3f
      - 头像路径
      - 远程地址头像
      - 是否压缩
      - 否
      - 使用远程地址的头像不会被压缩。
      - null
      - null
      - '| 远程地址 | `https://example.com/avatar.jpg` | 否 | 头像放在图床 |'
      fact:
        fact_id: fact_bfe2ec8f774b490763ac759fdc78f96635de2b8097fed35f151c40b53a30999b
        topic: 头像路径
        subject: 远程地址头像
        predicate: 是否压缩
        object: 否
        statement: 使用远程地址的头像不会被压缩。
        visibility: public
        source_doc_id: ff_firefly-tutorial-03-customize_md_9f9e9e3f
        evidence_quote: '| 远程地址 | `https://example.com/avatar.jpg` | 否 | 头像放在图床 |'
        evidence_anchor: L132-L132
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:24+00:00'
        updated_at: '2026-12-29T08:31:24+00:00'
    - identity:
      - ff_firefly-tutorial-03-customize_md_9f9e9e3f
      - 头像路径
      - src/assets 头像配置
      - 路径写法
      - 不以 / 开头
      - 推荐把头像放到 src/assets/images/avatar.png，配置里写 assets/images/avatar.png，且不要以 /
        开头。
      - null
      - null
      - 推荐把头像图片放到 `src/assets/images/avatar.png`，配置里写 `assets/images/avatar.png`（**注意不要以
        `/` 开头**）。
      fact:
        fact_id: fact_3475b803f5ba9216946f2b866b1d8b4db710a50624dc7095d4bf4ee567ead821
        topic: 头像路径
        subject: src/assets 头像配置
        predicate: 路径写法
        object: 不以 / 开头
        statement: 推荐把头像放到 src/assets/images/avatar.png，配置里写 assets/images/avatar.png，且不要以
          / 开头。
        visibility: public
        source_doc_id: ff_firefly-tutorial-03-customize_md_9f9e9e3f
        evidence_quote: 推荐把头像图片放到 `src/assets/images/avatar.png`，配置里写 `assets/images/avatar.png`（**注意不要以
          `/` 开头**）。
        evidence_anchor: L134-L134
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:24+00:00'
        updated_at: '2026-12-29T08:31:24+00:00'
    - identity:
      - ff_firefly-tutorial-03-customize_md_9f9e9e3f
      - 社交链接
      - 社交链接 icon 字段
      - 取值来源
      - Iconify 图标库
      - 社交链接的 icon 值来自 Iconify 图标库。
      - null
      - null
      - '`icon` 的值来自 Iconify 图标库。'
      fact:
        fact_id: fact_7bb749b8705d4dc694555a2b9e2d1e7c333322968f21f00ce3f962c1910e789f
        topic: 社交链接
        subject: 社交链接 icon 字段
        predicate: 取值来源
        object: Iconify 图标库
        statement: 社交链接的 icon 值来自 Iconify 图标库。
        visibility: public
        source_doc_id: ff_firefly-tutorial-03-customize_md_9f9e9e3f
        evidence_quote: '`icon` 的值来自 Iconify 图标库。'
        evidence_anchor: L138-L138
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:24+00:00'
        updated_at: '2026-12-29T08:31:24+00:00'
    - identity:
      - ff_firefly-tutorial-03-customize_md_9f9e9e3f
      - 导航栏
      - 导航栏外部链接
      - external 为 true 的效果
      - 新窗口打开
      - '导航栏外部链接设置 external: true 表示在新窗口打开。'
      - null
      - null
      - '`external: true` 表示新窗口打开外部链接。'
      fact:
        fact_id: fact_31dbbc5794ebc2e04f8a7b297cbf94ec1809743e59628ed978af5c4b9b21654e
        topic: 导航栏
        subject: 导航栏外部链接
        predicate: external 为 true 的效果
        object: 新窗口打开
        statement: '导航栏外部链接设置 external: true 表示在新窗口打开。'
        visibility: public
        source_doc_id: ff_firefly-tutorial-03-customize_md_9f9e9e3f
        evidence_quote: '`external: true` 表示新窗口打开外部链接。'
        evidence_anchor: L196-L196
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:24+00:00'
        updated_at: '2026-12-29T08:31:24+00:00'
    - identity:
      - ff_firefly-tutorial-03-customize_md_9f9e9e3f
      - 侧边栏
      - 侧边栏组件
      - 顺序决定方式
      - 数组顺序
      - 侧边栏组件的顺序由数组顺序决定。
      - null
      - null
      - 组件顺序同样由数组顺序决定。
      fact:
        fact_id: fact_35f217b3df2b590a751ef6ecaeb177233845f4028d824e7c1aaf20ecdb819e91
        topic: 侧边栏
        subject: 侧边栏组件
        predicate: 顺序决定方式
        object: 数组顺序
        statement: 侧边栏组件的顺序由数组顺序决定。
        visibility: public
        source_doc_id: ff_firefly-tutorial-03-customize_md_9f9e9e3f
        evidence_quote: 组件顺序同样由数组顺序决定。
        evidence_anchor: L258-L258
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:24+00:00'
        updated_at: '2026-12-29T08:31:24+00:00'
    - identity:
      - ff_firefly-tutorial-03-customize_md_9f9e9e3f
      - 侧边栏
      - 侧边栏组件
      - 功能页面关闭时的建议
      - enable 设为 false
      - '如果某项功能页面是关闭的，建议把对应的侧边栏组件也设为 enable: false，避免出现空卡片。'
      - null
      - null
      - '如果某项功能页面是关闭的（例如 `pages.dynamic = false`），建议把对应的侧边栏组件也设为 `enable: false`，避免出现空卡片。'
      fact:
        fact_id: fact_7e9e5e36c520834a2e2d4aaec91cdc84d3b581edae716f923f7611a98036ad61
        topic: 侧边栏
        subject: 侧边栏组件
        predicate: 功能页面关闭时的建议
        object: enable 设为 false
        statement: '如果某项功能页面是关闭的，建议把对应的侧边栏组件也设为 enable: false，避免出现空卡片。'
        visibility: public
        source_doc_id: ff_firefly-tutorial-03-customize_md_9f9e9e3f
        evidence_quote: '如果某项功能页面是关闭的（例如 `pages.dynamic = false`），建议把对应的侧边栏组件也设为 `enable:
          false`，避免出现空卡片。'
        evidence_anchor: L258-L258
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:24+00:00'
        updated_at: '2026-12-29T08:31:24+00:00'
    - identity:
      - ff_firefly-tutorial-03-customize_md_9f9e9e3f
      - 公告内容
      - 公告内容
      - 修改位置
      - announcementConfig.ts
      - 公告内容不在 sidebarConfig.ts 中，而在 src/config/announcementConfig.ts 中修改 content、link
        等字段。
      - null
      - null
      - 公告内容不在 `sidebarConfig.ts` 里，而在 `src/config/announcementConfig.ts` 中修改 `content`、`link`
        等字段。
      fact:
        fact_id: fact_6a0a664b4a70b6d91c10b8893d06cb2314ce9dd4bcce71d83bda8695a09178e0
        topic: 公告内容
        subject: 公告内容
        predicate: 修改位置
        object: announcementConfig.ts
        statement: 公告内容不在 sidebarConfig.ts 中，而在 src/config/announcementConfig.ts 中修改
          content、link 等字段。
        visibility: public
        source_doc_id: ff_firefly-tutorial-03-customize_md_9f9e9e3f
        evidence_quote: 公告内容不在 `sidebarConfig.ts` 里，而在 `src/config/announcementConfig.ts`
          中修改 `content`、`link` 等字段。
        evidence_anchor: L260-L260
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:24+00:00'
        updated_at: '2026-12-29T08:31:24+00:00'
    - identity:
      - ff_firefly-tutorial-03-customize_md_9f9e9e3f
      - 关于页
      - 关于页
      - 是否受 pages 开关影响
      - 不受影响
      - 关于页永远存在，不受 pages 开关影响。
      - null
      - null
      - '- 这个页面永远存在，不受 `pages` 开关影响。'
      fact:
        fact_id: fact_6e07a615ac18de82d59d29c93a1695a43747f63b5a0c99ce36973a6add5377f3
        topic: 关于页
        subject: 关于页
        predicate: 是否受 pages 开关影响
        object: 不受影响
        statement: 关于页永远存在，不受 pages 开关影响。
        visibility: public
        source_doc_id: ff_firefly-tutorial-03-customize_md_9f9e9e3f
        evidence_quote: '- 这个页面永远存在，不受 `pages` 开关影响。'
        evidence_anchor: L279-L279
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:24+00:00'
        updated_at: '2026-12-29T08:31:24+00:00'
    - identity:
      - ff_firefly-tutorial-03-customize_md_9f9e9e3f
      - favicon
      - favicon
      - 格式要求
      - PNG
      - favicon 必须是 PNG 格式，开启 OG 图功能时配置里需要包含 PNG 图标。
      - null
      - null
      - '- 必须是 **PNG** 格式（开启 OG 图功能时，配置里需要包含 PNG 图标）'
      fact:
        fact_id: fact_db34a39c181b55c645800635a704f80e9a21550e9644e016118b1af6ccf8ca8f
        topic: favicon
        subject: favicon
        predicate: 格式要求
        object: PNG
        statement: favicon 必须是 PNG 格式，开启 OG 图功能时配置里需要包含 PNG 图标。
        visibility: public
        source_doc_id: ff_firefly-tutorial-03-customize_md_9f9e9e3f
        evidence_quote: '- 必须是 **PNG** 格式（开启 OG 图功能时，配置里需要包含 PNG 图标）'
        evidence_anchor: L300-L300
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:24+00:00'
        updated_at: '2026-12-29T08:31:24+00:00'
    - identity:
      - ff_firefly-tutorial-03-customize_md_9f9e9e3f
      - favicon
      - favicon
      - 建议尺寸
      - 32×32 或 64×64
      - favicon 的建议尺寸为 32×32 或 64×64。
      - null
      - null
      - '- 建议尺寸 32×32 或 64×64'
      fact:
        fact_id: fact_a6599544fb71f8460cab228e1b31793b4df15067d9d618371eb137bad13b7f9b
        topic: favicon
        subject: favicon
        predicate: 建议尺寸
        object: 32×32 或 64×64
        statement: favicon 的建议尺寸为 32×32 或 64×64。
        visibility: public
        source_doc_id: ff_firefly-tutorial-03-customize_md_9f9e9e3f
        evidence_quote: '- 建议尺寸 32×32 或 64×64'
        evidence_anchor: L301-L301
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:24+00:00'
        updated_at: '2026-12-29T08:31:24+00:00'
    - identity:
      - ff_firefly-tutorial-03-customize_md_9f9e9e3f
      - favicon
      - favicon
      - 文件名要求
      - 与配置完全一致
      - favicon 文件名大小写要和配置完全一致。
      - null
      - null
      - '- 文件名大小写要和配置完全一致'
      fact:
        fact_id: fact_eb24383e705451401b6d8327c69b19835b874f2d5ae3bd2af8c4733394da3b66
        topic: favicon
        subject: favicon
        predicate: 文件名要求
        object: 与配置完全一致
        statement: favicon 文件名大小写要和配置完全一致。
        visibility: public
        source_doc_id: ff_firefly-tutorial-03-customize_md_9f9e9e3f
        evidence_quote: '- 文件名大小写要和配置完全一致'
        evidence_anchor: L302-L302
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:24+00:00'
        updated_at: '2026-12-29T08:31:24+00:00'
    - identity:
      - ff_firefly-tutorial-03-customize_md_9f9e9e3f
      - 导航栏 Logo
      - 导航栏 Logo
      - 替换方式
      - 覆盖文件或改配置
      - 导航栏 Logo 有两种改法：保留文件名直接覆盖图片，或修改配置中的 value 和 valueDark 指向新文件名。
      - null
      - null
      - '1. **保留文件名**：直接把你的图片覆盖到 `src/assets/images/logo/firefly-light.png` 和 `firefly-dark.png`。

        2. **改配置**：把 `value` 和 `valueDark` 指向你的新文件名。'
      fact:
        fact_id: fact_2f02712e55ac2d70ad551871c47983c1ca57d27d4ffc76a6d4dc0b6d51a725e8
        topic: 导航栏 Logo
        subject: 导航栏 Logo
        predicate: 替换方式
        object: 覆盖文件或改配置
        statement: 导航栏 Logo 有两种改法：保留文件名直接覆盖图片，或修改配置中的 value 和 valueDark 指向新文件名。
        visibility: public
        source_doc_id: ff_firefly-tutorial-03-customize_md_9f9e9e3f
        evidence_quote: '1. **保留文件名**：直接把你的图片覆盖到 `src/assets/images/logo/firefly-light.png`
          和 `firefly-dark.png`。

          2. **改配置**：把 `value` 和 `valueDark` 指向你的新文件名。'
        evidence_anchor: L319-L320
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:24+00:00'
        updated_at: '2026-12-29T08:31:24+00:00'
    - identity:
      - ff_firefly-tutorial-03-customize_md_9f9e9e3f
      - 构建验证
      - pnpm check
      - 检查内容
      - TypeScript、Astro 模板和内容集合
      - pnpm check 会检查 TypeScript、Astro 模板和内容集合。
      - null
      - null
      - 这条命令会检查 TypeScript、Astro 模板和内容集合。
      fact:
        fact_id: fact_47eb08ffe6c36c995347e0fc7b98f53ab5dfcf810e79df29e478673d7537390b
        topic: 构建验证
        subject: pnpm check
        predicate: 检查内容
        object: TypeScript、Astro 模板和内容集合
        statement: pnpm check 会检查 TypeScript、Astro 模板和内容集合。
        visibility: public
        source_doc_id: ff_firefly-tutorial-03-customize_md_9f9e9e3f
        evidence_quote: 这条命令会检查 TypeScript、Astro 模板和内容集合。
        evidence_anchor: L356-L356
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:24+00:00'
        updated_at: '2026-12-29T08:31:24+00:00'
    - identity:
      - ff_firefly-tutorial-03-customize_md_9f9e9e3f
      - 构建验证
      - pnpm build
      - 首次构建行为
      - 可能需几分钟并联网下载字体
      - 首次构建可能需要几分钟，并且会联网下载字体。
      - null
      - null
      - 首次构建可能需要几分钟，并且会联网下载字体。
      fact:
        fact_id: fact_b97faf61df233e0e3c887a22e8a158288931057ce6ac5a00790022f18c2c3eb9
        topic: 构建验证
        subject: pnpm build
        predicate: 首次构建行为
        object: 可能需几分钟并联网下载字体
        statement: 首次构建可能需要几分钟，并且会联网下载字体。
        visibility: public
        source_doc_id: ff_firefly-tutorial-03-customize_md_9f9e9e3f
        evidence_quote: 首次构建可能需要几分钟，并且会联网下载字体。
        evidence_anchor: L362-L362
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:24+00:00'
        updated_at: '2026-12-29T08:31:24+00:00'
    - identity:
      - ff_firefly-tutorial-03-customize_md_9f9e9e3f
      - 构建验证
      - pnpm preview
      - 运行前提
      - 先停掉 pnpm dev
      - 构建成功后预览前需先按 Ctrl + C 停掉 pnpm dev，避免 4321 端口被占用。
      - null
      - null
      - 构建成功后预览（先按 `Ctrl + C` 停掉 `pnpm dev`，避免 4321 端口被占用）：
      fact:
        fact_id: fact_0d1f5dccb1e2cff5f9bd37f9698e977e1ad3461694bd24218d00ec7dfab7688a
        topic: 构建验证
        subject: pnpm preview
        predicate: 运行前提
        object: 先停掉 pnpm dev
        statement: 构建成功后预览前需先按 Ctrl + C 停掉 pnpm dev，避免 4321 端口被占用。
        visibility: public
        source_doc_id: ff_firefly-tutorial-03-customize_md_9f9e9e3f
        evidence_quote: 构建成功后预览（先按 `Ctrl + C` 停掉 `pnpm dev`，避免 4321 端口被占用）：
        evidence_anchor: L362-L362
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:24+00:00'
        updated_at: '2026-12-29T08:31:24+00:00'
    reviews: []
---

## 摘要

本文介绍如何通过修改 Firefly 模板的配置文件，将站点身份、个人信息、导航栏、侧边栏、关于页、favicon 和导航栏 Logo 替换为自己的内容，并给出本地验证与构建检查步骤。所有改动均在本地进行，不影响线上。

## 主张

- Firefly 的设计原则是配置驱动，用户不需要改页面组件，只需修改 src/config 下的几个文件。（`fact_23526b177356062a40771c5ebb1ed3ebeead0fbb09d8d3a352dd2b79af450d2d`，`L4-L4`，现行）
- 本篇所有改动都在本地，不会影响线上。（`fact_131005feb8117320e1cb0b88acea02805d49f66994ac9ef9ef2f6a9f91019ba9`，`L6-L6`，现行）
- site_url 在本地预览时可先填 https://example.com 占位，但正式部署前必须改成真实地址。（`fact_4ccd8ffe55bd304680b05acc3f5b9eedc41f7d25d5efc745cb0bbc8212982558`，`L64-L64`，现行）
- pages 中某项设为 true 时，页面可以访问，导航栏显示入口，前提是配置了内容。（`fact_fc24433467da77232097aa9198de369f3d75d9ae78a29e73586fc1b3fb8a1fb3`，`L88-L88`，现行）
- pages 中某项设为 false 时，页面返回 404，导航栏自动隐藏入口。（`fact_841486360c34bbca36f777a2e59fe757920696edf9096453e9dd48dfd228ffe7`，`L89-L89`，现行）
- 新手建议先只开启 gallery，其余页面保持 false，等第 7 篇讲到对应功能再打开。（`fact_d1ab44f3f83ead582df4ac85b544a2c0c095fc85ddbd0a8e66ec1a1acb496b00`，`L91-L91`，现行）
- 使用 src/assets 相对路径的头像在构建时会自动压缩优化。（`fact_90776c8931a1e5bbf9ffa59ba64ffad96d0b9ca4015fbe41ecdc7b653bef298b`，`L130-L130`，现行）
- 使用 public 绝对路径的头像不会被压缩。（`fact_fbbc7d79f1e734717a87a12f3e24495553e59de25a82a8de338d20cdaf2e64d9`，`L131-L131`，现行）
- 使用远程地址的头像不会被压缩。（`fact_bfe2ec8f774b490763ac759fdc78f96635de2b8097fed35f151c40b53a30999b`，`L132-L132`，现行）
- 推荐把头像放到 src/assets/images/avatar.png，配置里写 assets/images/avatar.png，且不要以 / 开头。（`fact_3475b803f5ba9216946f2b866b1d8b4db710a50624dc7095d4bf4ee567ead821`，`L134-L134`，现行）
- 社交链接的 icon 值来自 Iconify 图标库。（`fact_7bb749b8705d4dc694555a2b9e2d1e7c333322968f21f00ce3f962c1910e789f`，`L138-L138`，现行）
- 导航栏外部链接设置 external: true 表示在新窗口打开。（`fact_31dbbc5794ebc2e04f8a7b297cbf94ec1809743e59628ed978af5c4b9b21654e`，`L196-L196`，现行）
- 侧边栏组件的顺序由数组顺序决定。（`fact_35f217b3df2b590a751ef6ecaeb177233845f4028d824e7c1aaf20ecdb819e91`，`L258-L258`，现行）
- 如果某项功能页面是关闭的，建议把对应的侧边栏组件也设为 enable: false，避免出现空卡片。（`fact_7e9e5e36c520834a2e2d4aaec91cdc84d3b581edae716f923f7611a98036ad61`，`L258-L258`，现行）
- 公告内容不在 sidebarConfig.ts 中，而在 src/config/announcementConfig.ts 中修改 content、link 等字段。（`fact_6a0a664b4a70b6d91c10b8893d06cb2314ce9dd4bcce71d83bda8695a09178e0`，`L260-L260`，现行）
- 关于页永远存在，不受 pages 开关影响。（`fact_6e07a615ac18de82d59d29c93a1695a43747f63b5a0c99ce36973a6add5377f3`，`L279-L279`，现行）
- favicon 必须是 PNG 格式，开启 OG 图功能时配置里需要包含 PNG 图标。（`fact_db34a39c181b55c645800635a704f80e9a21550e9644e016118b1af6ccf8ca8f`，`L300-L300`，现行）
- favicon 的建议尺寸为 32×32 或 64×64。（`fact_a6599544fb71f8460cab228e1b31793b4df15067d9d618371eb137bad13b7f9b`，`L301-L301`，现行）
- favicon 文件名大小写要和配置完全一致。（`fact_eb24383e705451401b6d8327c69b19835b874f2d5ae3bd2af8c4733394da3b66`，`L302-L302`，现行）
- 导航栏 Logo 有两种改法：保留文件名直接覆盖图片，或修改配置中的 value 和 valueDark 指向新文件名。（`fact_2f02712e55ac2d70ad551871c47983c1ca57d27d4ffc76a6d4dc0b6d51a725e8`，`L319-L320`，现行）
- pnpm check 会检查 TypeScript、Astro 模板和内容集合。（`fact_47eb08ffe6c36c995347e0fc7b98f53ab5dfcf810e79df29e478673d7537390b`，`L356-L356`，现行）
- 首次构建可能需要几分钟，并且会联网下载字体。（`fact_b97faf61df233e0e3c887a22e8a158288931057ce6ac5a00790022f18c2c3eb9`，`L362-L362`，现行）
- 构建成功后预览前需先按 Ctrl + C 停掉 pnpm dev，避免 4321 端口被占用。（`fact_0d1f5dccb1e2cff5f9bd37f9698e977e1ad3461694bd24218d00ec7dfab7688a`，`L362-L362`，现行）

## 相关

（暂无已核实的双链）

## 来源

- 原始文档：`ff_firefly-tutorial-03-customize_md_9f9e9e3f`（`public/raw/firefly/ff_firefly-tutorial-03-customize_md_9f9e9e3f.md`）
