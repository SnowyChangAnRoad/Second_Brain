---
id: wiki_public_ff_vibe-video_md_e9173dad
title: AI如何用代码制作视频？（编译）
source_type: wiki
source_path: vibe-video.md
source_hash: sha256:4374b4bfe1461be8d4d5a10095abbfa357e36a4bdbce1c48be77906656afe112
visibility: public
updated_at: '2026-11-28'
tags:
- 视频生成
- AI
status: active
supersedes: []
layer: wiki
summary: 文章解释AI代码视频生成的基本原理：大模型根据自然语言需求编写代码，程序逐帧渲染并编码成视频；并比较其与视频生成模型在对象属性控制、可复现性和适用场景上的差异，最后给出使用WorkBuddy、Remotion等工具制作音乐MV的示例。
entities:
- AI
- Sora
- 抖音
- B站
- React
- Python
- HTML
- mp4
- Manim
- 无头 Chrome
- Puppeteer
- FFmpeg
- Remotion
- HyperFrames
- Claude Code
- Codex
- Kimi Code
- OpenCode
- HeyGen
- MoviePy
- WorkBuddy
- DSV4.1
- Node.js
- Remotion Studio
- MP3
- FLAC
- WAV
- MP4
extra:
  m3:
    version: 1
    raw_doc_id: ff_vibe-video_md_e9173dad
    fingerprint: sha256:935f710d8e4d02b080189c2be9969ddf7eb4824962f0df2233eb2b066ba1b4c1
    facts:
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - AI代码视频生成
      - 核心机制
      - 大模型写代码，代码渲染成视频
      - AI代码视频生成的核心机制是让大模型写代码，再由代码渲染成视频。
      - null
      - null
      - '**AI 代码视频生成 = 让大模型写代码，代码再渲染成视频。**'
      fact:
        fact_id: fact_c5dc260041f1e743c0d92baf108fd630eea672e4d28b912c1d0be3f4fda635ce
        topic: AI代码视频生成
        subject: AI代码视频生成
        predicate: 核心机制
        object: 大模型写代码，代码渲染成视频
        statement: AI代码视频生成的核心机制是让大模型写代码，再由代码渲染成视频。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: '**AI 代码视频生成 = 让大模型写代码，代码再渲染成视频。**'
        evidence_anchor: L15-L15
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - AI代码视频生成
      - 模型生成内容
      - 画画面的代码
      - 在AI代码视频生成中，模型生成的是画画面的代码，而不是画面本身。
      - null
      - null
      - '**模型生成的不是画面，而是「画画面的代码」。**'
      fact:
        fact_id: fact_3f3d1e29c739e242852fba870b712170e94b7fd43bd4cdc0187076f6d68c6180
        topic: AI代码视频生成
        subject: AI代码视频生成
        predicate: 模型生成内容
        object: 画画面的代码
        statement: 在AI代码视频生成中，模型生成的是画画面的代码，而不是画面本身。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: '**模型生成的不是画面，而是「画画面的代码」。**'
        evidence_anchor: L23-L23
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - AI代码视频生成
      - 技术路线
      - 生成指令
      - AI代码视频走生成指令的路线，先算出画什么、放哪、什么时候出现，再转成像素。
      - null
      - null
      - AI 代码视频走第二条：**代码表达的是意图，不是像素。**
      fact:
        fact_id: fact_5aad7db960d02efb11c06aa805ad7428cbcb7fa531fa8004aedb7b5d6ea82485
        topic: AI代码视频生成
        subject: AI代码视频生成
        predicate: 技术路线
        object: 生成指令
        statement: AI代码视频走生成指令的路线，先算出画什么、放哪、什么时候出现，再转成像素。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: AI 代码视频走第二条：**代码表达的是意图，不是像素。**
        evidence_anchor: L42-L42
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - AI代码视频生成
      - 核心公式
      - 画面 = f(时间)
      - AI代码视频的核心公式是画面等于时间的函数，程序逐帧调用并截图合成。
      - null
      - null
      - 这是整个技术的骨架。你写一个函数，输入当前是第几帧，输出这一帧完整的画面。
      fact:
        fact_id: fact_0604f13291663f161a658e199e90bf481de67de8ec185ab0c65009d6c9a0656c
        topic: AI代码视频生成
        subject: AI代码视频生成
        predicate: 核心公式
        object: 画面 = f(时间)
        statement: AI代码视频的核心公式是画面等于时间的函数，程序逐帧调用并截图合成。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: 这是整个技术的骨架。你写一个函数，输入当前是第几帧，输出这一帧完整的画面。
        evidence_anchor: L48-L48
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - 浏览器渲染路线
      - 渲染管线
      - 无头Chrome截图后由FFmpeg编码
      - 浏览器渲染路线由无头Chrome逐帧截图成PNG，再由FFmpeg编码、混音并封装成mp4。
      - null
      - null
      - AI 生成的代码 → 无头 Chrome 逐帧截图成 PNG → FFmpeg 编码 + 混音 → mp4
      fact:
        fact_id: fact_822d5e11a002a8bd9c21fbb1dd67e1eed3e6dd8d0aa3733caad0adb79a6b52db
        topic: AI代码视频生成
        subject: 浏览器渲染路线
        predicate: 渲染管线
        object: 无头Chrome截图后由FFmpeg编码
        statement: 浏览器渲染路线由无头Chrome逐帧截图成PNG，再由FFmpeg编码、混音并封装成mp4。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: AI 生成的代码 → 无头 Chrome 逐帧截图成 PNG → FFmpeg 编码 + 混音 → mp4
        evidence_anchor: L61-L61
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.97
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - 浏览器渲染路线
      - 工程定位
      - 把渲染当成编译
      - 浏览器渲染路线把渲染当成编译，而不是实时播放，结果完全可预测。
      - null
      - null
      - 工程上这叫**把渲染当成编译**，而不是当成实时播放。
      fact:
        fact_id: fact_d95538edf0df885a76301b2c3666574c4a9d1002d67b310df30f9fcb42868e93
        topic: AI代码视频生成
        subject: 浏览器渲染路线
        predicate: 工程定位
        object: 把渲染当成编译
        statement: 浏览器渲染路线把渲染当成编译，而不是实时播放，结果完全可预测。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: 工程上这叫**把渲染当成编译**，而不是当成实时播放。
        evidence_anchor: L70-L70
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - Remotion官方文档
      - 编码agent适配
      - Claude Code、Codex、Kimi Code、OpenCode
      - 截至2026年11月，Remotion官方文档明确适配Claude Code、Codex、Kimi Code和OpenCode。
      - null
      - null
      - 截至 2026 年 11 月，Remotion 官方文档专门有一页讲"用编码 agent 提示生成视频"，明确适配 Claude Code、Codex、Kimi
        Code、OpenCode，还维护了自己的 Claude Code 插件
      fact:
        fact_id: fact_428e46e95864696d7a390666b0c61ded170f66b9dc5a8f60a5cbc87845378c2f
        topic: AI代码视频生成
        subject: Remotion官方文档
        predicate: 编码agent适配
        object: Claude Code、Codex、Kimi Code、OpenCode
        statement: 截至2026年11月，Remotion官方文档明确适配Claude Code、Codex、Kimi Code和OpenCode。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: 截至 2026 年 11 月，Remotion 官方文档专门有一页讲"用编码 agent 提示生成视频"，明确适配
          Claude Code、Codex、Kimi Code、OpenCode，还维护了自己的 Claude Code 插件
        evidence_anchor: L87-L87
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - HyperFrames
      - 定位
      - 为agent而生
      - HyperFrames把为agent而生写进了产品定位。
      - null
      - null
      - HyperFrames 直接把"为 agent 而生"写进了定位。
      fact:
        fact_id: fact_a498debe541fb68d3ecec1c114096f65e2f6d0e333526a61055e77cb119f4b31
        topic: AI代码视频生成
        subject: HyperFrames
        predicate: 定位
        object: 为agent而生
        statement: HyperFrames把为agent而生写进了产品定位。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: HyperFrames 直接把"为 agent 而生"写进了定位。
        evidence_anchor: L87-L87
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - AI代码生成视频
      - 确定性
      - 完全可复现
      - AI代码生成视频在相同代码、版本和输入下永远得到同一个视频。
      - null
      - null
      - '**确定性**：同样的代码 + 同样的版本 + 同样的输入，永远得到同一个视频。'
      fact:
        fact_id: fact_5c838edc19e1bdee47d476b3a8b43ef7a11c5b2eb8ff9c51bce9ac6fa566a4e2
        topic: AI代码视频生成
        subject: AI代码生成视频
        predicate: 确定性
        object: 完全可复现
        statement: AI代码生成视频在相同代码、版本和输入下永远得到同一个视频。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: '**确定性**：同样的代码 + 同样的版本 + 同样的输入，永远得到同一个视频。'
        evidence_anchor: L93-L93
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - AI代码生成视频
      - 可参数化
      - 文字、数字、颜色为变量
      - AI代码生成视频中的文字、数字和颜色都是变量，可通过循环批量生成。
      - null
      - null
      - '**可参数化**：视频里的文字、数字、颜色都是变量。批量做 100 个城市的数据报告视频，只需要跑 100 次循环。'
      fact:
        fact_id: fact_7b7e1b41cfc380cc51a3c1ed386a2cdde3c1aa05f02164eccd4676ebda35ee52
        topic: AI代码视频生成
        subject: AI代码生成视频
        predicate: 可参数化
        object: 文字、数字、颜色为变量
        statement: AI代码生成视频中的文字、数字和颜色都是变量，可通过循环批量生成。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: '**可参数化**：视频里的文字、数字、颜色都是变量。批量做 100 个城市的数据报告视频，只需要跑 100 次循环。'
        evidence_anchor: L94-L94
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - AI代码生成视频
      - 可局部修改
      - 改一行即可
      - AI代码生成视频支持局部修改，改标题字号只需改一行，其他元素不动。
      - null
      - null
      - '**可局部修改**：想改标题字号，改一行；其他元素一动都不动。'
      fact:
        fact_id: fact_3b5cb5e64488372e730a82f89ef146fba0c77a60d84cb5476d96e6a2fef1fc19
        topic: AI代码视频生成
        subject: AI代码生成视频
        predicate: 可局部修改
        object: 改一行即可
        statement: AI代码生成视频支持局部修改，改标题字号只需改一行，其他元素不动。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: '**可局部修改**：想改标题字号，改一行；其他元素一动都不动。'
        evidence_anchor: L95-L95
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - AI代码生成视频
      - 主要难点
      - 模型看不见结果、时序易错、长视频失控、迭代需等渲染
      - AI代码生成视频存在模型看不见结果、时序容易算错、长视频会失控和迭代要等渲染四个难点。
      - null
      - null
      - '| 模型"看不见"结果 | 大模型是文本模型，代码渲染成什么样它自己不知道。必须有**渲染回环**：把成片截图、报错信息喂回去 |'
      fact:
        fact_id: fact_fa79fb97657f6214a8dc1bd65c6890206722adf4bc6c69c1bce0b10522bcaa85
        topic: AI代码视频生成
        subject: AI代码生成视频
        predicate: 主要难点
        object: 模型看不见结果、时序易错、长视频失控、迭代需等渲染
        statement: AI代码生成视频存在模型看不见结果、时序容易算错、长视频会失控和迭代要等渲染四个难点。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: '| 模型"看不见"结果 | 大模型是文本模型，代码渲染成什么样它自己不知道。必须有**渲染回环**：把成片截图、报错信息喂回去
          |'
        evidence_anchor: L101-L101
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - AI代码生成视频
      - 当前落地效果最好的方式
      - 受约束的模板化生成
      - 目前AI代码生成视频落地效果最好的是受约束的模板化生成，AI只负责填内容和选模板。
      - null
      - null
      - 所以目前落地效果最好的是**受约束的模板化生成**：把视频拆成固定版式的场景模板，AI 只负责填内容和选模板，而不是从零编排动画。
      fact:
        fact_id: fact_6540258ebc2f86e67f5b9286b89a69df2382bb800fd73e147ec6a7a1e63794d7
        topic: AI代码视频生成
        subject: AI代码生成视频
        predicate: 当前落地效果最好的方式
        object: 受约束的模板化生成
        statement: 目前AI代码生成视频落地效果最好的是受约束的模板化生成，AI只负责填内容和选模板。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: 所以目前落地效果最好的是**受约束的模板化生成**：把视频拆成固定版式的场景模板，AI 只负责填内容和选模板，而不是从零编排动画。
        evidence_anchor: L106-L106
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - Remotion
      - 原理
      - 视频是会随时间变化的网页
      - Remotion的原理是把视频视为会随时间变化的网页，用React组件和当前帧号决定画面。
      - null
      - null
      - '**原理**：视频就是一个会随时间变化的网页。你用 React 写组件，组件内部用"当前帧号"决定这一帧长什么样。'
      fact:
        fact_id: fact_66b67903bca45b2aeb126c28c50ca824742f026add664fc2e3b6fc4e695da7e6
        topic: AI代码视频生成
        subject: Remotion
        predicate: 原理
        object: 视频是会随时间变化的网页
        statement: Remotion的原理是把视频视为会随时间变化的网页，用React组件和当前帧号决定画面。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: '**原理**：视频就是一个会随时间变化的网页。你用 React 写组件，组件内部用"当前帧号"决定这一帧长什么样。'
        evidence_anchor: L114-L114
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - HyperFrames
      - 开源属性
      - HeyGen开源、Apache-2.0免费
      - HyperFrames是HeyGen开源的HTML到视频引擎，采用Apache-2.0协议免费，为AI agent设计。
      - null
      - null
      - '**HyperFrames** | HeyGen 开源的 HTML→视频引擎，Apache-2.0 免费，为 AI agent 设计'
      fact:
        fact_id: fact_33556ae33e0ca8e9f000c4116aefcaf197dc31847753bc84b9c7b43258c501f7
        topic: AI代码视频生成
        subject: HyperFrames
        predicate: 开源属性
        object: HeyGen开源、Apache-2.0免费
        statement: HyperFrames是HeyGen开源的HTML到视频引擎，采用Apache-2.0协议免费，为AI agent设计。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: '**HyperFrames** | HeyGen 开源的 HTML→视频引擎，Apache-2.0 免费，为 AI
          agent 设计'
        evidence_anchor: L131-L131
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - MoviePy
      - 定位
      - Python脚本化剪辑
      - MoviePy是Python脚本化剪辑工具，适合处理已有素材，不是动画框架。
      - null
      - null
      - '**MoviePy** | Python 脚本化剪辑，适合处理已有素材，不是动画框架'
      fact:
        fact_id: fact_c0da2ede63e967e6ea70074bb822cc0445f585c87958e6ae1b5985dcc66adc26
        topic: AI代码视频生成
        subject: MoviePy
        predicate: 定位
        object: Python脚本化剪辑
        statement: MoviePy是Python脚本化剪辑工具，适合处理已有素材，不是动画框架。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: '**MoviePy** | Python 脚本化剪辑，适合处理已有素材，不是动画框架'
        evidence_anchor: L132-L132
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - FFmpeg
      - 定位
      - 底层编解码
      - FFmpeg负责底层编解码，上面所有工具最后都调用它。
      - null
      - null
      - '**FFmpeg** | 底层编解码，上面所有工具最后都调它。'
      fact:
        fact_id: fact_d15e57ddc52a45f5c259d6970e0ce19ca467ab292378d461bbf00a084188f107
        topic: AI代码视频生成
        subject: FFmpeg
        predicate: 定位
        object: 底层编解码
        statement: FFmpeg负责底层编解码，上面所有工具最后都调用它。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: '**FFmpeg** | 底层编解码，上面所有工具最后都调它。'
        evidence_anchor: L133-L133
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - AI代码视频
      - 思维模式
      - 面向对象
      - AI代码视频采用面向对象思维，先建对象再让对象属性随时间变化。
      - null
      - null
      - '**AI 代码视频是面向对象思维**：先建对象，再让对象的**属性**随时间变化。'
      fact:
        fact_id: fact_d37322735a5b0d7ed3ff48e7fcdd32d32d92cb0762ff7662636d57277e51f8a8
        topic: AI代码视频生成
        subject: AI代码视频
        predicate: 思维模式
        object: 面向对象
        statement: AI代码视频采用面向对象思维，先建对象再让对象属性随时间变化。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: '**AI 代码视频是面向对象思维**：先建对象，再让对象的**属性**随时间变化。'
        evidence_anchor: L139-L139
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - 视频生成模型
      - 思维模式
      - 面向过程
      - 视频生成模型采用面向过程思维，描述一段过程并输出一幕幕画面。
      - null
      - null
      - '**视频生成模型是面向过程思维**：描述一段**过程**，模型输出这一幕幕画面。'
      fact:
        fact_id: fact_9e1bfb1afc29944251bd995c080797ef86f03381b3ed2d7b79cfb3f138fe27a7
        topic: AI代码视频生成
        subject: 视频生成模型
        predicate: 思维模式
        object: 面向过程
        statement: 视频生成模型采用面向过程思维，描述一段过程并输出一幕幕画面。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: '**视频生成模型是面向过程思维**：描述一段**过程**，模型输出这一幕幕画面。'
        evidence_anchor: L140-L140
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - AI代码视频
      - 可复现性
      - 完全可复现，可做到字节级一致
      - AI代码视频完全可复现，可做到字节级一致。
      - null
      - null
      - '| 可复现性     | 完全可复现，可做到字节级一致       | 基本不可复现（随机种子、模型版本都会影响） |'
      fact:
        fact_id: fact_223e214647ab96b077499935a3db1d103688fc07cb04178c85753f5f5c585e19
        topic: AI代码视频生成
        subject: AI代码视频
        predicate: 可复现性
        object: 完全可复现，可做到字节级一致
        statement: AI代码视频完全可复现，可做到字节级一致。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: '| 可复现性     | 完全可复现，可做到字节级一致       | 基本不可复现（随机种子、模型版本都会影响）
          |'
        evidence_anchor: L185-L185
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - 视频生成模型
      - 可复现性
      - 基本不可复现
      - 视频生成模型基本不可复现，随机种子和模型版本都会影响结果。
      - null
      - null
      - '| 可复现性     | 完全可复现，可做到字节级一致       | 基本不可复现（随机种子、模型版本都会影响） |'
      fact:
        fact_id: fact_385d2ac3577a787b48827811b542ffa9513751c3ecde898392b14dc3b2901aee
        topic: AI代码视频生成
        subject: 视频生成模型
        predicate: 可复现性
        object: 基本不可复现
        statement: 视频生成模型基本不可复现，随机种子和模型版本都会影响结果。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: '| 可复现性     | 完全可复现，可做到字节级一致       | 基本不可复现（随机种子、模型版本都会影响）
          |'
        evidence_anchor: L185-L185
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - 视频生成模型
      - 真实感
      - 强项
      - 视频生成模型在真实感上是强项，能生成人脸、街道、雨滴和光影。
      - null
      - null
      - '| 真实感       | 弱项，做不出真实人脸和复杂自然场景 | 强项，能拍出人脸、街道、雨滴、光影         |'
      fact:
        fact_id: fact_c9227f99ff251ebfb60629a767ce25462b2fdccfa4e673c5e1524a9ba729f8c8
        topic: AI代码视频生成
        subject: 视频生成模型
        predicate: 真实感
        object: 强项
        statement: 视频生成模型在真实感上是强项，能生成人脸、街道、雨滴和光影。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: '| 真实感       | 弱项，做不出真实人脸和复杂自然场景 | 强项，能拍出人脸、街道、雨滴、光影         |'
        evidence_anchor: L186-L186
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - AI代码视频
      - 真实感
      - 弱项
      - AI代码视频在真实感上是弱项，做不出真实人脸和复杂自然场景。
      - null
      - null
      - '| 真实感       | 弱项，做不出真实人脸和复杂自然场景 | 强项，能拍出人脸、街道、雨滴、光影         |'
      fact:
        fact_id: fact_f78ef8fc179ce67e0cbf061f8c1d3848b61cfc79cd20dae4466daeb655a054e8
        topic: AI代码视频生成
        subject: AI代码视频
        predicate: 真实感
        object: 弱项
        statement: AI代码视频在真实感上是弱项，做不出真实人脸和复杂自然场景。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: '| 真实感       | 弱项，做不出真实人脸和复杂自然场景 | 强项，能拍出人脸、街道、雨滴、光影         |'
        evidence_anchor: L186-L186
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - 实际生产
      - 组合方式
      - 模型与代码拼接
      - 实际生产中常把视频生成模型与代码拼接，用模型生成真实感空镜，用代码叠加数据图表和字幕，最后用FFmpeg合成。
      - null
      - null
      - 实际生产里两者常常**拼接**：用模型生成真实感空镜，用代码叠加数据图表和字幕，最后 FFmpeg 合成。
      fact:
        fact_id: fact_d3bd5ba4a55f12c1493c7a309d1510c400ab6ff16d595accd0469878b4bd4b81
        topic: AI代码视频生成
        subject: 实际生产
        predicate: 组合方式
        object: 模型与代码拼接
        statement: 实际生产中常把视频生成模型与代码拼接，用模型生成真实感空镜，用代码叠加数据图表和字幕，最后用FFmpeg合成。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: 实际生产里两者常常**拼接**：用模型生成真实感空镜，用代码叠加数据图表和字幕，最后 FFmpeg 合成。
        evidence_anchor: L207-L207
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - Remotion官方Skill
      - 安装命令
      - npx skills add remotion-dev/skills
      - Remotion官方Skill的安装命令是npx skills add remotion-dev/skills。
      - null
      - null
      - 然后安装 Remotion 官方 Skill，安装命令是 `npx skills add remotion-dev/skills`。
      fact:
        fact_id: fact_7e84d066fabe9d74cf80fbd592f2de625615fc8208bc2bd3f40cbae3ba33d81c
        topic: AI代码视频生成
        subject: Remotion官方Skill
        predicate: 安装命令
        object: npx skills add remotion-dev/skills
        statement: Remotion官方Skill的安装命令是npx skills add remotion-dev/skills。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: 然后安装 Remotion 官方 Skill，安装命令是 `npx skills add remotion-dev/skills`。
        evidence_anchor: L218-L218
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - Remotion音乐MV制作流程
      - 默认渲染行为
      - 默认不渲染或导出MP4
      - 在示例提示词中，Remotion项目默认不渲染或导出MP4，仅在用户明确确认后执行最终视频渲染。
      - null
      - null
      - 默认不渲染或导出 MP4，后续修改直接更新项目预览，仅在我明确确认后执行最终视频渲染。
      fact:
        fact_id: fact_1ece534cf24871b1b1b048533e436a09e25a39ebc6a4e1194b3d6ee605f8912a
        topic: AI代码视频生成
        subject: Remotion音乐MV制作流程
        predicate: 默认渲染行为
        object: 默认不渲染或导出MP4
        statement: 在示例提示词中，Remotion项目默认不渲染或导出MP4，仅在用户明确确认后执行最终视频渲染。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: 默认不渲染或导出 MP4，后续修改直接更新项目预览，仅在我明确确认后执行最终视频渲染。
        evidence_anchor: L239-L239
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - 音频处理提示词
      - 输出文件
      - audio.xxx、beats.json、lyrics.json、lyrics.txt
      - 音频处理提示词要求最终只输出audio.xxx、beats.json、lyrics.json和lyrics.txt四个文件。
      - null
      - null
      - 最终只输出 4 个文件：① audio.xxx：如果是音频，保留原始格式，不转码；如果是视频，提取音频，尽量保留原始音质。② beats.json：整合
        BPM、节拍、鼓点及强度、音乐能量变化、前奏/主歌/副歌等段落及其准确时间戳。③ lyrics.json：整合逐句歌词、逐句起止时间及逐字时间戳，英文按单词划分。④
        lyrics.txt：仅包含完整歌词正文，按演唱顺序换行，不添加时间戳、标题或任何其他内容，供我人工核对。
      fact:
        fact_id: fact_ad9a27bf56efa07e8bf21ba4e10f024c3b0592b4ecf8c48b3533ab052c349298
        topic: AI代码视频生成
        subject: 音频处理提示词
        predicate: 输出文件
        object: audio.xxx、beats.json、lyrics.json、lyrics.txt
        statement: 音频处理提示词要求最终只输出audio.xxx、beats.json、lyrics.json和lyrics.txt四个文件。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: 最终只输出 4 个文件：① audio.xxx：如果是音频，保留原始格式，不转码；如果是视频，提取音频，尽量保留原始音质。②
          beats.json：整合 BPM、节拍、鼓点及强度、音乐能量变化、前奏/主歌/副歌等段落及其准确时间戳。③ lyrics.json：整合逐句歌词、逐句起止时间及逐字时间戳，英文按单词划分。④
          lyrics.txt：仅包含完整歌词正文，按演唱顺序换行，不添加时间戳、标题或任何其他内容，供我人工核对。
        evidence_anchor: L265-L265
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.9
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - 音频处理提示词
      - 时间精度
      - 秒，精确到毫秒
      - 音频处理提示词要求所有时间统一使用秒并精确到毫秒。
      - null
      - null
      - 所有时间统一使用秒，精确到毫秒。
      fact:
        fact_id: fact_59523727a62ac2c3432ce487026bdf053b7791f8784afebbcb84a71bd8a5e06f
        topic: AI代码视频生成
        subject: 音频处理提示词
        predicate: 时间精度
        object: 秒，精确到毫秒
        statement: 音频处理提示词要求所有时间统一使用秒并精确到毫秒。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: 所有时间统一使用秒，精确到毫秒。
        evidence_anchor: L265-L265
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    - identity:
      - ff_vibe-video_md_e9173dad
      - AI代码视频生成
      - 角色参考图
      - 建议数量
      - 1～2张
      - 制作视频时最好提前准备1～2张角色参考图发给AI，以统一人物外观、服装和画风。
      - null
      - null
      - 最好提前准备 1～2 张角色参考图，例如一个男生和一个女生，把图片直接发给 AI。
      fact:
        fact_id: fact_f97cd643e7010a25ef7af24a357406d25ada6e40213641a81eeca3ada843f23d
        topic: AI代码视频生成
        subject: 角色参考图
        predicate: 建议数量
        object: 1～2张
        statement: 制作视频时最好提前准备1～2张角色参考图发给AI，以统一人物外观、服装和画风。
        visibility: public
        source_doc_id: ff_vibe-video_md_e9173dad
        evidence_quote: 最好提前准备 1～2 张角色参考图，例如一个男生和一个女生，把图片直接发给 AI。
        evidence_anchor: L270-L270
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:37:32+00:00'
        updated_at: '2026-12-29T08:37:32+00:00'
    reviews: []
---

## 摘要

文章解释AI代码视频生成的基本原理：大模型根据自然语言需求编写代码，程序逐帧渲染并编码成视频；并比较其与视频生成模型在对象属性控制、可复现性和适用场景上的差异，最后给出使用WorkBuddy、Remotion等工具制作音乐MV的示例。

## 主张

- AI代码视频生成的核心机制是让大模型写代码，再由代码渲染成视频。（`fact_c5dc260041f1e743c0d92baf108fd630eea672e4d28b912c1d0be3f4fda635ce`，`L15-L15`，现行）
- 在AI代码视频生成中，模型生成的是画画面的代码，而不是画面本身。（`fact_3f3d1e29c739e242852fba870b712170e94b7fd43bd4cdc0187076f6d68c6180`，`L23-L23`，现行）
- AI代码视频走生成指令的路线，先算出画什么、放哪、什么时候出现，再转成像素。（`fact_5aad7db960d02efb11c06aa805ad7428cbcb7fa531fa8004aedb7b5d6ea82485`，`L42-L42`，现行）
- AI代码视频的核心公式是画面等于时间的函数，程序逐帧调用并截图合成。（`fact_0604f13291663f161a658e199e90bf481de67de8ec185ab0c65009d6c9a0656c`，`L48-L48`，现行）
- 浏览器渲染路线由无头Chrome逐帧截图成PNG，再由FFmpeg编码、混音并封装成mp4。（`fact_822d5e11a002a8bd9c21fbb1dd67e1eed3e6dd8d0aa3733caad0adb79a6b52db`，`L61-L61`，现行）
- 浏览器渲染路线把渲染当成编译，而不是实时播放，结果完全可预测。（`fact_d95538edf0df885a76301b2c3666574c4a9d1002d67b310df30f9fcb42868e93`，`L70-L70`，现行）
- 截至2026年11月，Remotion官方文档明确适配Claude Code、Codex、Kimi Code和OpenCode。（`fact_428e46e95864696d7a390666b0c61ded170f66b9dc5a8f60a5cbc87845378c2f`，`L87-L87`，现行）
- HyperFrames把为agent而生写进了产品定位。（`fact_a498debe541fb68d3ecec1c114096f65e2f6d0e333526a61055e77cb119f4b31`，`L87-L87`，现行）
- AI代码生成视频在相同代码、版本和输入下永远得到同一个视频。（`fact_5c838edc19e1bdee47d476b3a8b43ef7a11c5b2eb8ff9c51bce9ac6fa566a4e2`，`L93-L93`，现行）
- AI代码生成视频中的文字、数字和颜色都是变量，可通过循环批量生成。（`fact_7b7e1b41cfc380cc51a3c1ed386a2cdde3c1aa05f02164eccd4676ebda35ee52`，`L94-L94`，现行）
- AI代码生成视频支持局部修改，改标题字号只需改一行，其他元素不动。（`fact_3b5cb5e64488372e730a82f89ef146fba0c77a60d84cb5476d96e6a2fef1fc19`，`L95-L95`，现行）
- AI代码生成视频存在模型看不见结果、时序容易算错、长视频会失控和迭代要等渲染四个难点。（`fact_fa79fb97657f6214a8dc1bd65c6890206722adf4bc6c69c1bce0b10522bcaa85`，`L101-L101`，现行）
- 目前AI代码生成视频落地效果最好的是受约束的模板化生成，AI只负责填内容和选模板。（`fact_6540258ebc2f86e67f5b9286b89a69df2382bb800fd73e147ec6a7a1e63794d7`，`L106-L106`，现行）
- Remotion的原理是把视频视为会随时间变化的网页，用React组件和当前帧号决定画面。（`fact_66b67903bca45b2aeb126c28c50ca824742f026add664fc2e3b6fc4e695da7e6`，`L114-L114`，现行）
- HyperFrames是HeyGen开源的HTML到视频引擎，采用Apache-2.0协议免费，为AI agent设计。（`fact_33556ae33e0ca8e9f000c4116aefcaf197dc31847753bc84b9c7b43258c501f7`，`L131-L131`，现行）
- MoviePy是Python脚本化剪辑工具，适合处理已有素材，不是动画框架。（`fact_c0da2ede63e967e6ea70074bb822cc0445f585c87958e6ae1b5985dcc66adc26`，`L132-L132`，现行）
- FFmpeg负责底层编解码，上面所有工具最后都调用它。（`fact_d15e57ddc52a45f5c259d6970e0ce19ca467ab292378d461bbf00a084188f107`，`L133-L133`，现行）
- AI代码视频采用面向对象思维，先建对象再让对象属性随时间变化。（`fact_d37322735a5b0d7ed3ff48e7fcdd32d32d92cb0762ff7662636d57277e51f8a8`，`L139-L139`，现行）
- 视频生成模型采用面向过程思维，描述一段过程并输出一幕幕画面。（`fact_9e1bfb1afc29944251bd995c080797ef86f03381b3ed2d7b79cfb3f138fe27a7`，`L140-L140`，现行）
- AI代码视频完全可复现，可做到字节级一致。（`fact_223e214647ab96b077499935a3db1d103688fc07cb04178c85753f5f5c585e19`，`L185-L185`，现行）
- 视频生成模型基本不可复现，随机种子和模型版本都会影响结果。（`fact_385d2ac3577a787b48827811b542ffa9513751c3ecde898392b14dc3b2901aee`，`L185-L185`，现行）
- 视频生成模型在真实感上是强项，能生成人脸、街道、雨滴和光影。（`fact_c9227f99ff251ebfb60629a767ce25462b2fdccfa4e673c5e1524a9ba729f8c8`，`L186-L186`，现行）
- AI代码视频在真实感上是弱项，做不出真实人脸和复杂自然场景。（`fact_f78ef8fc179ce67e0cbf061f8c1d3848b61cfc79cd20dae4466daeb655a054e8`，`L186-L186`，现行）
- 实际生产中常把视频生成模型与代码拼接，用模型生成真实感空镜，用代码叠加数据图表和字幕，最后用FFmpeg合成。（`fact_d3bd5ba4a55f12c1493c7a309d1510c400ab6ff16d595accd0469878b4bd4b81`，`L207-L207`，现行）
- Remotion官方Skill的安装命令是npx skills add remotion-dev/skills。（`fact_7e84d066fabe9d74cf80fbd592f2de625615fc8208bc2bd3f40cbae3ba33d81c`，`L218-L218`，现行）
- 在示例提示词中，Remotion项目默认不渲染或导出MP4，仅在用户明确确认后执行最终视频渲染。（`fact_1ece534cf24871b1b1b048533e436a09e25a39ebc6a4e1194b3d6ee605f8912a`，`L239-L239`，现行）
- 音频处理提示词要求最终只输出audio.xxx、beats.json、lyrics.json和lyrics.txt四个文件。（`fact_ad9a27bf56efa07e8bf21ba4e10f024c3b0592b4ecf8c48b3533ab052c349298`，`L265-L265`，现行）
- 音频处理提示词要求所有时间统一使用秒并精确到毫秒。（`fact_59523727a62ac2c3432ce487026bdf053b7791f8784afebbcb84a71bd8a5e06f`，`L265-L265`，现行）
- 制作视频时最好提前准备1～2张角色参考图发给AI，以统一人物外观、服装和画风。（`fact_f97cd643e7010a25ef7af24a357406d25ada6e40213641a81eeca3ada843f23d`，`L270-L270`，现行）

## 相关

（暂无已核实的双链）

## 来源

- 原始文档：`ff_vibe-video_md_e9173dad`（`public/raw/firefly/ff_vibe-video_md_e9173dad.md`）
