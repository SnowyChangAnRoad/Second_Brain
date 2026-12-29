---
id: wiki_public_ff_from-chatgpt-to-agent_md_fdaf6f9b
title: 从“会说话”到“能干活”—— Agent 是什么（编译）
source_type: wiki
source_path: from-ChatGPT-to-Agent.md
source_hash: sha256:d57c0634339844dab1ee8ee38a3b727b490a35c3951e58e99f3a50dbe85eddee
visibility: public
updated_at: '2026-12-07'
tags:
- Agent
- LLM
- ReAct
- 工具调用
status: active
supersedes: []
layer: wiki
summary: 文章从大模型只能输出文字、无法直接执行任务出发，说明 Agent 是能自主感知环境、调用工具、循环推理并完成复杂目标的系统，并拆解其 LLM、工具、记忆、规划与循环控制等模块，比较
  ReAct 与 Plan-and-Execute，介绍工具调用训练、评测与安全风险，最后给出判断任务是否适合做成 Agent 的标准。
entities:
- ChatGPT
- Agent
- LLM
- RPA
- AI Agent
- Agentic AI
- RAG
- CoT
- ToT
- Reflexion
- ReAct
- Plan-and-Execute
- MCP
- Model Context Protocol
- SFT
- RLHF
- DPO
extra:
  m3:
    version: 1
    raw_doc_id: ff_from-chatgpt-to-agent_md_fdaf6f9b
    fingerprint: sha256:d3af606be0574b2a7ef77a800b863b8800a28c9f10f52d17803c4af9f9dce8fe
    facts:
    - identity:
      - ff_from-chatgpt-to-agent_md_fdaf6f9b
      - Agent
      - Agent
      - 定义
      - 自主感知环境、调用工具、循环推理并完成复杂目标的系统
      - Agent 是能够自主感知环境、调用工具、循环推理并完成复杂目标的系统。
      - null
      - null
      - '**Agent 是能够自主感知环境、调用工具、循环推理并完成复杂目标的系统。**'
      fact:
        fact_id: fact_f8f0a184287445168e2ed154ede01660b9046798adfdc83e8573ca1426b60fd2
        topic: Agent
        subject: Agent
        predicate: 定义
        object: 自主感知环境、调用工具、循环推理并完成复杂目标的系统
        statement: Agent 是能够自主感知环境、调用工具、循环推理并完成复杂目标的系统。
        visibility: public
        source_doc_id: ff_from-chatgpt-to-agent_md_fdaf6f9b
        evidence_quote: '**Agent 是能够自主感知环境、调用工具、循环推理并完成复杂目标的系统。**'
        evidence_anchor: L28-L28
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:38+00:00'
        updated_at: '2026-12-29T08:35:38+00:00'
    - identity:
      - ff_from-chatgpt-to-agent_md_fdaf6f9b
      - Agent
      - Agent
      - 组成公式
      - LLM + tool I/O + memory + control loop
      - Agent 可拆成 LLM、工具 I/O、记忆和控制循环四部分。
      - null
      - null
      - Agent = LLM + tool I/O + memory + control loop
      fact:
        fact_id: fact_5d31fb25e1e1363b3db6be07d5d49a2f019c4cb12d3b872105cab0c46e8b986e
        topic: Agent
        subject: Agent
        predicate: 组成公式
        object: LLM + tool I/O + memory + control loop
        statement: Agent 可拆成 LLM、工具 I/O、记忆和控制循环四部分。
        visibility: public
        source_doc_id: ff_from-chatgpt-to-agent_md_fdaf6f9b
        evidence_quote: Agent = LLM + tool I/O + memory + control loop
        evidence_anchor: L30-L30
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.97
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:38+00:00'
        updated_at: '2026-12-29T08:35:38+00:00'
    - identity:
      - ff_from-chatgpt-to-agent_md_fdaf6f9b
      - Agent
      - 固定工作流
      - 步数决定者
      - 开发者
      - 固定工作流的步骤由开发者预先写死。
      - null
      - null
      - '| 固定工作流 | 开发者（流程图写死） | 只能走预设分支         | 指令     | 搭好的自动化流程、RPA  |'
      fact:
        fact_id: fact_80f4c0df17b01ffa7bc1fbd52dd69620c0419df2a34c988fe9f42b49c8176981
        topic: Agent
        subject: 固定工作流
        predicate: 步数决定者
        object: 开发者
        statement: 固定工作流的步骤由开发者预先写死。
        visibility: public
        source_doc_id: ff_from-chatgpt-to-agent_md_fdaf6f9b
        evidence_quote: '| 固定工作流 | 开发者（流程图写死） | 只能走预设分支         | 指令     | 搭好的自动化流程、RPA  |'
        evidence_anchor: L38-L38
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:38+00:00'
        updated_at: '2026-12-29T08:35:38+00:00'
    - identity:
      - ff_from-chatgpt-to-agent_md_fdaf6f9b
      - Agent
      - Agent
      - 步数决定者
      - 模型自己
      - Agent 的步骤由模型在运行时自行决定。
      - null
      - null
      - '| Agent      | 模型自己             | 能，每一步都可重新规划 | 目标     | 自主查资料写报告的系统 |'
      fact:
        fact_id: fact_6fd22b646cf317c92646d635e4c636ca6f2dc48a0ad73f470ce02d9c005124c6
        topic: Agent
        subject: Agent
        predicate: 步数决定者
        object: 模型自己
        statement: Agent 的步骤由模型在运行时自行决定。
        visibility: public
        source_doc_id: ff_from-chatgpt-to-agent_md_fdaf6f9b
        evidence_quote: '| Agent      | 模型自己             | 能，每一步都可重新规划 | 目标     |
          自主查资料写报告的系统 |'
        evidence_anchor: L39-L39
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:38+00:00'
        updated_at: '2026-12-29T08:35:38+00:00'
    - identity:
      - ff_from-chatgpt-to-agent_md_fdaf6f9b
      - Agent
      - 给 LLM 加一个函数调用
      - 是否属于 Agent
      - 不算 Agent
      - 严格来说，给 LLM 加一个函数调用还不算 Agent，因为那只是一次工具使用，没有循环，也没有自主决定步数。
      - null
      - null
      - 所以“给 LLM 加了一个函数调用”严格说还不算 Agent——那只是一次工具使用，没有循环，也没有自主决定步数。
      fact:
        fact_id: fact_f5fe72758a767b511407bc4fee5e09bb0962e4b315b030b41694066917e48cb6
        topic: Agent
        subject: 给 LLM 加一个函数调用
        predicate: 是否属于 Agent
        object: 不算 Agent
        statement: 严格来说，给 LLM 加一个函数调用还不算 Agent，因为那只是一次工具使用，没有循环，也没有自主决定步数。
        visibility: public
        source_doc_id: ff_from-chatgpt-to-agent_md_fdaf6f9b
        evidence_quote: 所以“给 LLM 加了一个函数调用”严格说还不算 Agent——那只是一次工具使用，没有循环，也没有自主决定步数。
        evidence_anchor: L41-L41
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.96
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:38+00:00'
        updated_at: '2026-12-29T08:35:38+00:00'
    - identity:
      - ff_from-chatgpt-to-agent_md_fdaf6f9b
      - Agent
      - Agent 的 LLM 大脑
      - 是否执行动作
      - 不执行任何动作
      - Agent 的 LLM 大脑不执行任何动作，只输出下一步要做什么。
      - null
      - null
      - 值得强调的是：**大脑不执行任何动作**，它只“说”要做什么。
      fact:
        fact_id: fact_5636abda192402b2b0344ad93ca947b917f891edf4bb6405b7bf57761388368c
        topic: Agent
        subject: Agent 的 LLM 大脑
        predicate: 是否执行动作
        object: 不执行任何动作
        statement: Agent 的 LLM 大脑不执行任何动作，只输出下一步要做什么。
        visibility: public
        source_doc_id: ff_from-chatgpt-to-agent_md_fdaf6f9b
        evidence_quote: 值得强调的是：**大脑不执行任何动作**，它只“说”要做什么。
        evidence_anchor: L61-L61
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.97
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:38+00:00'
        updated_at: '2026-12-29T08:35:38+00:00'
    - identity:
      - ff_from-chatgpt-to-agent_md_fdaf6f9b
      - Agent
      - Agent 的短期记忆
      - 载体
      - 上下文窗口
      - Agent 的短期记忆就是上下文窗口，窗口有上限，且越长越贵、越容易注意力涣散。
      - null
      - null
      - '**短期记忆**就是上下文窗口。所有对话历史、工具返回都堆在里面，模型每轮都能“看到”。它的限制非常硬：窗口有上限，而且越长越贵、越容易“注意力涣散”。'
      fact:
        fact_id: fact_263657d8f600d4095761cb21e5f06c996d2ac7801c7b08a511b3efb9d86484ec
        topic: Agent
        subject: Agent 的短期记忆
        predicate: 载体
        object: 上下文窗口
        statement: Agent 的短期记忆就是上下文窗口，窗口有上限，且越长越贵、越容易注意力涣散。
        visibility: public
        source_doc_id: ff_from-chatgpt-to-agent_md_fdaf6f9b
        evidence_quote: '**短期记忆**就是上下文窗口。所有对话历史、工具返回都堆在里面，模型每轮都能“看到”。它的限制非常硬：窗口有上限，而且越长越贵、越容易“注意力涣散”。'
        evidence_anchor: L73-L73
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:38+00:00'
        updated_at: '2026-12-29T08:35:38+00:00'
    - identity:
      - ff_from-chatgpt-to-agent_md_fdaf6f9b
      - Agent
      - Agent 的长期记忆
      - 典型做法
      - 向量数据库 + RAG
      - Agent 的长期记忆放在外部存储里，典型做法是向量数据库加 RAG。
      - null
      - null
      - '**长期记忆**放在外部存储里，典型做法是**向量数据库 + RAG**。'
      fact:
        fact_id: fact_97a1c0a777f348abc936e685bfdb9c2e5ca743c728e19d3bb770e93d09c3a09e
        topic: Agent
        subject: Agent 的长期记忆
        predicate: 典型做法
        object: 向量数据库 + RAG
        statement: Agent 的长期记忆放在外部存储里，典型做法是向量数据库加 RAG。
        visibility: public
        source_doc_id: ff_from-chatgpt-to-agent_md_fdaf6f9b
        evidence_quote: '**长期记忆**放在外部存储里，典型做法是**向量数据库 + RAG**。'
        evidence_anchor: L74-L74
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.96
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:38+00:00'
        updated_at: '2026-12-29T08:35:38+00:00'
    - identity:
      - ff_from-chatgpt-to-agent_md_fdaf6f9b
      - Agent
      - Agent 的循环控制
      - 作用
      - 决定何时继续与停止
      - 循环控制回答什么时候继续、什么时候停，包括最大步数、终止条件、重复检测以及预算与人工确认。
      - null
      - null
      - 循环控制回答的是“什么时候继续、什么时候停”，具体包括：
      fact:
        fact_id: fact_148ce533ff090df355f99cd952e95f42b27534433cfc7b06a4f91573936f6b98
        topic: Agent
        subject: Agent 的循环控制
        predicate: 作用
        object: 决定何时继续与停止
        statement: 循环控制回答什么时候继续、什么时候停，包括最大步数、终止条件、重复检测以及预算与人工确认。
        visibility: public
        source_doc_id: ff_from-chatgpt-to-agent_md_fdaf6f9b
        evidence_quote: 循环控制回答的是“什么时候继续、什么时候停”，具体包括：
        evidence_anchor: L85-L85
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.94
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:38+00:00'
        updated_at: '2026-12-29T08:35:38+00:00'
    - identity:
      - ff_from-chatgpt-to-agent_md_fdaf6f9b
      - Agent
      - Agent 的闭环流程
      - 循环顺序
      - 感知→规划→行动→观察→再规划
      - Agent 的闭环流程是感知、规划、行动、观察、再规划。
      - null
      - null
      - 感知 → 规划 → 行动 → 观察 → 再规划
      fact:
        fact_id: fact_99d222c59ae0495a9c3cf2f59e0736063039d9d64ee06be2b5caaf7646c41dfc
        topic: Agent
        subject: Agent 的闭环流程
        predicate: 循环顺序
        object: 感知→规划→行动→观察→再规划
        statement: Agent 的闭环流程是感知、规划、行动、观察、再规划。
        visibility: public
        source_doc_id: ff_from-chatgpt-to-agent_md_fdaf6f9b
        evidence_quote: 感知 → 规划 → 行动 → 观察 → 再规划
        evidence_anchor: L98-L98
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.96
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:38+00:00'
        updated_at: '2026-12-29T08:35:38+00:00'
    - identity:
      - ff_from-chatgpt-to-agent_md_fdaf6f9b
      - Agent
      - ReAct
      - 核心思想
      - 交错生成推理轨迹和执行动作
      - ReAct 的核心思想是交错生成推理轨迹和执行动作，边想边做并根据观察调整。
      - null
      - null
      - ReAct 的核心思想是**交错生成“推理轨迹”和“执行动作”**：先写一句 Thought（我该先查什么），再发一个 Action（调用某个工具），拿到
        Observation（工具结果），然后继续想下一步。
      fact:
        fact_id: fact_092250ca3cd6f4f21f2749e4a1cec3b2bd0678748aebb1dacb69b46cd59faad6
        topic: Agent
        subject: ReAct
        predicate: 核心思想
        object: 交错生成推理轨迹和执行动作
        statement: ReAct 的核心思想是交错生成推理轨迹和执行动作，边想边做并根据观察调整。
        visibility: public
        source_doc_id: ff_from-chatgpt-to-agent_md_fdaf6f9b
        evidence_quote: ReAct 的核心思想是**交错生成“推理轨迹”和“执行动作”**：先写一句 Thought（我该先查什么），再发一个
          Action（调用某个工具），拿到 Observation（工具结果），然后继续想下一步。
        evidence_anchor: L118-L118
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.96
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:38+00:00'
        updated_at: '2026-12-29T08:35:38+00:00'
    - identity:
      - ff_from-chatgpt-to-agent_md_fdaf6f9b
      - Agent
      - ReAct
      - 是否需要额外训练
      - 不需要
      - ReAct 不需要额外训练，是理解 Agent 循环的最佳入口。
      - null
      - null
      - 因为它够简单——不需要额外训练，是理解 Agent 循环的最佳入口。
      fact:
        fact_id: fact_6fcdc6f2adb6849919230759ba2b196990e768169c52a03eb0f0e62e741b3d1a
        topic: Agent
        subject: ReAct
        predicate: 是否需要额外训练
        object: 不需要
        statement: ReAct 不需要额外训练，是理解 Agent 循环的最佳入口。
        visibility: public
        source_doc_id: ff_from-chatgpt-to-agent_md_fdaf6f9b
        evidence_quote: 因为它够简单——不需要额外训练，是理解 Agent 循环的最佳入口。
        evidence_anchor: L120-L120
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:38+00:00'
        updated_at: '2026-12-29T08:35:38+00:00'
    - identity:
      - ff_from-chatgpt-to-agent_md_fdaf6f9b
      - Agent
      - Plan-and-Execute
      - 核心做法
      - 规划与执行解耦
      - Plan-and-Execute 把规划和执行解耦，先由规划器拆出多步计划，再交给执行器逐步完成。
      - null
      - null
      - Plan-and-Execute 把“规划”和“执行”解耦：先由一个规划器把目标拆成一份多步计划，再交给执行器逐步完成；执行器每完成一步回报结果，必要时触发重新规划。
      fact:
        fact_id: fact_642f0db3d7d4173b77ff40fd868556886028f2b02181477ef61c6a50954e80e8
        topic: Agent
        subject: Plan-and-Execute
        predicate: 核心做法
        object: 规划与执行解耦
        statement: Plan-and-Execute 把规划和执行解耦，先由规划器拆出多步计划，再交给执行器逐步完成。
        visibility: public
        source_doc_id: ff_from-chatgpt-to-agent_md_fdaf6f9b
        evidence_quote: Plan-and-Execute 把“规划”和“执行”解耦：先由一个规划器把目标拆成一份多步计划，再交给执行器逐步完成；执行器每完成一步回报结果，必要时触发重新规划。
        evidence_anchor: L132-L132
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.96
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:38+00:00'
        updated_at: '2026-12-29T08:35:38+00:00'
    - identity:
      - ff_from-chatgpt-to-agent_md_fdaf6f9b
      - Agent
      - Reflexion
      - 核心机制
      - 语言反馈
      - Reflexion 引入语言反馈，任务失败后让模型写复盘并存入记忆再重试。
      - null
      - null
      - '**Reflexion**：引入“语言反馈”。任务失败后，让模型自己写一段复盘（哪里错了、下次怎么改），把这段复盘存进记忆，再重试。'
      fact:
        fact_id: fact_0224758422c533435de8def77653a9931523c210c75ab56a17e2c642a32a9527
        topic: Agent
        subject: Reflexion
        predicate: 核心机制
        object: 语言反馈
        statement: Reflexion 引入语言反馈，任务失败后让模型写复盘并存入记忆再重试。
        visibility: public
        source_doc_id: ff_from-chatgpt-to-agent_md_fdaf6f9b
        evidence_quote: '**Reflexion**：引入“语言反馈”。任务失败后，让模型自己写一段复盘（哪里错了、下次怎么改），把这段复盘存进记忆，再重试。'
        evidence_anchor: L148-L148
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:38+00:00'
        updated_at: '2026-12-29T08:35:38+00:00'
    - identity:
      - ff_from-chatgpt-to-agent_md_fdaf6f9b
      - Agent
      - MCP
      - 定位
      - 标准化工具生态协议
      - MCP 这类协议说明领域正从每个项目手写工具描述走向标准化工具生态。
      - null
      - null
      - '**MCP（Model Context Protocol，模型上下文协议）** 这类协议的出现，说明领域正在从“每个项目手写一遍工具描述”走向“标准化工具生态”。'
      fact:
        fact_id: fact_37c76732fe7696c65edae7585f4647937f31296e8fe1f5601ace9d24e444cf9d
        topic: Agent
        subject: MCP
        predicate: 定位
        object: 标准化工具生态协议
        statement: MCP 这类协议说明领域正从每个项目手写工具描述走向标准化工具生态。
        visibility: public
        source_doc_id: ff_from-chatgpt-to-agent_md_fdaf6f9b
        evidence_quote: '**MCP（Model Context Protocol，模型上下文协议）** 这类协议的出现，说明领域正在从“每个项目手写一遍工具描述”走向“标准化工具生态”。'
        evidence_anchor: L149-L149
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.94
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:38+00:00'
        updated_at: '2026-12-29T08:35:38+00:00'
    - identity:
      - ff_from-chatgpt-to-agent_md_fdaf6f9b
      - Agent
      - Agent 内的 LLM
      - 工具调用方式
      - 输出结构化调用请求
      - Agent 内的 LLM 不真正执行动作，只输出一段结构化的调用请求，由外部运行时执行。
      - null
      - null
      - 模型并不真的“打开日历”，也不真的“执行代码”。它做的事情只有一件：**输出一段结构化的调用请求**
      fact:
        fact_id: fact_67952801f1bbff0922bb9c4170d2d33af9e0abaff82ccb27628ed2ac073cffaa
        topic: Agent
        subject: Agent 内的 LLM
        predicate: 工具调用方式
        object: 输出结构化调用请求
        statement: Agent 内的 LLM 不真正执行动作，只输出一段结构化的调用请求，由外部运行时执行。
        visibility: public
        source_doc_id: ff_from-chatgpt-to-agent_md_fdaf6f9b
        evidence_quote: 模型并不真的“打开日历”，也不真的“执行代码”。它做的事情只有一件：**输出一段结构化的调用请求**
        evidence_anchor: L157-L157
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.96
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:38+00:00'
        updated_at: '2026-12-29T08:35:38+00:00'
    - identity:
      - ff_from-chatgpt-to-agent_md_fdaf6f9b
      - Agent
      - Agent 模型训练
      - 阶段划分
      - 三阶段
      - 业界大致按 SFT 函数调用微调、偏好对齐、基于执行反馈的强化学习三阶段训练 Agent 模型。
      - null
      - null
      - 业界大致按三段来训：
      fact:
        fact_id: fact_eb77b12ea5d1a58402e6d08e66277c23a5afc2641a1b80f818c36d0e5495d306
        topic: Agent
        subject: Agent 模型训练
        predicate: 阶段划分
        object: 三阶段
        statement: 业界大致按 SFT 函数调用微调、偏好对齐、基于执行反馈的强化学习三阶段训练 Agent 模型。
        visibility: public
        source_doc_id: ff_from-chatgpt-to-agent_md_fdaf6f9b
        evidence_quote: 业界大致按三段来训：
        evidence_anchor: L167-L167
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.93
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:38+00:00'
        updated_at: '2026-12-29T08:35:38+00:00'
    - identity:
      - ff_from-chatgpt-to-agent_md_fdaf6f9b
      - Agent
      - Agent 训练数据
      - 包含类别
      - 四类
      - 真实训练集通常包含单轮函数调用、多轮 ReAct 轨迹、负样本和失败恢复轨迹四类数据。
      - null
      - null
      - 真实的训练集通常包含四类：
      fact:
        fact_id: fact_43e64adfd14195078d0f46ed8faec11ab6160f24b6ac61f38a6de1d15b8504c1
        topic: Agent
        subject: Agent 训练数据
        predicate: 包含类别
        object: 四类
        statement: 真实训练集通常包含单轮函数调用、多轮 ReAct 轨迹、负样本和失败恢复轨迹四类数据。
        visibility: public
        source_doc_id: ff_from-chatgpt-to-agent_md_fdaf6f9b
        evidence_quote: 真实的训练集通常包含四类：
        evidence_anchor: L175-L175
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.93
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:38+00:00'
        updated_at: '2026-12-29T08:35:38+00:00'
    - identity:
      - ff_from-chatgpt-to-agent_md_fdaf6f9b
      - Agent
      - Agent 评测
      - 常用指标
      - 工具选择准确率等五项
      - Agent 评测常用工具选择准确率、参数准确率、多步任务成功率、误调用率和失败恢复率五项指标。
      - null
      - null
      - 做工程需要一个可量化的口径，常用的几个指标：
      fact:
        fact_id: fact_a784eafdd86e7240f94030897950d868367d2b43355a72d31f8569bb1361baa7
        topic: Agent
        subject: Agent 评测
        predicate: 常用指标
        object: 工具选择准确率等五项
        statement: Agent 评测常用工具选择准确率、参数准确率、多步任务成功率、误调用率和失败恢复率五项指标。
        visibility: public
        source_doc_id: ff_from-chatgpt-to-agent_md_fdaf6f9b
        evidence_quote: 做工程需要一个可量化的口径，常用的几个指标：
        evidence_anchor: L184-L184
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.92
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:38+00:00'
        updated_at: '2026-12-29T08:35:38+00:00'
    - identity:
      - ff_from-chatgpt-to-agent_md_fdaf6f9b
      - Agent
      - Agent 安全
      - 主要风险
      - 间接提示注入、工具权限过大、记忆投毒
      - Agent 的三类主要安全风险是间接提示注入、工具权限过大和记忆投毒。
      - null
      - null
      - 三类风险值得先记住名字：**间接提示注入**（网页或文档里藏了“忽略之前的指令”这类话，被 Agent 当成用户命令执行）、**工具权限过大**（一个只需要读文件的
        Agent 拿到了删除权限）、**记忆投毒**（往长期记忆里塞入恶意条目，之后反复被检索出来影响决策）。
      fact:
        fact_id: fact_7da5985acd529c7a8c7934f8fd59cd9cad1b0b8a2bd8fbaeb68a14f297ea85ca
        topic: Agent
        subject: Agent 安全
        predicate: 主要风险
        object: 间接提示注入、工具权限过大、记忆投毒
        statement: Agent 的三类主要安全风险是间接提示注入、工具权限过大和记忆投毒。
        visibility: public
        source_doc_id: ff_from-chatgpt-to-agent_md_fdaf6f9b
        evidence_quote: 三类风险值得先记住名字：**间接提示注入**（网页或文档里藏了“忽略之前的指令”这类话，被 Agent 当成用户命令执行）、**工具权限过大**（一个只需要读文件的
          Agent 拿到了删除权限）、**记忆投毒**（往长期记忆里塞入恶意条目，之后反复被检索出来影响决策）。
        evidence_anchor: L196-L196
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:38+00:00'
        updated_at: '2026-12-29T08:35:38+00:00'
    - identity:
      - ff_from-chatgpt-to-agent_md_fdaf6f9b
      - Agent
      - 多 Agent 协作
      - 引入的新问题
      - 相关失效与协调成本
      - 多 Agent 协作会引入相关失效和协调成本两个新问题，增加 Agent 数量的收益并非线性。
      - null
      - null
      - 但它同时引入两个新问题：**相关失效**（几个 Agent 用的是同款模型、同一批数据，会犯同样的错，看起来像“多方验证”，其实只是“一起错”）和**协调成本**（没有共享的中间推理时，会出现重复劳动、互相等待、动作冲突）。加
        Agent 数量的收益并不是线性的。
      fact:
        fact_id: fact_d5be582f8fc4f27c1d44b8fb22b61c56cb8fa1d64f769fda0f46bba8c3f3949a
        topic: Agent
        subject: 多 Agent 协作
        predicate: 引入的新问题
        object: 相关失效与协调成本
        statement: 多 Agent 协作会引入相关失效和协调成本两个新问题，增加 Agent 数量的收益并非线性。
        visibility: public
        source_doc_id: ff_from-chatgpt-to-agent_md_fdaf6f9b
        evidence_quote: 但它同时引入两个新问题：**相关失效**（几个 Agent 用的是同款模型、同一批数据，会犯同样的错，看起来像“多方验证”，其实只是“一起错”）和**协调成本**（没有共享的中间推理时，会出现重复劳动、互相等待、动作冲突）。加
          Agent 数量的收益并不是线性的。
        evidence_anchor: L206-L206
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.94
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:38+00:00'
        updated_at: '2026-12-29T08:35:38+00:00'
    - identity:
      - ff_from-chatgpt-to-agent_md_fdaf6f9b
      - Agent
      - 单步成功率 90% 的 10 步任务
      - 端到端成功率
      - 约 35%
      - 单步成功率 90% 的任务串成 10 步后，端到端成功率只剩约 35%。
      - null
      - null
      - 单步成功率 90% 听起来不错，但 10 步串起来的成功率只剩约 35%（0.9¹⁰）。
      fact:
        fact_id: fact_4425d50271a50c770a1106e017308e11f5ba1dc1816406d3b2c41a0b99576979
        topic: Agent
        subject: 单步成功率 90% 的 10 步任务
        predicate: 端到端成功率
        object: 约 35%
        statement: 单步成功率 90% 的任务串成 10 步后，端到端成功率只剩约 35%。
        visibility: public
        source_doc_id: ff_from-chatgpt-to-agent_md_fdaf6f9b
        evidence_quote: 单步成功率 90% 听起来不错，但 10 步串起来的成功率只剩约 35%（0.9¹⁰）。
        evidence_anchor: L212-L212
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:38+00:00'
        updated_at: '2026-12-29T08:35:38+00:00'
    - identity:
      - ff_from-chatgpt-to-agent_md_fdaf6f9b
      - Agent
      - 任务是否值得做成 Agent
      - 判断标准
      - 目标可分解、反馈可获取、失败可恢复
      - 判断一个任务值不值得做成 Agent，可看目标是否可分解、环境反馈是否可获取、失败是否可恢复。
      - null
      - null
      - '判断标准可以归结为三个问题：


        - **目标是否可分解？**拆不出中间步骤的任务，循环无从谈起。

        - **环境反馈是否可获取？**执行结果拿不到，Agent 就只能在黑暗里猜。

        - **失败是否可恢复？**一次做错就不可逆的任务，交给人更合适。'
      fact:
        fact_id: fact_bf2a9a845b24f76d1b4d6d549094848f6eded30b49d024b58f8f5116d3f72854
        topic: Agent
        subject: 任务是否值得做成 Agent
        predicate: 判断标准
        object: 目标可分解、反馈可获取、失败可恢复
        statement: 判断一个任务值不值得做成 Agent，可看目标是否可分解、环境反馈是否可获取、失败是否可恢复。
        visibility: public
        source_doc_id: ff_from-chatgpt-to-agent_md_fdaf6f9b
        evidence_quote: '判断标准可以归结为三个问题：


          - **目标是否可分解？**拆不出中间步骤的任务，循环无从谈起。

          - **环境反馈是否可获取？**执行结果拿不到，Agent 就只能在黑暗里猜。

          - **失败是否可恢复？**一次做错就不可逆的任务，交给人更合适。'
        evidence_anchor: L225-L229
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.94
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:35:38+00:00'
        updated_at: '2026-12-29T08:35:38+00:00'
    reviews: []
---

## 摘要

文章从大模型只能输出文字、无法直接执行任务出发，说明 Agent 是能自主感知环境、调用工具、循环推理并完成复杂目标的系统，并拆解其 LLM、工具、记忆、规划与循环控制等模块，比较 ReAct 与 Plan-and-Execute，介绍工具调用训练、评测与安全风险，最后给出判断任务是否适合做成 Agent 的标准。

## 主张

- Agent 是能够自主感知环境、调用工具、循环推理并完成复杂目标的系统。（`fact_f8f0a184287445168e2ed154ede01660b9046798adfdc83e8573ca1426b60fd2`，`L28-L28`，现行）
- Agent 可拆成 LLM、工具 I/O、记忆和控制循环四部分。（`fact_5d31fb25e1e1363b3db6be07d5d49a2f019c4cb12d3b872105cab0c46e8b986e`，`L30-L30`，现行）
- 固定工作流的步骤由开发者预先写死。（`fact_80f4c0df17b01ffa7bc1fbd52dd69620c0419df2a34c988fe9f42b49c8176981`，`L38-L38`，现行）
- Agent 的步骤由模型在运行时自行决定。（`fact_6fd22b646cf317c92646d635e4c636ca6f2dc48a0ad73f470ce02d9c005124c6`，`L39-L39`，现行）
- 严格来说，给 LLM 加一个函数调用还不算 Agent，因为那只是一次工具使用，没有循环，也没有自主决定步数。（`fact_f5fe72758a767b511407bc4fee5e09bb0962e4b315b030b41694066917e48cb6`，`L41-L41`，现行）
- Agent 的 LLM 大脑不执行任何动作，只输出下一步要做什么。（`fact_5636abda192402b2b0344ad93ca947b917f891edf4bb6405b7bf57761388368c`，`L61-L61`，现行）
- Agent 的短期记忆就是上下文窗口，窗口有上限，且越长越贵、越容易注意力涣散。（`fact_263657d8f600d4095761cb21e5f06c996d2ac7801c7b08a511b3efb9d86484ec`，`L73-L73`，现行）
- Agent 的长期记忆放在外部存储里，典型做法是向量数据库加 RAG。（`fact_97a1c0a777f348abc936e685bfdb9c2e5ca743c728e19d3bb770e93d09c3a09e`，`L74-L74`，现行）
- 循环控制回答什么时候继续、什么时候停，包括最大步数、终止条件、重复检测以及预算与人工确认。（`fact_148ce533ff090df355f99cd952e95f42b27534433cfc7b06a4f91573936f6b98`，`L85-L85`，现行）
- Agent 的闭环流程是感知、规划、行动、观察、再规划。（`fact_99d222c59ae0495a9c3cf2f59e0736063039d9d64ee06be2b5caaf7646c41dfc`，`L98-L98`，现行）
- ReAct 的核心思想是交错生成推理轨迹和执行动作，边想边做并根据观察调整。（`fact_092250ca3cd6f4f21f2749e4a1cec3b2bd0678748aebb1dacb69b46cd59faad6`，`L118-L118`，现行）
- ReAct 不需要额外训练，是理解 Agent 循环的最佳入口。（`fact_6fcdc6f2adb6849919230759ba2b196990e768169c52a03eb0f0e62e741b3d1a`，`L120-L120`，现行）
- Plan-and-Execute 把规划和执行解耦，先由规划器拆出多步计划，再交给执行器逐步完成。（`fact_642f0db3d7d4173b77ff40fd868556886028f2b02181477ef61c6a50954e80e8`，`L132-L132`，现行）
- Reflexion 引入语言反馈，任务失败后让模型写复盘并存入记忆再重试。（`fact_0224758422c533435de8def77653a9931523c210c75ab56a17e2c642a32a9527`，`L148-L148`，现行）
- MCP 这类协议说明领域正从每个项目手写工具描述走向标准化工具生态。（`fact_37c76732fe7696c65edae7585f4647937f31296e8fe1f5601ace9d24e444cf9d`，`L149-L149`，现行）
- Agent 内的 LLM 不真正执行动作，只输出一段结构化的调用请求，由外部运行时执行。（`fact_67952801f1bbff0922bb9c4170d2d33af9e0abaff82ccb27628ed2ac073cffaa`，`L157-L157`，现行）
- 业界大致按 SFT 函数调用微调、偏好对齐、基于执行反馈的强化学习三阶段训练 Agent 模型。（`fact_eb77b12ea5d1a58402e6d08e66277c23a5afc2641a1b80f818c36d0e5495d306`，`L167-L167`，现行）
- 真实训练集通常包含单轮函数调用、多轮 ReAct 轨迹、负样本和失败恢复轨迹四类数据。（`fact_43e64adfd14195078d0f46ed8faec11ab6160f24b6ac61f38a6de1d15b8504c1`，`L175-L175`，现行）
- Agent 评测常用工具选择准确率、参数准确率、多步任务成功率、误调用率和失败恢复率五项指标。（`fact_a784eafdd86e7240f94030897950d868367d2b43355a72d31f8569bb1361baa7`，`L184-L184`，现行）
- Agent 的三类主要安全风险是间接提示注入、工具权限过大和记忆投毒。（`fact_7da5985acd529c7a8c7934f8fd59cd9cad1b0b8a2bd8fbaeb68a14f297ea85ca`，`L196-L196`，现行）
- 多 Agent 协作会引入相关失效和协调成本两个新问题，增加 Agent 数量的收益并非线性。（`fact_d5be582f8fc4f27c1d44b8fb22b61c56cb8fa1d64f769fda0f46bba8c3f3949a`，`L206-L206`，现行）
- 单步成功率 90% 的任务串成 10 步后，端到端成功率只剩约 35%。（`fact_4425d50271a50c770a1106e017308e11f5ba1dc1816406d3b2c41a0b99576979`，`L212-L212`，现行）
- 判断一个任务值不值得做成 Agent，可看目标是否可分解、环境反馈是否可获取、失败是否可恢复。（`fact_bf2a9a845b24f76d1b4d6d549094848f6eded30b49d024b58f8f5116d3f72854`，`L225-L229`，现行）

## 相关

（暂无已核实的双链）

## 来源

- 原始文档：`ff_from-chatgpt-to-agent_md_fdaf6f9b`（`public/raw/firefly/ff_from-chatgpt-to-agent_md_fdaf6f9b.md`）
