---
id: wiki_public_ff_dev-log_md_8a7169a3
title: 开发日志（编译）
source_type: wiki
source_path: dev-log.md
source_hash: sha256:a71c8755b6805371cde4dff6a1595b8d8540cd02c854bc0557c42191d8194112
visibility: public
updated_at: '2026-12-23'
tags:
- 博客
- 日志
- 开发
status: active
supersedes: []
layer: wiki
summary: 开发日志记录了博客从使用 Trae 搭建 FastAPI 动态框架、部署到云服务器，到迁移至 Firefly 模板和 Astro 7 静态框架的过程，并记录了相册、AI
  对话、评论、访问统计、域名切换及 Umami 机器人清理等功能的调整。
entities:
- Trae
- Markdown
- DeepSeek
- FastAPI
- Astro 7
- Firefly
- mini-GPT
- Artalk
- Umami
- Nginx
- Let's Encrypt
- certbot
- GitHub
- bilibili
- GA
- Clarity
- 51la
- AWS
- SwiftShader
- llvmpipe
- 微信 WebView
extra:
  m3:
    version: 1
    raw_doc_id: ff_dev-log_md_8a7169a3
    fingerprint: sha256:51aedf46e6e27f27bf24d10c5f654c54e3ad92cbe192f7febd4498e4176b7633
    facts:
    - identity:
      - ff_dev-log_md_8a7169a3
      - 博客开发
      - 2026.8.21 的博客应用框架
      - 搭建工具
      - Trae
      - 2026.8.21，博客应用框架使用 Trae 搭建，本地测试通过。
      - null
      - null
      - 使用 Trae 搭建应用框架，本地测试通过，实现 Markdown 文本展示和调用大模型 API 对话功能。
      fact:
        fact_id: fact_cab688b3a95aee90a3a69e9b193b364bd5fffedc1613ea106ae925935132fe70
        topic: 博客开发
        subject: 2026.8.21 的博客应用框架
        predicate: 搭建工具
        object: Trae
        statement: 2026.8.21，博客应用框架使用 Trae 搭建，本地测试通过。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: 使用 Trae 搭建应用框架，本地测试通过，实现 Markdown 文本展示和调用大模型 API 对话功能。
        evidence_anchor: L6-L6
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - 博客开发
      - 2026.8.21 的博客文章管理
      - 发布方式
      - 在 posts/ 目录新增 .md 文件
      - 2026.8.21，博客文章管理通过在 posts/ 目录新增 .md 文件即可发布，无需后台。
      - null
      - null
      - 文章管理：在 `posts/` 目录新增 `.md` 文件即可发布，无需后台
      fact:
        fact_id: fact_3305d9c670dc9818b3755be9306ca842bc04f05c47865670a22b86c8f74ece3f
        topic: 博客开发
        subject: 2026.8.21 的博客文章管理
        predicate: 发布方式
        object: 在 posts/ 目录新增 .md 文件
        statement: 2026.8.21，博客文章管理通过在 posts/ 目录新增 .md 文件即可发布，无需后台。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: 文章管理：在 `posts/` 目录新增 `.md` 文件即可发布，无需后台
        evidence_anchor: L9-L9
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - 博客部署
      - 2026.8.22 的博客项目
      - 部署状态
      - 云服务器公开可浏览
      - 2026.8.22，博客项目部署至云服务器并公开可浏览。
      - null
      - null
      - 项目部署至云服务器，公开可浏览。
      fact:
        fact_id: fact_a73c901f66f9c89479fd5234d6678f5ee98d438e3eedc61ec6ac0f53f6b7a28a
        topic: 博客部署
        subject: 2026.8.22 的博客项目
        predicate: 部署状态
        object: 云服务器公开可浏览
        statement: 2026.8.22，博客项目部署至云服务器并公开可浏览。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: 项目部署至云服务器，公开可浏览。
        evidence_anchor: L14-L14
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - 相册功能
      - 2026.8.23 的 Trae 项目
      - 新增功能
      - 相册功能
      - 2026.8.23，Trae 项目更新并新增相册功能。
      - null
      - null
      - Trae 项目更新，新增相册功能。
      fact:
        fact_id: fact_60c03315d4b594f095d60f2ff4aaa47d1c81cf9a2ff0bfc63573b8793a1cc299
        topic: 相册功能
        subject: 2026.8.23 的 Trae 项目
        predicate: 新增功能
        object: 相册功能
        statement: 2026.8.23，Trae 项目更新并新增相册功能。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: Trae 项目更新，新增相册功能。
        evidence_anchor: L20-L20
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - 相册功能
      - 2026.8.23 的相册图片
      - 保存方式
      - 本地保存
      - 2026.8.23，相册图片采用本地保存。
      - null
      - null
      - 相册：相册页和详情页，图片本地保存
      fact:
        fact_id: fact_5c7d251d6cd1cd92626e0b2b2d2a302c793af06c786a74a6689c6e47def995d4
        topic: 相册功能
        subject: 2026.8.23 的相册图片
        predicate: 保存方式
        object: 本地保存
        statement: 2026.8.23，相册图片采用本地保存。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: 相册：相册页和详情页，图片本地保存
        evidence_anchor: L22-L22
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - 仓库管理
      - 2026.8.24 的 photos/ 和 models/ 目录
      - Git 忽略状态
      - 已加入 .gitignore
      - 2026.8.24，photos/ 和 models/ 被加入 .gitignore，大文件被移出仓库并重新部署。
      - null
      - null
      - 把 `photos/`、`models/` 加入 `.gitignore`，并将大文件移出仓库，重新部署。
      fact:
        fact_id: fact_dacfb96f2823e1fc9b4456ccc54b06a470aa854cc87ab2f568184b5daa741896
        topic: 仓库管理
        subject: 2026.8.24 的 photos/ 和 models/ 目录
        predicate: Git 忽略状态
        object: 已加入 .gitignore
        statement: 2026.8.24，photos/ 和 models/ 被加入 .gitignore，大文件被移出仓库并重新部署。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: 把 `photos/`、`models/` 加入 `.gitignore`，并将大文件移出仓库，重新部署。
        evidence_anchor: L27-L27
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - 安全问题
      - 2026.8.24 的博客
      - 修复问题
      - 存储型 XSS 漏洞
      - 2026.8.24，博客修复了存储型 XSS 漏洞。
      - null
      - null
      - '修复两个问题：


        1. 存储型 XSS 漏洞'
      fact:
        fact_id: fact_9a77bc99376ec3ccd4f0905e19e976e5492e7dd1ad86d342cba8ddf6ad3e3a8b
        topic: 安全问题
        subject: 2026.8.24 的博客
        predicate: 修复问题
        object: 存储型 XSS 漏洞
        statement: 2026.8.24，博客修复了存储型 XSS 漏洞。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: '修复两个问题：


          1. 存储型 XSS 漏洞'
        evidence_anchor: L29-L31
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - 样式问题
      - 2026.8.24 的博客
      - 修复问题
      - 旧 CSS 缓存覆盖新 CSS
      - 2026.8.24，博客修复了旧 CSS 缓存覆盖新 CSS 导致的样式失效问题。
      - null
      - null
      - 2. 旧 CSS 缓存覆盖新 CSS 导致的样式失效
      fact:
        fact_id: fact_7c90e56946fc6ccb7283d96fea1baeb127a3b693db17b196ba0a39455cdfe9d0
        topic: 样式问题
        subject: 2026.8.24 的博客
        predicate: 修复问题
        object: 旧 CSS 缓存覆盖新 CSS
        statement: 2026.8.24，博客修复了旧 CSS 缓存覆盖新 CSS 导致的样式失效问题。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: 2. 旧 CSS 缓存覆盖新 CSS 导致的样式失效
        evidence_anchor: L32-L32
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - AI 对话
      - 2026.8.25 的 AI 对话
      - 功能模式
      - 角色扮演
      - 2026.8.25，AI 对话改为角色扮演，通过注入系统提示词实现博客主人角色扮演。
      - null
      - null
      - AI 对话改为角色扮演：注入系统提示词，实现博客主人角色扮演
      fact:
        fact_id: fact_150a1e453337eb1fa9e7f003a550079f7b9a0edfd750ae925376091d4931fba0
        topic: AI 对话
        subject: 2026.8.25 的 AI 对话
        predicate: 功能模式
        object: 角色扮演
        statement: 2026.8.25，AI 对话改为角色扮演，通过注入系统提示词实现博客主人角色扮演。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: AI 对话改为角色扮演：注入系统提示词，实现博客主人角色扮演
        evidence_anchor: L36-L36
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - AI 对话
      - 2026.8.25 的 AI 对话系统提示词
      - 回退提示词
      - FALLBACK_PROMPT
      - 2026.8.25，当系统提示词文件不存在、为空、仅含注释或发生 IO 错误时，AI 对话回退到 FALLBACK_PROMPT。
      - null
      - null
      - 否则（不存在 / 空 / 仅注释 / IO 错误）→ 回退 FALLBACK_PROMPT
      fact:
        fact_id: fact_5f9b7efd07ad53f6cd0989ed6010c54253d3a1a3f01078f8f6eb7a5b05bce413
        topic: AI 对话
        subject: 2026.8.25 的 AI 对话系统提示词
        predicate: 回退提示词
        object: FALLBACK_PROMPT
        statement: 2026.8.25，当系统提示词文件不存在、为空、仅含注释或发生 IO 错误时，AI 对话回退到 FALLBACK_PROMPT。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: 否则（不存在 / 空 / 仅注释 / IO 错误）→ 回退 FALLBACK_PROMPT
        evidence_anchor: L46-L46
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - AI 对话
      - 2026.8.26 的对话系统提示词
      - 调整目标
      - 减少模型出戏
      - 2026.8.26，对话系统提示词被调整以减少模型出戏，避免主动承认自己是 AI。
      - null
      - null
      - '调整对话系统提示词：


        - 减少模型出戏，避免主动承认自己是 AI'
      fact:
        fact_id: fact_9685dca212718331f6e9b896091292e99b1daa49520cd7e54cbf8ada88cc18a4
        topic: AI 对话
        subject: 2026.8.26 的对话系统提示词
        predicate: 调整目标
        object: 减少模型出戏
        statement: 2026.8.26，对话系统提示词被调整以减少模型出戏，避免主动承认自己是 AI。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: '调整对话系统提示词：


          - 减少模型出戏，避免主动承认自己是 AI'
        evidence_anchor: L54-L56
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - 博客迁移
      - 2026.11.4 - 11.5 的博客
      - 迁移目标
      - Firefly 模板
      - 2026.11.4 至 11.5，原博客的文章和相册被迁移到 Firefly 模板并部署到云服务器。
      - null
      - null
      - 使用 Trae 将原博客的文章、相册**迁移到 Firefly 模板**，并部署到云服务器。
      fact:
        fact_id: fact_a578746edb7e3b02ec451091badc01a17ec3ac00cce2e7fac8979ceb48b0db1f
        topic: 博客迁移
        subject: 2026.11.4 - 11.5 的博客
        predicate: 迁移目标
        object: Firefly 模板
        statement: 2026.11.4 至 11.5，原博客的文章和相册被迁移到 Firefly 模板并部署到云服务器。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: 使用 Trae 将原博客的文章、相册**迁移到 Firefly 模板**，并部署到云服务器。
        evidence_anchor: L64-L64
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - 博客迁移
      - 2026.11.4 - 11.5 的博客框架
      - 框架类型
      - Astro 7 静态框架
      - 2026.11.4 至 11.5，博客从 FastAPI 动态框架变为以 Astro 7 为核心的静态框架。
      - null
      - null
      - 从 FastAPI 动态框架变为以 Astro 7 为核心的静态框架。
      fact:
        fact_id: fact_16bf57926bf094d2f3b0d1883ba863360f64a203c7eeaf5a924cd8543d95ca6c
        topic: 博客迁移
        subject: 2026.11.4 - 11.5 的博客框架
        predicate: 框架类型
        object: Astro 7 静态框架
        statement: 2026.11.4 至 11.5，博客从 FastAPI 动态框架变为以 Astro 7 为核心的静态框架。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: 从 FastAPI 动态框架变为以 Astro 7 为核心的静态框架。
        evidence_anchor: L66-L66
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - 博客迁移
      - 2026.11.4 - 11.5 的 mini-GPT 和 AI 对话模块
      - 迁移状态
      - 未迁移
      - 2026.11.4 至 11.5，原博客的 mini-GPT 和 AI 对话模块未被迁移。
      - null
      - null
      - 未迁移原博客的 mini-GPT（自训练的字符级中文小模型，约 13.9M 参数，单轮对话）和 AI 对话模块（调用 DeepSeek API）。
      fact:
        fact_id: fact_8a3602ee975ad8ac8bdc07b9f93d45e0be9eada926c0b359a8160e4bab86412b
        topic: 博客迁移
        subject: 2026.11.4 - 11.5 的 mini-GPT 和 AI 对话模块
        predicate: 迁移状态
        object: 未迁移
        statement: 2026.11.4 至 11.5，原博客的 mini-GPT 和 AI 对话模块未被迁移。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: 未迁移原博客的 mini-GPT（自训练的字符级中文小模型，约 13.9M 参数，单轮对话）和 AI 对话模块（调用
          DeepSeek API）。
        evidence_anchor: L72-L72
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - 音乐播放器
      - 2026.11.6 的博客
      - 启用状态
      - 已启用
      - 2026.11.6，博客启用音乐播放器并上传了几首歌。
      - null
      - null
      - 调整部分配置，**启用音乐播放器**，上传了几首歌。
      fact:
        fact_id: fact_b0c2f0dea8cba0a9485c1307c09426cc57b146fdd3ca4d48b7f12c8f280830ca
        topic: 音乐播放器
        subject: 2026.11.6 的博客
        predicate: 启用状态
        object: 已启用
        statement: 2026.11.6，博客启用音乐播放器并上传了几首歌。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: 调整部分配置，**启用音乐播放器**，上传了几首歌。
        evidence_anchor: L76-L76
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - 图片压缩
      - 2026.11.8 的相册图片
      - 压缩格式
      - .webp
      - 2026.11.8，新建图片压缩脚本将相册图片批量压缩为 .webp，明显加快加载速度。
      - null
      - null
      - 新建图片压缩脚本，将**相册图片批量压缩**为 `.webp`，明显加快加载速度。
      fact:
        fact_id: fact_edcc500b3f59379e1b106077adc979cec8fe85c249eb150ab3c82339d91d75c9
        topic: 图片压缩
        subject: 2026.11.8 的相册图片
        predicate: 压缩格式
        object: .webp
        statement: 2026.11.8，新建图片压缩脚本将相册图片批量压缩为 .webp，明显加快加载速度。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: 新建图片压缩脚本，将**相册图片批量压缩**为 `.webp`，明显加快加载速度。
        evidence_anchor: L80-L80
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - 缓存配置
      - 2026.11.8 的 Nginx location /
      - Cache-Control
      - no-cache, must-revalidate
      - '2026.11.8，Nginx 为 location / 设置 Cache-Control: no-cache, must-revalidate，以避免浏览器复用旧
        HTML 引用已删除的 CSS/JS。'
      - null
      - null
      - 'Nginx 为 `location /` 设置 `Cache-Control: no-cache, must-revalidate`，避免浏览器复用旧
        HTML 引用已删除的 CSS/JS；`/_astro/`、`/gallery/` 仍走长缓存。'
      fact:
        fact_id: fact_1e1ea6b8f0e8d9c421b60a5bf7b4948084414a45fb16ef201a82ef99e6fa279d
        topic: 缓存配置
        subject: 2026.11.8 的 Nginx location /
        predicate: Cache-Control
        object: no-cache, must-revalidate
        statement: '2026.11.8，Nginx 为 location / 设置 Cache-Control: no-cache, must-revalidate，以避免浏览器复用旧
          HTML 引用已删除的 CSS/JS。'
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: 'Nginx 为 `location /` 设置 `Cache-Control: no-cache, must-revalidate`，避免浏览器复用旧
          HTML 引用已删除的 CSS/JS；`/_astro/`、`/gallery/` 仍走长缓存。'
        evidence_anchor: L84-L84
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - 动态功能
      - 2026.11.10 的博客
      - 启用状态
      - 已启用
      - 2026.11.10，博客启用动态功能。
      - null
      - null
      - '**启用动态功能。**'
      fact:
        fact_id: fact_0faf3fbed5e274d3da5e899408ae83d085e570fa29dfb54426dd984c3e7a6581
        topic: 动态功能
        subject: 2026.11.10 的博客
        predicate: 启用状态
        object: 已启用
        statement: 2026.11.10，博客启用动态功能。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: '**启用动态功能。**'
        evidence_anchor: L88-L88
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - 评论功能
      - 2026.11.15 - 11.16 的博客
      - 评论系统
      - Artalk
      - 2026.11.15 至 11.16，博客启用 Artalk 评论功能，留言板和每篇文章各有独立评论区。
      - null
      - null
      - '**启用评论功能（Artalk），并开启博客访问量统计。**


        留言板和每篇文章各有独立评论区。'
      fact:
        fact_id: fact_d6a29e22eb6a3f23fe3223e11464888206dc6e1050a8af038264e6f8b45ea96f
        topic: 评论功能
        subject: 2026.11.15 - 11.16 的博客
        predicate: 评论系统
        object: Artalk
        statement: 2026.11.15 至 11.16，博客启用 Artalk 评论功能，留言板和每篇文章各有独立评论区。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: '**启用评论功能（Artalk），并开启博客访问量统计。**


          留言板和每篇文章各有独立评论区。'
        evidence_anchor: L96-L98
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - 访问量统计
      - 2026.11.15 - 11.16 的博客访问量统计
      - 更新方式
      - 手动 pnpm build
      - 2026.11.15 至 11.16，站点显示的访问量更新时机是每次手动 pnpm build 构建，因此访问量更新依赖手动操作。
      - null
      - null
      - 由于站点静态性，目前站点显示的访问量更新时机是每次手动`pnpm build`构建，故**访问量更新依赖手动操作**，不够及时，有一定的缺陷。
      fact:
        fact_id: fact_d92cb4eff50a1f29ee95618e8372f7b23b8ac8d2d160d35a2f3d1e71640f262d
        topic: 访问量统计
        subject: 2026.11.15 - 11.16 的博客访问量统计
        predicate: 更新方式
        object: 手动 pnpm build
        statement: 2026.11.15 至 11.16，站点显示的访问量更新时机是每次手动 pnpm build 构建，因此访问量更新依赖手动操作。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: 由于站点静态性，目前站点显示的访问量更新时机是每次手动`pnpm build`构建，故**访问量更新依赖手动操作**，不够及时，有一定的缺陷。
        evidence_anchor: L100-L100
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - 模板清理
      - 2026.11.21 的博客项目
      - 语言包保留范围
      - 中英俄
      - 2026.11.21，博客项目删除了除中英俄外的语言包。
      - null
      - null
      - 删除了项目内一些不使用的模板功能，删除了除中英俄外的语言包，对“站点统计”标签做了小改动。
      fact:
        fact_id: fact_c45b0ff99dc14a1151bb175acbe84d2afb9efdfe2286a9608a94393d354717e1
        topic: 模板清理
        subject: 2026.11.21 的博客项目
        predicate: 语言包保留范围
        object: 中英俄
        statement: 2026.11.21，博客项目删除了除中英俄外的语言包。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: 删除了项目内一些不使用的模板功能，删除了除中英俄外的语言包，对“站点统计”标签做了小改动。
        evidence_anchor: L106-L106
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - bilibili 视频卡片
      - 2026.11.29 的 bilibili 视频卡片
      - 数据抓取命令
      - pnpm bilibili-cards
      - 2026.11.29，bilibili 视频卡片的数据由 pnpm bilibili-cards 在本地抓取并缓存。
      - null
      - null
      - 数据由 `pnpm bilibili-cards` 在本地抓取并缓存在 `src/constants/bilibili-data.json`，需随文章上传到服务器。
      fact:
        fact_id: fact_a233d88e696705abd7e13ca5c5c14d80f90816baa883a9540f79e574b0648ec1
        topic: bilibili 视频卡片
        subject: 2026.11.29 的 bilibili 视频卡片
        predicate: 数据抓取命令
        object: pnpm bilibili-cards
        statement: 2026.11.29，bilibili 视频卡片的数据由 pnpm bilibili-cards 在本地抓取并缓存。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: 数据由 `pnpm bilibili-cards` 在本地抓取并缓存在 `src/constants/bilibili-data.json`，需随文章上传到服务器。
        evidence_anchor: L110-L110
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - 访问统计
      - 2026.12.8 的 404 页
      - 统计脚本注入状态
      - 不再注入
      - 2026.12.8，404 页不再注入统计脚本，覆盖 Umami、GA、Clarity 和 51la。
      - null
      - null
      - '**404 页不再注入统计脚本**：`Layout` / `MainGridLayout` 新增 `enableAnalytics` 开关（默认开启），`404.astro`
        传 `false`，一并覆盖 Umami / GA / Clarity / 51la。'
      fact:
        fact_id: fact_57c82e98e3c0548bcdea5fd86dd38cae704f3ba78cdbcace930c72287430e74a
        topic: 访问统计
        subject: 2026.12.8 的 404 页
        predicate: 统计脚本注入状态
        object: 不再注入
        statement: 2026.12.8，404 页不再注入统计脚本，覆盖 Umami、GA、Clarity 和 51la。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: '**404 页不再注入统计脚本**：`Layout` / `MainGridLayout` 新增 `enableAnalytics`
          开关（默认开启），`404.astro` 传 `false`，一并覆盖 Umami / GA / Clarity / 51la。'
        evidence_anchor: L122-L122
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - 访问统计
      - 2026.12.8 的 Umami 历史数据
      - 清理结果
      - 删除扫描器事件 53 条与空会话 35 个
      - 2026.12.8，Umami 历史数据中删除了扫描器产生的事件 53 条与空会话 35 个。
      - null
      - null
      - '**清理历史数据**：删除扫描器产生的事件 53 条与空会话 35 个；再按屏幕尺寸指纹（`1707x1067`、`1463x915`）删除自己的会话
        27 个、事件 263 条，只保留真实访客记录。'
      fact:
        fact_id: fact_656b08bceff7ff44427a976f95e40e7cc69a7e6a3241c2368e7d346aa36eb3f1
        topic: 访问统计
        subject: 2026.12.8 的 Umami 历史数据
        predicate: 清理结果
        object: 删除扫描器事件 53 条与空会话 35 个
        statement: 2026.12.8，Umami 历史数据中删除了扫描器产生的事件 53 条与空会话 35 个。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: '**清理历史数据**：删除扫描器产生的事件 53 条与空会话 35 个；再按屏幕尺寸指纹（`1707x1067`、`1463x915`）删除自己的会话
          27 个、事件 263 条，只保留真实访客记录。'
        evidence_anchor: L124-L124
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - 访问统计
      - 2026.12.10 的 Umami 数据库时区
      - 时区设置
      - UTC
      - 2026.12.10，Umami 数据库时区被改为 UTC，以修复写入时间整体回退 8 小时的问题。
      - null
      - null
      - 改为 `ALTER DATABASE umami SET timezone TO 'UTC'` 并重启后，写入时间与 `date` 一致，Realtime
        恢复。
      fact:
        fact_id: fact_78acf1b99b2d1e32972bd9ab615ed95f1e976b48b91bc6ba98a1e102811bf133
        topic: 访问统计
        subject: 2026.12.10 的 Umami 数据库时区
        predicate: 时区设置
        object: UTC
        statement: 2026.12.10，Umami 数据库时区被改为 UTC，以修复写入时间整体回退 8 小时的问题。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: 改为 `ALTER DATABASE umami SET timezone TO 'UTC'` 并重启后，写入时间与
          `date` 一致，Realtime 恢复。
        evidence_anchor: L130-L130
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - 访问统计
      - 2026.12.10 的 Umami 扫描器清理
      - 清理结果
      - 删除 40 个机器人会话
      - 2026.12.10，Umami 扫描器清理删除了 40 个机器人会话，剩余 40 个会话和 52 条事件。
      - null
      - null
      - '**扫描器清理**：用 Nginx 日志的 UA 与库内时间对齐（库时间 = 真实时间 − 8 小时），再叠加设备指纹（`1600x1200`、`800x600`、`en-US`）交叉验证，删除
        40 个机器人会话，剩余 40 个会话 / 52 条事件。'
      fact:
        fact_id: fact_dc6ba13e219c1bf09d5a54d05895715faad2498fdc20b41d7d6b706942484564
        topic: 访问统计
        subject: 2026.12.10 的 Umami 扫描器清理
        predicate: 清理结果
        object: 删除 40 个机器人会话
        statement: 2026.12.10，Umami 扫描器清理删除了 40 个机器人会话，剩余 40 个会话和 52 条事件。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: '**扫描器清理**：用 Nginx 日志的 UA 与库内时间对齐（库时间 = 真实时间 − 8 小时），再叠加设备指纹（`1600x1200`、`800x600`、`en-US`）交叉验证，删除
          40 个机器人会话，剩余 40 个会话 / 52 条事件。'
        evidence_anchor: L131-L131
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - 域名切换
      - 2026.12.18 的博客站点
      - 站点地址
      - https://snowy.xz.cn
      - 2026.12.18，域名备案完成，站点从 http://124.223.166.233 切换到 https://snowy.xz.cn。
      - null
      - null
      - '**域名备案完成，站点从 `http://124.223.166.233` 切换到 `https://snowy.xz.cn`。**'
      fact:
        fact_id: fact_bb4ed379fe1ff4bcda397dd45d3334cd9d32d9fdbe3dea52ed229d2f2a188651
        topic: 域名切换
        subject: 2026.12.18 的博客站点
        predicate: 站点地址
        object: https://snowy.xz.cn
        statement: 2026.12.18，域名备案完成，站点从 http://124.223.166.233 切换到 https://snowy.xz.cn。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: '**域名备案完成，站点从 `http://124.223.166.233` 切换到 `https://snowy.xz.cn`。**'
        evidence_anchor: L137-L137
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - 域名切换
      - 2026.12.18 的博客域名
      - 主址
      - 裸域
      - 2026.12.18，博客以裸域为主址，www 与旧 IP 全部 301 到裸域。
      - null
      - null
      - '**域名与证书**：裸域为主址，`www` 与旧 IP 全部 301 到裸域；用 certbot 签发 Let''s Encrypt 证书，`certbot.timer`
        自动续期。'
      fact:
        fact_id: fact_64f64598271fb3d569667015c683287dcfa58757f02447d00ed3c87e57eb5773
        topic: 域名切换
        subject: 2026.12.18 的博客域名
        predicate: 主址
        object: 裸域
        statement: 2026.12.18，博客以裸域为主址，www 与旧 IP 全部 301 到裸域。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: '**域名与证书**：裸域为主址，`www` 与旧 IP 全部 301 到裸域；用 certbot 签发 Let''s
          Encrypt 证书，`certbot.timer` 自动续期。'
        evidence_anchor: L139-L139
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - 评论后端
      - 2026.12.18 的 Artalk
      - 访问路径
      - 主站 443 的 /comments/ 反代
      - 2026.12.18，Artalk 从 8080 独立端口改为主站 443 的 /comments/ 反代，8080 放行被下线。
      - null
      - null
      - '**评论后端**：Artalk 从 8080 独立端口改为主站 443 的 `/comments/` 反代（`proxy_pass` 结尾斜杠剥前缀），云安全组与
        `ufw` 的 8080 放行一并下线；`trusted_domains` 改为新域名，否则评论区 CORS 报错。'
      fact:
        fact_id: fact_47860992be1c067eb837c3b170ba21d5656b5c1072535a6f7d71faa73ae8c09a
        topic: 评论后端
        subject: 2026.12.18 的 Artalk
        predicate: 访问路径
        object: 主站 443 的 /comments/ 反代
        statement: 2026.12.18，Artalk 从 8080 独立端口改为主站 443 的 /comments/ 反代，8080 放行被下线。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: '**评论后端**：Artalk 从 8080 独立端口改为主站 443 的 `/comments/` 反代（`proxy_pass`
          结尾斜杠剥前缀），云安全组与 `ufw` 的 8080 放行一并下线；`trusted_domains` 改为新域名，否则评论区 CORS 报错。'
        evidence_anchor: L141-L141
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - 访问统计
      - 2026.12.23 的 Umami 前端过滤
      - 过滤手段
      - 环境指纹
      - 2026.12.23，第三轮 Umami 机器人清理将过滤手段从 UA 特征推进到环境指纹。
      - null
      - null
      - '**第三轮 Umami 机器人清理，过滤手段从「UA 特征」推进到「环境指纹」。**'
      fact:
        fact_id: fact_a2b5afcc4e9e90929a6716e7528733f518cd4c8395ab525146fe1b89f3928b46
        topic: 访问统计
        subject: 2026.12.23 的 Umami 前端过滤
        predicate: 过滤手段
        object: 环境指纹
        statement: 2026.12.23，第三轮 Umami 机器人清理将过滤手段从 UA 特征推进到环境指纹。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: '**第三轮 Umami 机器人清理，过滤手段从「UA 特征」推进到「环境指纹」。**'
        evidence_anchor: L146-L146
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    - identity:
      - ff_dev-log_md_8a7169a3
      - 访问统计
      - 2026.12.23 的 Umami 数据审核
      - iOS 会话保留结果
      - 保留 1 条广州微信 WebView
      - 2026.12.23，Umami 数据审核对全量 17 条 iOS 会话判掉 16 条，仅保留 1 条广州微信 WebView。
      - null
      - null
      - '**数据审核**：全量 17 条 iOS 会话判掉 16 条（`430x932` ×14、`430x739`、`390x664`），依据是同一分钟
        6 个独立会话、同页秒级重复、跨天只打首页；仅保留 1 条广州微信 WebView。'
      fact:
        fact_id: fact_8bc09c0d44a7e291deaaa50af6ea29a6b34ceeddfa2c8908b59a64ef7164c178
        topic: 访问统计
        subject: 2026.12.23 的 Umami 数据审核
        predicate: iOS 会话保留结果
        object: 保留 1 条广州微信 WebView
        statement: 2026.12.23，Umami 数据审核对全量 17 条 iOS 会话判掉 16 条，仅保留 1 条广州微信 WebView。
        visibility: public
        source_doc_id: ff_dev-log_md_8a7169a3
        evidence_quote: '**数据审核**：全量 17 条 iOS 会话判掉 16 条（`430x932` ×14、`430x739`、`390x664`），依据是同一分钟
          6 个独立会话、同页秒级重复、跨天只打首页；仅保留 1 条广州微信 WebView。'
        evidence_anchor: L151-L151
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T05:16:54+00:00'
        updated_at: '2026-12-29T05:16:54+00:00'
    reviews: []
---

## 摘要

开发日志记录了博客从使用 Trae 搭建 FastAPI 动态框架、部署到云服务器，到迁移至 Firefly 模板和 Astro 7 静态框架的过程，并记录了相册、AI 对话、评论、访问统计、域名切换及 Umami 机器人清理等功能的调整。

## 主张

- 2026.8.21，博客应用框架使用 Trae 搭建，本地测试通过。（`fact_cab688b3a95aee90a3a69e9b193b364bd5fffedc1613ea106ae925935132fe70`，`L6-L6`，现行）
- 2026.8.21，博客文章管理通过在 posts/ 目录新增 .md 文件即可发布，无需后台。（`fact_3305d9c670dc9818b3755be9306ca842bc04f05c47865670a22b86c8f74ece3f`，`L9-L9`，现行）
- 2026.8.22，博客项目部署至云服务器并公开可浏览。（`fact_a73c901f66f9c89479fd5234d6678f5ee98d438e3eedc61ec6ac0f53f6b7a28a`，`L14-L14`，现行）
- 2026.8.23，Trae 项目更新并新增相册功能。（`fact_60c03315d4b594f095d60f2ff4aaa47d1c81cf9a2ff0bfc63573b8793a1cc299`，`L20-L20`，现行）
- 2026.8.23，相册图片采用本地保存。（`fact_5c7d251d6cd1cd92626e0b2b2d2a302c793af06c786a74a6689c6e47def995d4`，`L22-L22`，现行）
- 2026.8.24，photos/ 和 models/ 被加入 .gitignore，大文件被移出仓库并重新部署。（`fact_dacfb96f2823e1fc9b4456ccc54b06a470aa854cc87ab2f568184b5daa741896`，`L27-L27`，现行）
- 2026.8.24，博客修复了存储型 XSS 漏洞。（`fact_9a77bc99376ec3ccd4f0905e19e976e5492e7dd1ad86d342cba8ddf6ad3e3a8b`，`L29-L31`，现行）
- 2026.8.24，博客修复了旧 CSS 缓存覆盖新 CSS 导致的样式失效问题。（`fact_7c90e56946fc6ccb7283d96fea1baeb127a3b693db17b196ba0a39455cdfe9d0`，`L32-L32`，现行）
- 2026.8.25，AI 对话改为角色扮演，通过注入系统提示词实现博客主人角色扮演。（`fact_150a1e453337eb1fa9e7f003a550079f7b9a0edfd750ae925376091d4931fba0`，`L36-L36`，现行）
- 2026.8.25，当系统提示词文件不存在、为空、仅含注释或发生 IO 错误时，AI 对话回退到 FALLBACK_PROMPT。（`fact_5f9b7efd07ad53f6cd0989ed6010c54253d3a1a3f01078f8f6eb7a5b05bce413`，`L46-L46`，现行）
- 2026.8.26，对话系统提示词被调整以减少模型出戏，避免主动承认自己是 AI。（`fact_9685dca212718331f6e9b896091292e99b1daa49520cd7e54cbf8ada88cc18a4`，`L54-L56`，现行）
- 2026.11.4 至 11.5，原博客的文章和相册被迁移到 Firefly 模板并部署到云服务器。（`fact_a578746edb7e3b02ec451091badc01a17ec3ac00cce2e7fac8979ceb48b0db1f`，`L64-L64`，现行）
- 2026.11.4 至 11.5，博客从 FastAPI 动态框架变为以 Astro 7 为核心的静态框架。（`fact_16bf57926bf094d2f3b0d1883ba863360f64a203c7eeaf5a924cd8543d95ca6c`，`L66-L66`，现行）
- 2026.11.4 至 11.5，原博客的 mini-GPT 和 AI 对话模块未被迁移。（`fact_8a3602ee975ad8ac8bdc07b9f93d45e0be9eada926c0b359a8160e4bab86412b`，`L72-L72`，现行）
- 2026.11.6，博客启用音乐播放器并上传了几首歌。（`fact_b0c2f0dea8cba0a9485c1307c09426cc57b146fdd3ca4d48b7f12c8f280830ca`，`L76-L76`，现行）
- 2026.11.8，新建图片压缩脚本将相册图片批量压缩为 .webp，明显加快加载速度。（`fact_edcc500b3f59379e1b106077adc979cec8fe85c249eb150ab3c82339d91d75c9`，`L80-L80`，现行）
- 2026.11.8，Nginx 为 location / 设置 Cache-Control: no-cache, must-revalidate，以避免浏览器复用旧 HTML 引用已删除的 CSS/JS。（`fact_1e1ea6b8f0e8d9c421b60a5bf7b4948084414a45fb16ef201a82ef99e6fa279d`，`L84-L84`，现行）
- 2026.11.10，博客启用动态功能。（`fact_0faf3fbed5e274d3da5e899408ae83d085e570fa29dfb54426dd984c3e7a6581`，`L88-L88`，现行）
- 2026.11.15 至 11.16，博客启用 Artalk 评论功能，留言板和每篇文章各有独立评论区。（`fact_d6a29e22eb6a3f23fe3223e11464888206dc6e1050a8af038264e6f8b45ea96f`，`L96-L98`，现行）
- 2026.11.15 至 11.16，站点显示的访问量更新时机是每次手动 pnpm build 构建，因此访问量更新依赖手动操作。（`fact_d92cb4eff50a1f29ee95618e8372f7b23b8ac8d2d160d35a2f3d1e71640f262d`，`L100-L100`，现行）
- 2026.11.21，博客项目删除了除中英俄外的语言包。（`fact_c45b0ff99dc14a1151bb175acbe84d2afb9efdfe2286a9608a94393d354717e1`，`L106-L106`，现行）
- 2026.11.29，bilibili 视频卡片的数据由 pnpm bilibili-cards 在本地抓取并缓存。（`fact_a233d88e696705abd7e13ca5c5c14d80f90816baa883a9540f79e574b0648ec1`，`L110-L110`，现行）
- 2026.12.8，404 页不再注入统计脚本，覆盖 Umami、GA、Clarity 和 51la。（`fact_57c82e98e3c0548bcdea5fd86dd38cae704f3ba78cdbcace930c72287430e74a`，`L122-L122`，现行）
- 2026.12.8，Umami 历史数据中删除了扫描器产生的事件 53 条与空会话 35 个。（`fact_656b08bceff7ff44427a976f95e40e7cc69a7e6a3241c2368e7d346aa36eb3f1`，`L124-L124`，现行）
- 2026.12.10，Umami 数据库时区被改为 UTC，以修复写入时间整体回退 8 小时的问题。（`fact_78acf1b99b2d1e32972bd9ab615ed95f1e976b48b91bc6ba98a1e102811bf133`，`L130-L130`，现行）
- 2026.12.10，Umami 扫描器清理删除了 40 个机器人会话，剩余 40 个会话和 52 条事件。（`fact_dc6ba13e219c1bf09d5a54d05895715faad2498fdc20b41d7d6b706942484564`，`L131-L131`，现行）
- 2026.12.18，域名备案完成，站点从 http://124.223.166.233 切换到 https://snowy.xz.cn。（`fact_bb4ed379fe1ff4bcda397dd45d3334cd9d32d9fdbe3dea52ed229d2f2a188651`，`L137-L137`，现行）
- 2026.12.18，博客以裸域为主址，www 与旧 IP 全部 301 到裸域。（`fact_64f64598271fb3d569667015c683287dcfa58757f02447d00ed3c87e57eb5773`，`L139-L139`，现行）
- 2026.12.18，Artalk 从 8080 独立端口改为主站 443 的 /comments/ 反代，8080 放行被下线。（`fact_47860992be1c067eb837c3b170ba21d5656b5c1072535a6f7d71faa73ae8c09a`，`L141-L141`，现行）
- 2026.12.23，第三轮 Umami 机器人清理将过滤手段从 UA 特征推进到环境指纹。（`fact_a2b5afcc4e9e90929a6716e7528733f518cd4c8395ab525146fe1b89f3928b46`，`L146-L146`，现行）
- 2026.12.23，Umami 数据审核对全量 17 条 iOS 会话判掉 16 条，仅保留 1 条广州微信 WebView。（`fact_8bc09c0d44a7e291deaaa50af6ea29a6b34ceeddfa2c8908b59a64ef7164c178`，`L151-L151`，现行）

## 相关

（暂无已核实的双链）

## 来源

- 原始文档：`ff_dev-log_md_8a7169a3`（`public/raw/firefly/ff_dev-log_md_8a7169a3.md`）
