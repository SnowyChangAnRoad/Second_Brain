---
id: wiki_public_ff_firefly-tutorial-01-prepare_md_2be2cfd9
title: Firefly 博客搭建教程（一）：准备工作（编译）
source_type: wiki
source_path: firefly-tutorial-01-prepare.md
source_hash: sha256:232dd31c6ef37a1e4c65d441039802e32116a97b0216151c0f44efa842fc0d76
visibility: public
updated_at: '2026-11-07'
tags:
- 教程
- 博客
- 环境搭建
- Windows
status: active
supersedes: []
layer: wiki
summary: 这是一篇面向 Windows 用户的 Firefly 静态博客模板搭建教程第一篇，介绍准备工作：确认系统与网络条件、注册 GitHub 账号、安装
  Git、Node.js、pnpm 和 Trae，并逐条验证环境。文中说明项目要求 Node.js 22.23.0 或更高版本、pnpm 固定为 11.22.0，且
  Firefly 只允许用 pnpm 安装依赖。
entities:
- Firefly
- Windows
- GitHub
- Gitee
- Git
- Node.js
- pnpm
- Corepack
- Trae
- PowerShell
- npm
- yarn
- JavaScript
- Markdown
- Nginx
extra:
  m3:
    version: 1
    raw_doc_id: ff_firefly-tutorial-01-prepare_md_2be2cfd9
    fingerprint: sha256:4bd8e13e206e03d79aff2871e88409d8234f733987ca608cb8a44aabb381a605
    facts:
    - identity:
      - ff_firefly-tutorial-01-prepare_md_2be2cfd9
      - Firefly 博客搭建准备
      - Firefly 系列教程
      - 面向用户
      - Windows 用户
      - 整个 Firefly 系列教程面向 Windows 用户，不要求会前端或命令行。
      - null
      - null
      - 整个系列面向 **Windows 用户**，从零开始，不要求你会前端，也不要求你会命令行。
      fact:
        fact_id: fact_eff030f673381c803d15f63c9fdac2ded513dac76585e5e9fa4246f9cc5c1441
        topic: Firefly 博客搭建准备
        subject: Firefly 系列教程
        predicate: 面向用户
        object: Windows 用户
        statement: 整个 Firefly 系列教程面向 Windows 用户，不要求会前端或命令行。
        visibility: public
        source_doc_id: ff_firefly-tutorial-01-prepare_md_2be2cfd9
        evidence_quote: 整个系列面向 **Windows 用户**，从零开始，不要求你会前端，也不要求你会命令行。
        evidence_anchor: L8-L8
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:30:57+00:00'
        updated_at: '2026-12-29T08:30:57+00:00'
    - identity:
      - ff_firefly-tutorial-01-prepare_md_2be2cfd9
      - Firefly 博客搭建准备
      - Firefly 系列教程
      - 总篇数
      - 8 篇
      - Firefly 系列教程一共 8 篇，本篇是第 1 篇准备工作。
      - null
      - null
      - 全系列一共 8 篇：
      fact:
        fact_id: fact_6624d8bda6b49e79f3f1b009cee67e28433c8b05b437cc4c65c174bbba72168e
        topic: Firefly 博客搭建准备
        subject: Firefly 系列教程
        predicate: 总篇数
        object: 8 篇
        statement: Firefly 系列教程一共 8 篇，本篇是第 1 篇准备工作。
        visibility: public
        source_doc_id: ff_firefly-tutorial-01-prepare_md_2be2cfd9
        evidence_quote: 全系列一共 8 篇：
        evidence_anchor: L10-L10
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:30:57+00:00'
        updated_at: '2026-12-29T08:30:57+00:00'
    - identity:
      - ff_firefly-tutorial-01-prepare_md_2be2cfd9
      - Firefly 博客搭建准备
      - Firefly 系列教程第 5 篇与第 6 篇
      - 部署路线选择
      - 二选一
      - 第 5 篇和第 6 篇是两条部署路线，二选一即可。
      - null
      - null
      - 第 5 篇和第 6 篇是两条部署路线，**二选一即可**：想完全掌控服务器就选第 5 篇，想零成本先上线就选第 6 篇。
      fact:
        fact_id: fact_c33db63b524ac03f0909cb8f4bdd52009c96ec4aac0cb7c0ac47bccd7f3087a7
        topic: Firefly 博客搭建准备
        subject: Firefly 系列教程第 5 篇与第 6 篇
        predicate: 部署路线选择
        object: 二选一
        statement: 第 5 篇和第 6 篇是两条部署路线，二选一即可。
        visibility: public
        source_doc_id: ff_firefly-tutorial-01-prepare_md_2be2cfd9
        evidence_quote: 第 5 篇和第 6 篇是两条部署路线，**二选一即可**：想完全掌控服务器就选第 5 篇，想零成本先上线就选第 6
          篇。
        evidence_anchor: L21-L21
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:30:57+00:00'
        updated_at: '2026-12-29T08:30:57+00:00'
    - identity:
      - ff_firefly-tutorial-01-prepare_md_2be2cfd9
      - Firefly 博客搭建准备
      - Firefly
      - 类型
      - 静态博客模板
      - Firefly 是一个静态博客模板。
      - null
      - null
      - Firefly 是一个**静态博客模板**。
      fact:
        fact_id: fact_e31413f64365684cb2c424575858d62d500b955e9c4164b212e48cec2f2cff2d
        topic: Firefly 博客搭建准备
        subject: Firefly
        predicate: 类型
        object: 静态博客模板
        statement: Firefly 是一个静态博客模板。
        visibility: public
        source_doc_id: ff_firefly-tutorial-01-prepare_md_2be2cfd9
        evidence_quote: Firefly 是一个**静态博客模板**。
        evidence_anchor: L27-L27
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:30:57+00:00'
        updated_at: '2026-12-29T08:30:57+00:00'
    - identity:
      - ff_firefly-tutorial-01-prepare_md_2be2cfd9
      - Firefly 博客搭建准备
      - 本篇准备工作
      - 服务器与域名需求
      - 不需要
      - 本篇准备工作不需要买服务器、不需要买域名，也不需要会 JavaScript。
      - null
      - null
      - 本篇**不需要**买服务器、不需要买域名、不需要会 JavaScript。
      fact:
        fact_id: fact_7f679ed675d4d94cb5aaaad90bce015dcab3789a1a14b46ade8804ad42470b1b
        topic: Firefly 博客搭建准备
        subject: 本篇准备工作
        predicate: 服务器与域名需求
        object: 不需要
        statement: 本篇准备工作不需要买服务器、不需要买域名，也不需要会 JavaScript。
        visibility: public
        source_doc_id: ff_firefly-tutorial-01-prepare_md_2be2cfd9
        evidence_quote: 本篇**不需要**买服务器、不需要买域名、不需要会 JavaScript。
        evidence_anchor: L46-L46
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:30:57+00:00'
        updated_at: '2026-12-29T08:30:57+00:00'
    - identity:
      - ff_firefly-tutorial-01-prepare_md_2be2cfd9
      - Firefly 博客搭建准备
      - 项目目录
      - 路径建议
      - 路径简单、不含中文和空格
      - 建议把项目放在路径简单、不含中文和空格的目录，例如 D:\blog\firefly，但这不是必须。
      - null
      - null
      - 建议把项目放在一个**路径简单、不含中文和空格**的目录，例如 `D:\blog\firefly`。这不是必须，但可以避开极少数脚本对特殊路径的兼容问题。
      fact:
        fact_id: fact_9689ebffdeb8bc4ca49398e60175a405c4f56922d4bd594898b591348be031f6
        topic: Firefly 博客搭建准备
        subject: 项目目录
        predicate: 路径建议
        object: 路径简单、不含中文和空格
        statement: 建议把项目放在路径简单、不含中文和空格的目录，例如 D:\blog\firefly，但这不是必须。
        visibility: public
        source_doc_id: ff_firefly-tutorial-01-prepare_md_2be2cfd9
        evidence_quote: 建议把项目放在一个**路径简单、不含中文和空格**的目录，例如 `D:\blog\firefly`。这不是必须，但可以避开极少数脚本对特殊路径的兼容问题。
        evidence_anchor: L48-L48
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:30:57+00:00'
        updated_at: '2026-12-29T08:30:57+00:00'
    - identity:
      - ff_firefly-tutorial-01-prepare_md_2be2cfd9
      - Firefly 博客搭建准备
      - Gitee
      - 注册时机
      - 可以先不注册
      - Gitee 作为备选，现在可以先不注册，等服务器克隆 GitHub 仓库特别慢时再注册。
      - null
      - null
      - 现在**可以先不注册**，等真正遇到慢速问题再回来注册 <https://gitee.com> 即可。
      fact:
        fact_id: fact_1dd82673387ff2a889054d81af54fdf92dd7ad1dcd795f82eda5cfe97c07e793
        topic: Firefly 博客搭建准备
        subject: Gitee
        predicate: 注册时机
        object: 可以先不注册
        statement: Gitee 作为备选，现在可以先不注册，等服务器克隆 GitHub 仓库特别慢时再注册。
        visibility: public
        source_doc_id: ff_firefly-tutorial-01-prepare_md_2be2cfd9
        evidence_quote: 现在**可以先不注册**，等真正遇到慢速问题再回来注册 <https://gitee.com> 即可。
        evidence_anchor: L59-L59
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:30:57+00:00'
        updated_at: '2026-12-29T08:30:57+00:00'
    - identity:
      - ff_firefly-tutorial-01-prepare_md_2be2cfd9
      - Firefly 博客搭建准备
      - Firefly 项目
      - Node.js 版本要求
      - 22.23.0 或更高
      - Firefly 项目要求 Node.js 22.23.0 或更高版本。
      - null
      - null
      - 项目要求 **Node.js 22.23.0 或更高版本**。
      fact:
        fact_id: fact_a9b003750efaf15008ce2c950639709ec3552a8c52667499dc15f2aab153ea56
        topic: Firefly 博客搭建准备
        subject: Firefly 项目
        predicate: Node.js 版本要求
        object: 22.23.0 或更高
        statement: Firefly 项目要求 Node.js 22.23.0 或更高版本。
        visibility: public
        source_doc_id: ff_firefly-tutorial-01-prepare_md_2be2cfd9
        evidence_quote: 项目要求 **Node.js 22.23.0 或更高版本**。
        evidence_anchor: L80-L80
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:30:57+00:00'
        updated_at: '2026-12-29T08:30:57+00:00'
    - identity:
      - ff_firefly-tutorial-01-prepare_md_2be2cfd9
      - Firefly 博客搭建准备
      - Firefly 项目
      - 依赖安装工具
      - 仅 pnpm
      - Firefly 只允许用 pnpm 安装依赖，用 npm 或 yarn 会被预检查脚本拦下。
      - null
      - null
      - Firefly **只允许用 pnpm 安装依赖**，用 `npm` 或 `yarn` 会被项目的预检查脚本直接拦下。
      fact:
        fact_id: fact_b3053ef522453194dff6c59933349c97b3ac0b94bddd704f4beeeac80fb96d02
        topic: Firefly 博客搭建准备
        subject: Firefly 项目
        predicate: 依赖安装工具
        object: 仅 pnpm
        statement: Firefly 只允许用 pnpm 安装依赖，用 npm 或 yarn 会被预检查脚本拦下。
        visibility: public
        source_doc_id: ff_firefly-tutorial-01-prepare_md_2be2cfd9
        evidence_quote: Firefly **只允许用 pnpm 安装依赖**，用 `npm` 或 `yarn` 会被项目的预检查脚本直接拦下。
        evidence_anchor: L98-L98
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:30:57+00:00'
        updated_at: '2026-12-29T08:30:57+00:00'
    - identity:
      - ff_firefly-tutorial-01-prepare_md_2be2cfd9
      - Firefly 博客搭建准备
      - Firefly 项目
      - pnpm 固定版本
      - 11.22.0
      - Firefly 项目固定的 pnpm 版本为 11.22.0，与 package.json 中一致。
      - null
      - null
      - 预期输出 `11.22.0`。这个版本和项目 `package.json` 里固定的版本一致，能避免后面安装依赖时出现版本差异。
      fact:
        fact_id: fact_d3e5077cbf7fedac311b1e9830ab9e3cc7f391c09b1f60e07a4f2a0861b5409a
        topic: Firefly 博客搭建准备
        subject: Firefly 项目
        predicate: pnpm 固定版本
        object: 11.22.0
        statement: Firefly 项目固定的 pnpm 版本为 11.22.0，与 package.json 中一致。
        visibility: public
        source_doc_id: ff_firefly-tutorial-01-prepare_md_2be2cfd9
        evidence_quote: 预期输出 `11.22.0`。这个版本和项目 `package.json` 里固定的版本一致，能避免后面安装依赖时出现版本差异。
        evidence_anchor: L113-L113
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:30:57+00:00'
        updated_at: '2026-12-29T08:30:57+00:00'
    - identity:
      - ff_firefly-tutorial-01-prepare_md_2be2cfd9
      - Firefly 博客搭建准备
      - Trae
      - 用途
      - 集成 AI 助手的代码编辑器
      - Trae 是集成 AI 助手的代码编辑器，后续改配置、写文章、执行命令都在其中完成。
      - null
      - null
      - Trae 是集成 AI 助手的代码编辑器。本教程后面改配置、写文章、执行命令都在它里面完成。
      fact:
        fact_id: fact_c3df562f61ddb3661fab112adab667197bed92c5d4b0bbe5abfe53f69afdfbc5
        topic: Firefly 博客搭建准备
        subject: Trae
        predicate: 用途
        object: 集成 AI 助手的代码编辑器
        statement: Trae 是集成 AI 助手的代码编辑器，后续改配置、写文章、执行命令都在其中完成。
        visibility: public
        source_doc_id: ff_firefly-tutorial-01-prepare_md_2be2cfd9
        evidence_quote: Trae 是集成 AI 助手的代码编辑器。本教程后面改配置、写文章、执行命令都在它里面完成。
        evidence_anchor: L128-L128
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:30:57+00:00'
        updated_at: '2026-12-29T08:30:57+00:00'
    - identity:
      - ff_firefly-tutorial-01-prepare_md_2be2cfd9
      - Firefly 博客搭建准备
      - Trae
      - 默认终端
      - PowerShell
      - Trae 的 Terminal → New Terminal 默认打开 PowerShell。
      - null
      - null
      - 需要执行命令时，使用 Trae 顶部的 **Terminal → New Terminal** 打开终端。它默认就是 PowerShell，可以直接粘贴本教程的命令。
      fact:
        fact_id: fact_10a747df25cf31f9025b23793303ff3dc5b851f82d65a23c82d86f904931ebe9
        topic: Firefly 博客搭建准备
        subject: Trae
        predicate: 默认终端
        object: PowerShell
        statement: Trae 的 Terminal → New Terminal 默认打开 PowerShell。
        visibility: public
        source_doc_id: ff_firefly-tutorial-01-prepare_md_2be2cfd9
        evidence_quote: 需要执行命令时，使用 Trae 顶部的 **Terminal → New Terminal** 打开终端。它默认就是
          PowerShell，可以直接粘贴本教程的命令。
        evidence_anchor: L133-L133
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:30:57+00:00'
        updated_at: '2026-12-29T08:30:57+00:00'
    - identity:
      - ff_firefly-tutorial-01-prepare_md_2be2cfd9
      - Firefly 博客搭建准备
      - 环境验证
      - 完成条件
      - 四条命令全部通过
      - git、node、npm、pnpm 四条验证命令全部通过后，准备工作就完成了。
      - null
      - null
      - 四条全部通过，准备工作就完成了。
      fact:
        fact_id: fact_40bf1139550a8f33e7b7a7ec1ae2353f6a94ba1949b19779ffc22384c59247ce
        topic: Firefly 博客搭建准备
        subject: 环境验证
        predicate: 完成条件
        object: 四条命令全部通过
        statement: git、node、npm、pnpm 四条验证命令全部通过后，准备工作就完成了。
        visibility: public
        source_doc_id: ff_firefly-tutorial-01-prepare_md_2be2cfd9
        evidence_quote: 四条全部通过，准备工作就完成了。
        evidence_anchor: L155-L155
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:30:57+00:00'
        updated_at: '2026-12-29T08:30:57+00:00'
    - identity:
      - ff_firefly-tutorial-01-prepare_md_2be2cfd9
      - Firefly 博客搭建准备
      - PowerShell 执行策略
      - 推荐设置
      - RemoteSigned
      - 遇到终端提示禁止运行脚本时，可执行 Set-ExecutionPolicy -Scope CurrentUser RemoteSigned 并重开终端。
      - null
      - null
      - 终端提示"禁止运行脚本" | PowerShell 执行策略过严 | 执行 `Set-ExecutionPolicy -Scope CurrentUser
        RemoteSigned`，然后重开终端
      fact:
        fact_id: fact_c011735b4c49184f7498257e18a34a24097a73658ed8eb6b6c8c23b3cd2d77ec
        topic: Firefly 博客搭建准备
        subject: PowerShell 执行策略
        predicate: 推荐设置
        object: RemoteSigned
        statement: 遇到终端提示禁止运行脚本时，可执行 Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
          并重开终端。
        visibility: public
        source_doc_id: ff_firefly-tutorial-01-prepare_md_2be2cfd9
        evidence_quote: 终端提示"禁止运行脚本" | PowerShell 执行策略过严 | 执行 `Set-ExecutionPolicy
          -Scope CurrentUser RemoteSigned`，然后重开终端
        evidence_anchor: L165-L165
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:30:57+00:00'
        updated_at: '2026-12-29T08:30:57+00:00'
    reviews: []
---

## 摘要

这是一篇面向 Windows 用户的 Firefly 静态博客模板搭建教程第一篇，介绍准备工作：确认系统与网络条件、注册 GitHub 账号、安装 Git、Node.js、pnpm 和 Trae，并逐条验证环境。文中说明项目要求 Node.js 22.23.0 或更高版本、pnpm 固定为 11.22.0，且 Firefly 只允许用 pnpm 安装依赖。

## 主张

- 整个 Firefly 系列教程面向 Windows 用户，不要求会前端或命令行。（`fact_eff030f673381c803d15f63c9fdac2ded513dac76585e5e9fa4246f9cc5c1441`，`L8-L8`，现行）
- Firefly 系列教程一共 8 篇，本篇是第 1 篇准备工作。（`fact_6624d8bda6b49e79f3f1b009cee67e28433c8b05b437cc4c65c174bbba72168e`，`L10-L10`，现行）
- 第 5 篇和第 6 篇是两条部署路线，二选一即可。（`fact_c33db63b524ac03f0909cb8f4bdd52009c96ec4aac0cb7c0ac47bccd7f3087a7`，`L21-L21`，现行）
- Firefly 是一个静态博客模板。（`fact_e31413f64365684cb2c424575858d62d500b955e9c4164b212e48cec2f2cff2d`，`L27-L27`，现行）
- 本篇准备工作不需要买服务器、不需要买域名，也不需要会 JavaScript。（`fact_7f679ed675d4d94cb5aaaad90bce015dcab3789a1a14b46ade8804ad42470b1b`，`L46-L46`，现行）
- 建议把项目放在路径简单、不含中文和空格的目录，例如 D:\blog\firefly，但这不是必须。（`fact_9689ebffdeb8bc4ca49398e60175a405c4f56922d4bd594898b591348be031f6`，`L48-L48`，现行）
- Gitee 作为备选，现在可以先不注册，等服务器克隆 GitHub 仓库特别慢时再注册。（`fact_1dd82673387ff2a889054d81af54fdf92dd7ad1dcd795f82eda5cfe97c07e793`，`L59-L59`，现行）
- Firefly 项目要求 Node.js 22.23.0 或更高版本。（`fact_a9b003750efaf15008ce2c950639709ec3552a8c52667499dc15f2aab153ea56`，`L80-L80`，现行）
- Firefly 只允许用 pnpm 安装依赖，用 npm 或 yarn 会被预检查脚本拦下。（`fact_b3053ef522453194dff6c59933349c97b3ac0b94bddd704f4beeeac80fb96d02`，`L98-L98`，现行）
- Firefly 项目固定的 pnpm 版本为 11.22.0，与 package.json 中一致。（`fact_d3e5077cbf7fedac311b1e9830ab9e3cc7f391c09b1f60e07a4f2a0861b5409a`，`L113-L113`，现行）
- Trae 是集成 AI 助手的代码编辑器，后续改配置、写文章、执行命令都在其中完成。（`fact_c3df562f61ddb3661fab112adab667197bed92c5d4b0bbe5abfe53f69afdfbc5`，`L128-L128`，现行）
- Trae 的 Terminal → New Terminal 默认打开 PowerShell。（`fact_10a747df25cf31f9025b23793303ff3dc5b851f82d65a23c82d86f904931ebe9`，`L133-L133`，现行）
- git、node、npm、pnpm 四条验证命令全部通过后，准备工作就完成了。（`fact_40bf1139550a8f33e7b7a7ec1ae2353f6a94ba1949b19779ffc22384c59247ce`，`L155-L155`，现行）
- 遇到终端提示禁止运行脚本时，可执行 Set-ExecutionPolicy -Scope CurrentUser RemoteSigned 并重开终端。（`fact_c011735b4c49184f7498257e18a34a24097a73658ed8eb6b6c8c23b3cd2d77ec`，`L165-L165`，现行）

## 相关

（暂无已核实的双链）

## 来源

- 原始文档：`ff_firefly-tutorial-01-prepare_md_2be2cfd9`（`public/raw/firefly/ff_firefly-tutorial-01-prepare_md_2be2cfd9.md`）
