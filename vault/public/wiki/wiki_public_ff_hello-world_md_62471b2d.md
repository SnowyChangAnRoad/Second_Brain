---
id: wiki_public_ff_hello-world_md_62471b2d
title: 你好，世界（编译）
source_type: wiki
source_path: hello-world.md
source_hash: sha256:cc26ec1dc916e7687ea3949f2ab881e48acf2e1d9bf081ca09aab916e765e29e
visibility: public
updated_at: '2026-08-22'
tags:
- 博客
- 开始
status: active
supersedes: []
layer: wiki
summary: 这是一篇个人博客介绍，说明博客支持浏览文章、在 /chat 页面与大模型多轮对话及文章永久链接，并列出后端、数据库和大模型所用技术；发布新文章只需在
  posts/ 目录新增 .md 文件，无需重新部署。
entities:
- FastAPI
- Uvicorn
- SQLite
- DeepSeek
extra:
  m3:
    version: 1
    raw_doc_id: ff_hello-world_md_62471b2d
    fingerprint: sha256:e7a8a392143c309f6bee4fd32cc40c280fe97d53916813f34b1d8cf8afb5da4c
    facts:
    - identity:
      - ff_hello-world_md_62471b2d
      - 博客功能
      - 博客
      - 支持功能
      - 浏览文章列表与详情
      - 博客支持浏览文章列表与详情。
      - null
      - null
      - '- 浏览文章列表与详情'
      fact:
        fact_id: fact_024851753c2e7533178ec569f540ee75c9664e23fc1997d842315e404fd22359
        topic: 博客功能
        subject: 博客
        predicate: 支持功能
        object: 浏览文章列表与详情
        statement: 博客支持浏览文章列表与详情。
        visibility: public
        source_doc_id: ff_hello-world_md_62471b2d
        evidence_quote: '- 浏览文章列表与详情'
        evidence_anchor: L6-L6
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:36:05+00:00'
        updated_at: '2026-12-29T08:36:05+00:00'
    - identity:
      - ff_hello-world_md_62471b2d
      - 博客功能
      - 博客 /chat 页面
      - 支持功能
      - 与大模型多轮对话
      - 博客的 /chat 页面支持与大模型进行多轮对话，并具有流式打字机效果。
      - null
      - null
      - '- 在 `/chat` 页面与大模型进行多轮对话（流式打字机效果）'
      fact:
        fact_id: fact_9a3b85afdc284c2de1d9f736eebd452e182aaec6a48d092c42b6d5f221dca2b1
        topic: 博客功能
        subject: 博客 /chat 页面
        predicate: 支持功能
        object: 与大模型多轮对话
        statement: 博客的 /chat 页面支持与大模型进行多轮对话，并具有流式打字机效果。
        visibility: public
        source_doc_id: ff_hello-world_md_62471b2d
        evidence_quote: '- 在 `/chat` 页面与大模型进行多轮对话（流式打字机效果）'
        evidence_anchor: L7-L7
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:36:05+00:00'
        updated_at: '2026-12-29T08:36:05+00:00'
    - identity:
      - ff_hello-world_md_62471b2d
      - 博客功能
      - 博客文章
      - URL 特性
      - 永久链接
      - 博客文章具有永久链接，便于分享。
      - null
      - null
      - '- 文章 URL 永久链接，便于分享'
      fact:
        fact_id: fact_72bcc582a16496cb16ac7d699205f7e730f5bb7efd92849afa7a0eb144cd9705
        topic: 博客功能
        subject: 博客文章
        predicate: URL 特性
        object: 永久链接
        statement: 博客文章具有永久链接，便于分享。
        visibility: public
        source_doc_id: ff_hello-world_md_62471b2d
        evidence_quote: '- 文章 URL 永久链接，便于分享'
        evidence_anchor: L8-L8
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:36:05+00:00'
        updated_at: '2026-12-29T08:36:05+00:00'
    - identity:
      - ff_hello-world_md_62471b2d
      - 博客技术栈
      - 博客后端
      - 技术
      - FastAPI + Uvicorn
      - 博客后端使用 FastAPI 和 Uvicorn。
      - null
      - null
      - '| 后端 | FastAPI + Uvicorn |'
      fact:
        fact_id: fact_1db757f1cb456f39f619643c305e4ecce50a3114f6dbb15732bc3f260a2bc2a6
        topic: 博客技术栈
        subject: 博客后端
        predicate: 技术
        object: FastAPI + Uvicorn
        statement: 博客后端使用 FastAPI 和 Uvicorn。
        visibility: public
        source_doc_id: ff_hello-world_md_62471b2d
        evidence_quote: '| 后端 | FastAPI + Uvicorn |'
        evidence_anchor: L31-L31
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:36:05+00:00'
        updated_at: '2026-12-29T08:36:05+00:00'
    - identity:
      - ff_hello-world_md_62471b2d
      - 博客技术栈
      - 博客数据库
      - 技术
      - SQLite
      - 博客数据库使用 SQLite。
      - null
      - null
      - '| 数据库 | SQLite |'
      fact:
        fact_id: fact_ffa346a4e31be35d2bcf7c81b10685f68d7e8f1c1ec83175e18b44db26b7a7e5
        topic: 博客技术栈
        subject: 博客数据库
        predicate: 技术
        object: SQLite
        statement: 博客数据库使用 SQLite。
        visibility: public
        source_doc_id: ff_hello-world_md_62471b2d
        evidence_quote: '| 数据库 | SQLite |'
        evidence_anchor: L32-L32
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:36:05+00:00'
        updated_at: '2026-12-29T08:36:05+00:00'
    - identity:
      - ff_hello-world_md_62471b2d
      - 博客技术栈
      - 博客大模型
      - 技术
      - DeepSeek
      - 博客使用的大模型为 DeepSeek。
      - null
      - null
      - '| 大模型 | DeepSeek |'
      fact:
        fact_id: fact_694c0761cdf92f8601f17763a148f313f3e2c62f1628c686bb017513a5483860
        topic: 博客技术栈
        subject: 博客大模型
        predicate: 技术
        object: DeepSeek
        statement: 博客使用的大模型为 DeepSeek。
        visibility: public
        source_doc_id: ff_hello-world_md_62471b2d
        evidence_quote: '| 大模型 | DeepSeek |'
        evidence_anchor: L33-L33
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:36:05+00:00'
        updated_at: '2026-12-29T08:36:05+00:00'
    - identity:
      - ff_hello-world_md_62471b2d
      - 文章发布
      - 博客文章发布
      - 操作方式
      - 在 posts/ 目录新增 .md 文件
      - 发布新文章只需在 posts/ 目录新增 .md 文件，无需重新部署。
      - null
      - null
      - 要发布新文章，只需在 `posts/` 目录新增 `.md` 文件即可，无需重新部署。
      fact:
        fact_id: fact_33f9fe2ff302936fbfb2ccae94d2f8a1bbc2e5e858528f393971bd0fe3e62434
        topic: 文章发布
        subject: 博客文章发布
        predicate: 操作方式
        object: 在 posts/ 目录新增 .md 文件
        statement: 发布新文章只需在 posts/ 目录新增 .md 文件，无需重新部署。
        visibility: public
        source_doc_id: ff_hello-world_md_62471b2d
        evidence_quote: 要发布新文章，只需在 `posts/` 目录新增 `.md` 文件即可，无需重新部署。
        evidence_anchor: L37-L37
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:36:05+00:00'
        updated_at: '2026-12-29T08:36:05+00:00'
    reviews: []
---

## 摘要

这是一篇个人博客介绍，说明博客支持浏览文章、在 /chat 页面与大模型多轮对话及文章永久链接，并列出后端、数据库和大模型所用技术；发布新文章只需在 posts/ 目录新增 .md 文件，无需重新部署。

## 主张

- 博客支持浏览文章列表与详情。（`fact_024851753c2e7533178ec569f540ee75c9664e23fc1997d842315e404fd22359`，`L6-L6`，现行）
- 博客的 /chat 页面支持与大模型进行多轮对话，并具有流式打字机效果。（`fact_9a3b85afdc284c2de1d9f736eebd452e182aaec6a48d092c42b6d5f221dca2b1`，`L7-L7`，现行）
- 博客文章具有永久链接，便于分享。（`fact_72bcc582a16496cb16ac7d699205f7e730f5bb7efd92849afa7a0eb144cd9705`，`L8-L8`，现行）
- 博客后端使用 FastAPI 和 Uvicorn。（`fact_1db757f1cb456f39f619643c305e4ecce50a3114f6dbb15732bc3f260a2bc2a6`，`L31-L31`，现行）
- 博客数据库使用 SQLite。（`fact_ffa346a4e31be35d2bcf7c81b10685f68d7e8f1c1ec83175e18b44db26b7a7e5`，`L32-L32`，现行）
- 博客使用的大模型为 DeepSeek。（`fact_694c0761cdf92f8601f17763a148f313f3e2c62f1628c686bb017513a5483860`，`L33-L33`，现行）
- 发布新文章只需在 posts/ 目录新增 .md 文件，无需重新部署。（`fact_33f9fe2ff302936fbfb2ccae94d2f8a1bbc2e5e858528f393971bd0fe3e62434`，`L37-L37`，现行）

## 相关

（暂无已核实的双链）

## 来源

- 原始文档：`ff_hello-world_md_62471b2d`（`public/raw/firefly/ff_hello-world_md_62471b2d.md`）
