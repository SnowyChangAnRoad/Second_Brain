---
id: wiki_public_ff_context-engineering_md_f0493fc7
title: 上下文工程入门：往窗口里塞最有用的内容（编译）
source_type: wiki
source_path: context-engineering.md
source_hash: sha256:b2db8d5b830075d4ab3824c9038d273410cf71c1b04c745643a4227aba7c9645
visibility: public
updated_at: '2026-11-29'
tags:
- Agent
- 上下文
- Harness
status: active
supersedes: []
layer: wiki
summary: 文章介绍上下文工程的概念及其必要性，说明 context rot 会使长窗口中的信息召回能力下降，并讨论系统提示、工具、示例和消息历史等有效上下文的组成，以及预取与即时取、write/select/compress/isolate
  四类管理动作和过度使用的代价。
entities:
- Anthropic
- Chroma
- Transformer
- MCP
- RAG
- Agent
- Claude Code
- CLAUDE.md
- NOTES.md
extra:
  m3:
    version: 1
    raw_doc_id: ff_context-engineering_md_f0493fc7
    fingerprint: sha256:99cbc2c1bd31bc62c0f131cbb9e3a554375e2543b4a22acf30d122cd5f76ddff
    facts:
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 上下文工程
      - Anthropic
      - 定义
      - 策展并维护一组最优 token 的策略
      - Anthropic 将上下文工程定义为在推理过程中策展并维护一组最优 token 的策略，包含 prompt 之外所有可能落进窗口的信息。
      - null
      - null
      - 上下文工程指在推理过程中**策展并维护一组最优 token** 的策略，包含 prompt 之外所有可能落进窗口的信息——系统指令、工具定义、MCP、外部数据、消息历史。
      fact:
        fact_id: fact_db7770f39657a2e2fe0c4094c2d9493d9a570f2077085a1a8113f5422e83c314
        topic: 上下文工程
        subject: Anthropic
        predicate: 定义
        object: 策展并维护一组最优 token 的策略
        statement: Anthropic 将上下文工程定义为在推理过程中策展并维护一组最优 token 的策略，包含 prompt 之外所有可能落进窗口的信息。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: 上下文工程指在推理过程中**策展并维护一组最优 token** 的策略，包含 prompt 之外所有可能落进窗口的信息——系统指令、工具定义、MCP、外部数据、消息历史。
        evidence_anchor: L14-L14
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 上下文工程
      - context engineering
      - 频率
      - 迭代式，每轮都要决定
      - context engineering 的频率是迭代式，每轮都要决定。
      - null
      - null
      - '| 频率 | 一次性，写好就固定 | 迭代式，每轮都要决定 |'
      fact:
        fact_id: fact_6272bd49e18664379f240706af321318e8a16c49cd6bda85d1ef94ae01f9542d
        topic: 上下文工程
        subject: context engineering
        predicate: 频率
        object: 迭代式，每轮都要决定
        statement: context engineering 的频率是迭代式，每轮都要决定。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: '| 频率 | 一次性，写好就固定 | 迭代式，每轮都要决定 |'
        evidence_anchor: L18-L18
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 上下文工程
      - prompt engineering
      - 频率
      - 一次性，写好就固定
      - prompt engineering 的频率是一次性，写好就固定。
      - null
      - null
      - '| 频率 | 一次性，写好就固定 | 迭代式，每轮都要决定 |'
      fact:
        fact_id: fact_661ff085d232c96f8c7e9d4af6c5f0c1992e6fa61ea8b9596646a15b5ab92696
        topic: 上下文工程
        subject: prompt engineering
        predicate: 频率
        object: 一次性，写好就固定
        statement: prompt engineering 的频率是一次性，写好就固定。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: '| 频率 | 一次性，写好就固定 | 迭代式，每轮都要决定 |'
        evidence_anchor: L18-L18
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 上下文工程
      - prompt engineering
      - 范围
      - 主要是系统提示
      - prompt engineering 的范围主要是系统提示。
      - null
      - null
      - '| 范围 | 主要是系统提示 | 提示 + 工具 + 外部数据 + 历史 |'
      fact:
        fact_id: fact_6c349d4a96a72cdd89ced06c5066aa54544442b8955837c8aaacdcb7004a8f3b
        topic: 上下文工程
        subject: prompt engineering
        predicate: 范围
        object: 主要是系统提示
        statement: prompt engineering 的范围主要是系统提示。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: '| 范围 | 主要是系统提示 | 提示 + 工具 + 外部数据 + 历史 |'
        evidence_anchor: L19-L19
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 上下文工程
      - context engineering
      - 范围
      - 提示 + 工具 + 外部数据 + 历史
      - context engineering 的范围包括提示、工具、外部数据和历史。
      - null
      - null
      - '| 范围 | 主要是系统提示 | 提示 + 工具 + 外部数据 + 历史 |'
      fact:
        fact_id: fact_701d156e881ccd1932317e3c4353ef737feb53d0e478037a9df294295ff27254
        topic: 上下文工程
        subject: context engineering
        predicate: 范围
        object: 提示 + 工具 + 外部数据 + 历史
        statement: context engineering 的范围包括提示、工具、外部数据和历史。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: '| 范围 | 主要是系统提示 | 提示 + 工具 + 外部数据 + 历史 |'
        evidence_anchor: L19-L19
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 上下文工程
      - context engineering
      - 核心问题
      - 这一轮哪些 token 该在
      - context engineering 的核心问题是这一轮哪些 token 该在。
      - null
      - null
      - '| 核心问题 | 这句话怎么说 | 这一轮哪些 token 该在 |'
      fact:
        fact_id: fact_c97386bacaba0075e8f965e05f9237bac4537e733c1fed4a260d5066fbf3c948
        topic: 上下文工程
        subject: context engineering
        predicate: 核心问题
        object: 这一轮哪些 token 该在
        statement: context engineering 的核心问题是这一轮哪些 token 该在。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: '| 核心问题 | 这句话怎么说 | 这一轮哪些 token 该在 |'
        evidence_anchor: L20-L20
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 上下文工程
      - prompt engineering
      - 核心问题
      - 这句话怎么说
      - prompt engineering 的核心问题是这句话怎么说。
      - null
      - null
      - '| 核心问题 | 这句话怎么说 | 这一轮哪些 token 该在 |'
      fact:
        fact_id: fact_f4038d9ff220f1b7f72f0364027cac2e5e2a9d4d3487bb6f80bfb2aaa176cc91
        topic: 上下文工程
        subject: prompt engineering
        predicate: 核心问题
        object: 这句话怎么说
        statement: prompt engineering 的核心问题是这句话怎么说。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: '| 核心问题 | 这句话怎么说 | 这一轮哪些 token 该在 |'
        evidence_anchor: L20-L20
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 上下文工程
      - prompt engineering
      - 典型失败
      - 指令含糊
      - prompt engineering 的典型失败是指令含糊。
      - null
      - null
      - '| 典型失败 | 指令含糊 | 塞太满 / 该取没取 / 该丢没丢 |'
      fact:
        fact_id: fact_8bc2321c2dc9cfbd0f511bb05dbe23c7e99b187eab35515e79db82d13c21416d
        topic: 上下文工程
        subject: prompt engineering
        predicate: 典型失败
        object: 指令含糊
        statement: prompt engineering 的典型失败是指令含糊。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: '| 典型失败 | 指令含糊 | 塞太满 / 该取没取 / 该丢没丢 |'
        evidence_anchor: L21-L21
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 上下文工程
      - context engineering
      - 典型失败
      - 塞太满 / 该取没取 / 该丢没丢
      - context engineering 的典型失败包括塞太满、该取没取和该丢没丢。
      - null
      - null
      - '| 典型失败 | 指令含糊 | 塞太满 / 该取没取 / 该丢没丢 |'
      fact:
        fact_id: fact_b0c145026ddfa7e07aa76b645b19fe6507cfc5f4974a148d2290f672a67f03ea
        topic: 上下文工程
        subject: context engineering
        predicate: 典型失败
        object: 塞太满 / 该取没取 / 该丢没丢
        statement: context engineering 的典型失败包括塞太满、该取没取和该丢没丢。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: '| 典型失败 | 指令含糊 | 塞太满 / 该取没取 / 该丢没丢 |'
        evidence_anchor: L21-L21
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - context rot
      - Chroma 的大海捞针测试
      - 发现
      - token 越多，准确召回能力越差
      - Chroma 的大海捞针测试发现，窗口里 token 越多，模型准确召回其中信息的能力越差。
      - null
      - null
      - Chroma 的大海捞针测试发现：**窗口里 token 越多，模型准确召回其中信息的能力越差**。
      fact:
        fact_id: fact_075627aa7f4df4e3fb14864b05f538e5d8771014389d01743ce736926c7f1d43
        topic: context rot
        subject: Chroma 的大海捞针测试
        predicate: 发现
        object: token 越多，准确召回能力越差
        statement: Chroma 的大海捞针测试发现，窗口里 token 越多，模型准确召回其中信息的能力越差。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: Chroma 的大海捞针测试发现：**窗口里 token 越多，模型准确召回其中信息的能力越差**。
        evidence_anchor: L29-L29
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - context rot
      - 所有模型
      - 特性
      - 都有 context rot 特性
      - 所有模型都有窗口 token 越多、准确召回能力越差的特性，只是退化斜率不同。
      - null
      - null
      - 所有模型都有这个特性，只是退化斜率不同。
      fact:
        fact_id: fact_0ba833f8d860908d299577b1b776a0a9ba43ecdef082702fdb168d927a6e286e
        topic: context rot
        subject: 所有模型
        predicate: 特性
        object: 都有 context rot 特性
        statement: 所有模型都有窗口 token 越多、准确召回能力越差的特性，只是退化斜率不同。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: 所有模型都有这个特性，只是退化斜率不同。
        evidence_anchor: L29-L29
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - context rot
      - context rot
      - 退化形态
      - 渐变
      - context rot 的退化是渐变的，不是断崖；模型在长上下文下依然能干活，只是检索精度和长程推理下降。
      - null
      - null
      - 三者叠加是**渐变**，不是断崖：模型在长上下文下依然能干活，只是检索精度和长程推理下降。
      fact:
        fact_id: fact_ec1698afe55d367ce7f7bf377c8ddd6c8c89c2ef232e3bc2a4224a59105ee8dc
        topic: context rot
        subject: context rot
        predicate: 退化形态
        object: 渐变
        statement: context rot 的退化是渐变的，不是断崖；模型在长上下文下依然能干活，只是检索精度和长程推理下降。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: 三者叠加是**渐变**，不是断崖：模型在长上下文下依然能干活，只是检索精度和长程推理下降。
        evidence_anchor: L37-L37
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 有效上下文
      - 有效上下文
      - 原则
      - 找到最小的、高信号的 token 集合
      - 有效上下文的原则是找到最小的、高信号的 token 集合。
      - null
      - null
      - 原则是：**找到最小的、高信号的 token 集合**。
      fact:
        fact_id: fact_160025c14a721e66a8cc5a325e5c36a082e8d0548b53b217f5dcf0083403e44d
        topic: 有效上下文
        subject: 有效上下文
        predicate: 原则
        object: 找到最小的、高信号的 token 集合
        statement: 有效上下文的原则是找到最小的、高信号的 token 集合。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: 原则是：**找到最小的、高信号的 token 集合**。
        evidence_anchor: L43-L43
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 系统提示
      - 系统提示
      - 推荐组织方式
      - 分节组织
      - 系统提示推荐分节组织，包括背景、指令、工具指引和输出格式，并用 XML 标签或 Markdown 标题划清边界。
      - null
      - null
      - 推荐分节组织（背景、指令、工具指引、输出格式），用 XML 标签或 Markdown 标题划清边界。
      fact:
        fact_id: fact_0a3e666e76cfbdd29f032ab55d19edd155b053ed954a9da1dc7d8332af334928
        topic: 系统提示
        subject: 系统提示
        predicate: 推荐组织方式
        object: 分节组织
        statement: 系统提示推荐分节组织，包括背景、指令、工具指引和输出格式，并用 XML 标签或 Markdown 标题划清边界。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: 推荐分节组织（背景、指令、工具指引、输出格式），用 XML 标签或 Markdown 标题划清边界。
        evidence_anchor: L45-L45
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 工具
      - 工具
      - 常见失败
      - 工具集臃肿
      - 工具最常见的失败是工具集臃肿，表现为功能重叠、边界模糊。
      - null
      - null
      - 最常见的失败是**工具集臃肿**——功能重叠、边界模糊。
      fact:
        fact_id: fact_17fcd7bd81c5f30b91bfd5e186163c3fa3f88c861949ed74614042301b40ec14
        topic: 工具
        subject: 工具
        predicate: 常见失败
        object: 工具集臃肿
        statement: 工具最常见的失败是工具集臃肿，表现为功能重叠、边界模糊。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: 最常见的失败是**工具集臃肿**——功能重叠、边界模糊。
        evidence_anchor: L47-L47
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 示例
      - 示例（few-shot）
      - 实践
      - 最佳实践
      - 示例（few-shot）依然是最佳实践，但应少而精，不要塞一堆边界情况。
      - null
      - null
      - '**示例**（few-shot）依然是最佳实践，但别往提示里塞一堆边界情况。少而精的典型样例更有效'
      fact:
        fact_id: fact_035b07f799b6530d7111240544f29f71570c13f703dc6f5902296bb7cb0d4ed4
        topic: 示例
        subject: 示例（few-shot）
        predicate: 实践
        object: 最佳实践
        statement: 示例（few-shot）依然是最佳实践，但应少而精，不要塞一堆边界情况。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: '**示例**（few-shot）依然是最佳实践，但别往提示里塞一堆边界情况。少而精的典型样例更有效'
        evidence_anchor: L49-L49
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 消息历史
      - 消息历史
      - 管理要求
      - 必须周期性精炼
      - 消息历史只增不减，必须周期性精炼。
      - null
      - null
      - '**消息历史**是循环里最容易失控的部分：只增不减，最后把真正重要的东西淹掉，必须周期性精炼。'
      fact:
        fact_id: fact_3dda2938889126a3be7ff049c0b5f48c6d8685a095644f261cd406a7046a5046
        topic: 消息历史
        subject: 消息历史
        predicate: 管理要求
        object: 必须周期性精炼
        statement: 消息历史只增不减，必须周期性精炼。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: '**消息历史**是循环里最容易失控的部分：只增不减，最后把真正重要的东西淹掉，必须周期性精炼。'
        evidence_anchor: L51-L51
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 上下文来源
      - 传统 RAG
      - 取用方式
      - 预取
      - 传统 RAG 采用预取方式，在推理前用向量检索把片段捞出来塞进窗口。
      - null
      - null
      - 传统 RAG 是**预取**：推理前用向量检索把片段捞出来塞进窗口。
      fact:
        fact_id: fact_0928b0d0085036d8921d2a6618044b93d87ba9af1b46b17c8eebc2abe3411252
        topic: 上下文来源
        subject: 传统 RAG
        predicate: 取用方式
        object: 预取
        statement: 传统 RAG 采用预取方式，在推理前用向量检索把片段捞出来塞进窗口。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: 传统 RAG 是**预取**：推理前用向量检索把片段捞出来塞进窗口。
        evidence_anchor: L57-L57
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 上下文来源
      - 即时取（just in time）
      - 窗口内容
      - 轻量标识符
      - 即时取方式在窗口里只放轻量标识符，如文件路径、存好的查询和网页链接，真正需要时再用工具加载。
      - null
      - null
      - 另一种是**即时取**（just in time）：窗口里只放轻量标识符——文件路径、存好的查询、网页链接——真正需要时再用工具加载。
      fact:
        fact_id: fact_53fad0bb8d925487b7b4111b32f88e3f62f7e47afbb3bcc6e6544ac81e3a6fa3
        topic: 上下文来源
        subject: 即时取（just in time）
        predicate: 窗口内容
        object: 轻量标识符
        statement: 即时取方式在窗口里只放轻量标识符，如文件路径、存好的查询和网页链接，真正需要时再用工具加载。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: 另一种是**即时取**（just in time）：窗口里只放轻量标识符——文件路径、存好的查询、网页链接——真正需要时再用工具加载。
        evidence_anchor: L59-L59
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 上下文来源
      - 即时取
      - 代价
      - 运行时探索比预取慢
      - 即时取的代价是运行时探索比预取慢，而且需要认真设计工具和启发式。
      - null
      - null
      - 代价是：**运行时探索比预取慢**，而且需要有人认真设计工具和启发式。
      fact:
        fact_id: fact_14e55ec572e105480174ba39fc737f24ca8e2ea0c1b317af48e96f5a3d23a94d
        topic: 上下文来源
        subject: 即时取
        predicate: 代价
        object: 运行时探索比预取慢
        statement: 即时取的代价是运行时探索比预取慢，而且需要认真设计工具和启发式。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: 代价是：**运行时探索比预取慢**，而且需要有人认真设计工具和启发式。
        evidence_anchor: L65-L65
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 上下文来源
      - 混合策略
      - 做法
      - 稳定内容预载，动态内容即时取
      - 实践中常见混合策略：稳定内容预载，动态内容即时取。
      - null
      - null
      - 所以实践中常见**混合策略**：稳定内容预载，动态内容即时取
      fact:
        fact_id: fact_3d414b1d2d1b5a47cb9bc7ad69fba72327a6a71175d6a84b9642ab8f73a5cd6b
        topic: 上下文来源
        subject: 混合策略
        predicate: 做法
        object: 稳定内容预载，动态内容即时取
        statement: 实践中常见混合策略：稳定内容预载，动态内容即时取。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: 所以实践中常见**混合策略**：稳定内容预载，动态内容即时取
        evidence_anchor: L65-L65
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 上下文管理动作
      - 上下文管理动作
      - 分类
      - write / select / compress / isolate
      - 业界将上下文管理动作归纳为 write、select、compress、isolate 四类。
      - null
      - null
      - 业界将上下文管理动作归纳成四类：write / select / compress / isolate。
      fact:
        fact_id: fact_00dd160fd11671869e5dc0fe7e97bfccab2d095591e3a39b01aef9d2f7c2d9b2
        topic: 上下文管理动作
        subject: 上下文管理动作
        predicate: 分类
        object: write / select / compress / isolate
        statement: 业界将上下文管理动作归纳为 write、select、compress、isolate 四类。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: 业界将上下文管理动作归纳成四类：write / select / compress / isolate。
        evidence_anchor: L71-L71
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 结构化笔记
      - 结构化笔记（structured note-taking）
      - 作用
      - 唯一能跨会话活下来的手段
      - 结构化笔记把状态写到窗口之外，是唯一能跨会话活下来的手段，代价是笔记膨胀、容易和真实状态不同步。
      - null
      - null
      - '**结构化笔记（structured note-taking）**：把状态写到**窗口之外**（`NOTES.md`、待办清单），需要时读回。这是唯一能跨会话活下来的手段，代价是笔记膨胀、容易和真实状态不同步。'
      fact:
        fact_id: fact_240d9343329cfcafa5734d21cdc9c16ffbe5a08b70f71065c134adbbbc750311
        topic: 结构化笔记
        subject: 结构化笔记（structured note-taking）
        predicate: 作用
        object: 唯一能跨会话活下来的手段
        statement: 结构化笔记把状态写到窗口之外，是唯一能跨会话活下来的手段，代价是笔记膨胀、容易和真实状态不同步。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: '**结构化笔记（structured note-taking）**：把状态写到**窗口之外**（`NOTES.md`、待办清单），需要时读回。这是唯一能跨会话活下来的手段，代价是笔记膨胀、容易和真实状态不同步。'
        evidence_anchor: L80-L80
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 压缩
      - 压缩（compaction）
      - 做法
      - 用摘要重开一个新窗口
      - 压缩在临近窗口上限时把历史交给模型总结，用摘要重开一个新窗口继续。
      - null
      - null
      - '**压缩（compaction）**：临近窗口上限时，把历史交给模型总结，**用摘要重开一个新窗口**继续。'
      fact:
        fact_id: fact_343c63be9d148004f5641bded2c4388f234ce05852c1d5be7ac49cb513056722
        topic: 压缩
        subject: 压缩（compaction）
        predicate: 做法
        object: 用摘要重开一个新窗口
        statement: 压缩在临近窗口上限时把历史交给模型总结，用摘要重开一个新窗口继续。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: '**压缩（compaction）**：临近窗口上限时，把历史交给模型总结，**用摘要重开一个新窗口**继续。'
        evidence_anchor: L82-L82
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 压缩
      - Claude Code
      - 压缩保留内容
      - 架构决策、未解 bug、实现细节
      - Claude Code 压缩时保留架构决策、未解 bug 和实现细节，丢掉冗余的工具输出，再附带最近访问的 5 个文件。
      - null
      - null
      - Claude Code 保留架构决策、未解 bug、实现细节，丢掉冗余的工具输出，再附带最近访问的 5 个文件。
      fact:
        fact_id: fact_4e776ecdfe0760a88de455cb8f167d38d151ee6fd042f6f7895d893b7d44d226
        topic: 压缩
        subject: Claude Code
        predicate: 压缩保留内容
        object: 架构决策、未解 bug、实现细节
        statement: Claude Code 压缩时保留架构决策、未解 bug 和实现细节，丢掉冗余的工具输出，再附带最近访问的 5 个文件。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: Claude Code 保留架构决策、未解 bug、实现细节，丢掉冗余的工具输出，再附带最近访问的 5 个文件。
        evidence_anchor: L82-L82
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 子代理
      - 子代理（sub-agent）
      - 做法
      - 在独立窗口里跑脏活
      - 子代理在独立窗口里跑脏活，只把 1–2k token 的摘要交回主循环，使主窗口保持干净。
      - null
      - null
      - '**子代理（sub-agent）**：让子代理在**独立窗口**里跑脏活（如大范围搜索），只把 1–2k token 的摘要交回主循环，主窗口因此保持干净。'
      fact:
        fact_id: fact_0a20be03fd31f2a9e277d35e451afaafac0398327da376b35ad5bc20e9dda699
        topic: 子代理
        subject: 子代理（sub-agent）
        predicate: 做法
        object: 在独立窗口里跑脏活
        statement: 子代理在独立窗口里跑脏活，只把 1–2k token 的摘要交回主循环，使主窗口保持干净。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: '**子代理（sub-agent）**：让子代理在**独立窗口**里跑脏活（如大范围搜索），只把 1–2k token
          的摘要交回主循环，主窗口因此保持干净。'
        evidence_anchor: L84-L84
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 子代理
      - 子代理
      - 代价
      - 延迟和成本双涨
      - 子代理的代价是每次都要重建上下文，延迟和成本双涨。
      - null
      - null
      - 代价是每次都要重建上下文，延迟和成本双涨。
      fact:
        fact_id: fact_486a7f4fdf0e43b4d64ce0e87b758065c4c16a9731c48033c41e9aa9b8fd9e92
        topic: 子代理
        subject: 子代理
        predicate: 代价
        object: 延迟和成本双涨
        statement: 子代理的代价是每次都要重建上下文，延迟和成本双涨。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: 代价是每次都要重建上下文，延迟和成本双涨。
        evidence_anchor: L84-L84
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 上下文管理动作
      - write 过头
      - 后果
      - 笔记膨胀、与真实状态不同步
      - write 过头会导致笔记膨胀、与真实状态不同步，越信笔记错得越久。
      - null
      - null
      - '- **write 过头**：笔记膨胀、与真实状态不同步，你越信笔记，错得越久（变旧）。'
      fact:
        fact_id: fact_1d711cb328eb111e17364bb41788e8abb3d37a3be6764ae49516448a17cb5b2b
        topic: 上下文管理动作
        subject: write 过头
        predicate: 后果
        object: 笔记膨胀、与真实状态不同步
        statement: write 过头会导致笔记膨胀、与真实状态不同步，越信笔记错得越久。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: '- **write 过头**：笔记膨胀、与真实状态不同步，你越信笔记，错得越久（变旧）。'
        evidence_anchor: L90-L90
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 上下文管理动作
      - select 过头
      - 后果
      - 延迟上升
      - select 过头会导致每轮重新检索、延迟上升，检索不准还会把噪声带进来。
      - null
      - null
      - '- **select 过头**：每轮重新检索，延迟上升；检索不准还会把噪声带进来（变慢）。'
      fact:
        fact_id: fact_d46c7f01db48c03fa03d4a36f8ec95cd477ff27f150240a142bba7562235428b
        topic: 上下文管理动作
        subject: select 过头
        predicate: 后果
        object: 延迟上升
        statement: select 过头会导致每轮重新检索、延迟上升，检索不准还会把噪声带进来。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: '- **select 过头**：每轮重新检索，延迟上升；检索不准还会把噪声带进来（变慢）。'
        evidence_anchor: L91-L91
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 上下文管理动作
      - compress 过头
      - 后果
      - 丢信息
      - compress 过头会把后续才需要的证据细节不可逆压掉，导致丢信息。
      - null
      - null
      - '- **compress 过头**：把后续才需要的证据细节不可逆压掉，摘要读着通顺，论证塌了（丢信息）。'
      fact:
        fact_id: fact_7bd2025a768d46e50cb2f5b342c17f217e945a5bf08056186d0491b15e3f15bb
        topic: 上下文管理动作
        subject: compress 过头
        predicate: 后果
        object: 丢信息
        statement: compress 过头会把后续才需要的证据细节不可逆压掉，导致丢信息。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: '- **compress 过头**：把后续才需要的证据细节不可逆压掉，摘要读着通顺，论证塌了（丢信息）。'
        evidence_anchor: L92-L92
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 上下文管理动作
      - isolate 过头
      - 后果
      - 变贵
      - isolate 过头会导致子代理每次重建上下文，延迟与成本双涨，摘要还丢细节。
      - null
      - null
      - '- **isolate 过头**：子代理每次重建上下文，延迟与成本双涨，摘要还丢细节（变贵）。'
      fact:
        fact_id: fact_6324b00b29bc781b88bbce8424ea37a6add9b372b20d65930a197f8859972453
        topic: 上下文管理动作
        subject: isolate 过头
        predicate: 后果
        object: 变贵
        statement: isolate 过头会导致子代理每次重建上下文，延迟与成本双涨，摘要还丢细节。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: '- **isolate 过头**：子代理每次重建上下文，延迟与成本双涨，摘要还丢细节（变贵）。'
        evidence_anchor: L93-L93
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    - identity:
      - ff_context-engineering_md_f0493fc7
      - 上下文工程
      - 上下文工程
      - 目标
      - 给最高信息密度的内容
      - 上下文是有限资源，边际收益递减；上下文工程的目标不是给得多，而是给最高信息密度的内容。
      - null
      - null
      - '**上下文是有限资源，边际收益递减；上下文工程的目标不是给得多，而是给最高信息密度的内容。**'
      fact:
        fact_id: fact_7692c79c655fc1467fd4b0f4b366d0eee66feafbace8ba62785512a3a6da5c2c
        topic: 上下文工程
        subject: 上下文工程
        predicate: 目标
        object: 给最高信息密度的内容
        statement: 上下文是有限资源，边际收益递减；上下文工程的目标不是给得多，而是给最高信息密度的内容。
        visibility: public
        source_doc_id: ff_context-engineering_md_f0493fc7
        evidence_quote: '**上下文是有限资源，边际收益递减；上下文工程的目标不是给得多，而是给最高信息密度的内容。**'
        evidence_anchor: L105-L105
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:28:32+00:00'
        updated_at: '2026-12-29T08:28:32+00:00'
    reviews: []
---

## 摘要

文章介绍上下文工程的概念及其必要性，说明 context rot 会使长窗口中的信息召回能力下降，并讨论系统提示、工具、示例和消息历史等有效上下文的组成，以及预取与即时取、write/select/compress/isolate 四类管理动作和过度使用的代价。

## 主张

- Anthropic 将上下文工程定义为在推理过程中策展并维护一组最优 token 的策略，包含 prompt 之外所有可能落进窗口的信息。（`fact_db7770f39657a2e2fe0c4094c2d9493d9a570f2077085a1a8113f5422e83c314`，`L14-L14`，现行）
- context engineering 的频率是迭代式，每轮都要决定。（`fact_6272bd49e18664379f240706af321318e8a16c49cd6bda85d1ef94ae01f9542d`，`L18-L18`，现行）
- prompt engineering 的频率是一次性，写好就固定。（`fact_661ff085d232c96f8c7e9d4af6c5f0c1992e6fa61ea8b9596646a15b5ab92696`，`L18-L18`，现行）
- prompt engineering 的范围主要是系统提示。（`fact_6c349d4a96a72cdd89ced06c5066aa54544442b8955837c8aaacdcb7004a8f3b`，`L19-L19`，现行）
- context engineering 的范围包括提示、工具、外部数据和历史。（`fact_701d156e881ccd1932317e3c4353ef737feb53d0e478037a9df294295ff27254`，`L19-L19`，现行）
- context engineering 的核心问题是这一轮哪些 token 该在。（`fact_c97386bacaba0075e8f965e05f9237bac4537e733c1fed4a260d5066fbf3c948`，`L20-L20`，现行）
- prompt engineering 的核心问题是这句话怎么说。（`fact_f4038d9ff220f1b7f72f0364027cac2e5e2a9d4d3487bb6f80bfb2aaa176cc91`，`L20-L20`，现行）
- prompt engineering 的典型失败是指令含糊。（`fact_8bc2321c2dc9cfbd0f511bb05dbe23c7e99b187eab35515e79db82d13c21416d`，`L21-L21`，现行）
- context engineering 的典型失败包括塞太满、该取没取和该丢没丢。（`fact_b0c145026ddfa7e07aa76b645b19fe6507cfc5f4974a148d2290f672a67f03ea`，`L21-L21`，现行）
- Chroma 的大海捞针测试发现，窗口里 token 越多，模型准确召回其中信息的能力越差。（`fact_075627aa7f4df4e3fb14864b05f538e5d8771014389d01743ce736926c7f1d43`，`L29-L29`，现行）
- 所有模型都有窗口 token 越多、准确召回能力越差的特性，只是退化斜率不同。（`fact_0ba833f8d860908d299577b1b776a0a9ba43ecdef082702fdb168d927a6e286e`，`L29-L29`，现行）
- context rot 的退化是渐变的，不是断崖；模型在长上下文下依然能干活，只是检索精度和长程推理下降。（`fact_ec1698afe55d367ce7f7bf377c8ddd6c8c89c2ef232e3bc2a4224a59105ee8dc`，`L37-L37`，现行）
- 有效上下文的原则是找到最小的、高信号的 token 集合。（`fact_160025c14a721e66a8cc5a325e5c36a082e8d0548b53b217f5dcf0083403e44d`，`L43-L43`，现行）
- 系统提示推荐分节组织，包括背景、指令、工具指引和输出格式，并用 XML 标签或 Markdown 标题划清边界。（`fact_0a3e666e76cfbdd29f032ab55d19edd155b053ed954a9da1dc7d8332af334928`，`L45-L45`，现行）
- 工具最常见的失败是工具集臃肿，表现为功能重叠、边界模糊。（`fact_17fcd7bd81c5f30b91bfd5e186163c3fa3f88c861949ed74614042301b40ec14`，`L47-L47`，现行）
- 示例（few-shot）依然是最佳实践，但应少而精，不要塞一堆边界情况。（`fact_035b07f799b6530d7111240544f29f71570c13f703dc6f5902296bb7cb0d4ed4`，`L49-L49`，现行）
- 消息历史只增不减，必须周期性精炼。（`fact_3dda2938889126a3be7ff049c0b5f48c6d8685a095644f261cd406a7046a5046`，`L51-L51`，现行）
- 传统 RAG 采用预取方式，在推理前用向量检索把片段捞出来塞进窗口。（`fact_0928b0d0085036d8921d2a6618044b93d87ba9af1b46b17c8eebc2abe3411252`，`L57-L57`，现行）
- 即时取方式在窗口里只放轻量标识符，如文件路径、存好的查询和网页链接，真正需要时再用工具加载。（`fact_53fad0bb8d925487b7b4111b32f88e3f62f7e47afbb3bcc6e6544ac81e3a6fa3`，`L59-L59`，现行）
- 即时取的代价是运行时探索比预取慢，而且需要认真设计工具和启发式。（`fact_14e55ec572e105480174ba39fc737f24ca8e2ea0c1b317af48e96f5a3d23a94d`，`L65-L65`，现行）
- 实践中常见混合策略：稳定内容预载，动态内容即时取。（`fact_3d414b1d2d1b5a47cb9bc7ad69fba72327a6a71175d6a84b9642ab8f73a5cd6b`，`L65-L65`，现行）
- 业界将上下文管理动作归纳为 write、select、compress、isolate 四类。（`fact_00dd160fd11671869e5dc0fe7e97bfccab2d095591e3a39b01aef9d2f7c2d9b2`，`L71-L71`，现行）
- 结构化笔记把状态写到窗口之外，是唯一能跨会话活下来的手段，代价是笔记膨胀、容易和真实状态不同步。（`fact_240d9343329cfcafa5734d21cdc9c16ffbe5a08b70f71065c134adbbbc750311`，`L80-L80`，现行）
- 压缩在临近窗口上限时把历史交给模型总结，用摘要重开一个新窗口继续。（`fact_343c63be9d148004f5641bded2c4388f234ce05852c1d5be7ac49cb513056722`，`L82-L82`，现行）
- Claude Code 压缩时保留架构决策、未解 bug 和实现细节，丢掉冗余的工具输出，再附带最近访问的 5 个文件。（`fact_4e776ecdfe0760a88de455cb8f167d38d151ee6fd042f6f7895d893b7d44d226`，`L82-L82`，现行）
- 子代理在独立窗口里跑脏活，只把 1–2k token 的摘要交回主循环，使主窗口保持干净。（`fact_0a20be03fd31f2a9e277d35e451afaafac0398327da376b35ad5bc20e9dda699`，`L84-L84`，现行）
- 子代理的代价是每次都要重建上下文，延迟和成本双涨。（`fact_486a7f4fdf0e43b4d64ce0e87b758065c4c16a9731c48033c41e9aa9b8fd9e92`，`L84-L84`，现行）
- write 过头会导致笔记膨胀、与真实状态不同步，越信笔记错得越久。（`fact_1d711cb328eb111e17364bb41788e8abb3d37a3be6764ae49516448a17cb5b2b`，`L90-L90`，现行）
- select 过头会导致每轮重新检索、延迟上升，检索不准还会把噪声带进来。（`fact_d46c7f01db48c03fa03d4a36f8ec95cd477ff27f150240a142bba7562235428b`，`L91-L91`，现行）
- compress 过头会把后续才需要的证据细节不可逆压掉，导致丢信息。（`fact_7bd2025a768d46e50cb2f5b342c17f217e945a5bf08056186d0491b15e3f15bb`，`L92-L92`，现行）
- isolate 过头会导致子代理每次重建上下文，延迟与成本双涨，摘要还丢细节。（`fact_6324b00b29bc781b88bbce8424ea37a6add9b372b20d65930a197f8859972453`，`L93-L93`，现行）
- 上下文是有限资源，边际收益递减；上下文工程的目标不是给得多，而是给最高信息密度的内容。（`fact_7692c79c655fc1467fd4b0f4b366d0eee66feafbace8ba62785512a3a6da5c2c`，`L105-L105`，现行）

## 相关

（暂无已核实的双链）

## 来源

- 原始文档：`ff_context-engineering_md_f0493fc7`（`public/raw/firefly/ff_context-engineering_md_f0493fc7.md`）
