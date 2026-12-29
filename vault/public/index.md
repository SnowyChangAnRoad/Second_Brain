# public 知识库目录

> 由 `ingest` 确定性生成，请勿手工编辑。

## wiki

### wiki

- [我的名字（编译）](wiki/wiki_public_ff_call-my-name_md_07c8e87e.md) · `wiki_public_ff_call-my-name_md_07c8e87e` · 2026-12-03 · active · 作者自述从小不喜欢自己的名字，认为它难写、无语义且常被读错或写错，因此面对陌生人时不知如何介绍称呼；上大学一年多后，作者与打球的朋友之间也几乎没有称呼，并希望找到一个自己喜欢、别人也愿意用来称呼自己的名字。
- [上下文工程入门：往窗口里塞最有用的内容（编译）](wiki/wiki_public_ff_context-engineering_md_f0493fc7.md) · `wiki_public_ff_context-engineering_md_f0493fc7` · 2026-11-29 · active · 文章介绍上下文工程的概念及其必要性，说明 context rot 会使长窗口中的信息召回能力下降，并讨论系统提示、工具、示例和消息历史等有效上下文的组成，以及预取与即时取、write/select/compress/isolate 四类管理
- [人在面对巨大的幸福会突然变得胆怯（编译）](wiki/wiki_public_ff_courage-and-happiness_md_fb00c487.md) · `wiki_public_ff_courage-and-happiness_md_fb00c487` · 2026-10-09 · active · 文章围绕“人在面对巨大的幸福会突然变得胆怯，抓住幸福比忍耐痛苦更需要勇气”展开分析，认为胆怯源于害怕失去幸福和长期不幸福带来的不配得感，而抓住幸福需要主动作为；作者提出通过减轻对世俗幸福的滤镜、保持自我认同、把日常过得充实来积累勇气，同时承
- [开发日志（编译）](wiki/wiki_public_ff_dev-log_md_8a7169a3.md) · `wiki_public_ff_dev-log_md_8a7169a3` · 2026-12-23 · active · 开发日志记录了博客从使用 Trae 搭建 FastAPI 动态框架、部署到云服务器，到迁移至 Firefly 模板和 Astro 7 静态框架的过程，并记录了相册、AI 对话、评论、访问统计、域名切换及 Umami 机器人清理等功能的调整。
- [Firefly 博客搭建教程（一）：准备工作（编译）](wiki/wiki_public_ff_firefly-tutorial-01-prepare_md_2be2cfd9.md) · `wiki_public_ff_firefly-tutorial-01-prepare_md_2be2cfd9` · 2026-11-07 · active · 这是一篇面向 Windows 用户的 Firefly 静态博客模板搭建教程第一篇，介绍准备工作：确认系统与网络条件、注册 GitHub 账号、安装 Git、Node.js、pnpm 和 Trae，并逐条验证环境。文中说明项目要求 Node.
- [Firefly 博客搭建教程（二）：拿到模板并本地跑起来（编译）](wiki/wiki_public_ff_firefly-tutorial-02-template_md_5f52620e.md) · `wiki_public_ff_firefly-tutorial-02-template_md_5f52620e` · 2026-11-07 · active · 本文介绍如何获取 Firefly 静态博客模板并在本地运行：可通过 Fork 后浅克隆、直接克隆官方仓库或下载 ZIP 获取模板，使用 pnpm 安装依赖并启动本地预览。Firefly 基于 Astro 和 Svelte，项目只支持 pnp
- [Firefly 博客搭建教程（三）：改成你的博客（编译）](wiki/wiki_public_ff_firefly-tutorial-03-customize_md_9f9e9e3f.md) · `wiki_public_ff_firefly-tutorial-03-customize_md_9f9e9e3f` · 2026-11-07 · active · 本文介绍如何通过修改 Firefly 模板的配置文件，将站点身份、个人信息、导航栏、侧边栏、关于页、favicon 和导航栏 Logo 替换为自己的内容，并给出本地验证与构建检查步骤。所有改动均在本地进行，不影响线上。
- [Firefly 博客搭建教程（四）：写你的第一篇文章（编译）](wiki/wiki_public_ff_firefly-tutorial-04-first-post_md_005830e3.md) · `wiki_public_ff_firefly-tutorial-04-first-post_md_005830e3` · 2026-11-07 · active · Firefly 没有后台管理界面，一篇文章就是一个 Markdown 文件，可通过脚手架命令或手动新建，并用 frontmatter 描述元信息。文章 URL 由文件路径决定，草稿在本地预览可见但正式构建时排除，搜索索引只在完整构建后生成。
- [Firefly 博客搭建教程（五）：部署上线：云服务器 + Nginx（编译）](wiki/wiki_public_ff_firefly-tutorial-05-deploy-server_md_c5f103d0.md) · `wiki_public_ff_firefly-tutorial-05-deploy-server_md_c5f103d0` · 2026-11-07 · active · 本文介绍 Firefly 博客的第一条部署路线：购买云服务器，在服务器上安装 Git、Node.js 22、pnpm 和 Nginx，拉取并构建代码，配置 Nginx 后通过公网 IP 访问站点。文中还说明了相册与音乐资源上传、日常更新、备
- [Firefly 博客搭建教程（六）：免费的部署（编译）](wiki/wiki_public_ff_firefly-tutorial-06-deploy-free_md_dad0b58e.md) · `wiki_public_ff_firefly-tutorial-06-deploy-free_md_dad0b58e` · 2026-11-07 · active · 文章介绍 Firefly 博客的免费部署方案：将 GitHub 仓库交给 Vercel 或 Cloudflare Pages 自动构建并发布，无需自购服务器；需先确认 site_url、把相册和音乐资源提交进 Git 并本地构建通过，部署后
- [Firefly 博客搭建教程（七）：进阶（按需选学）（编译）](wiki/wiki_public_ff_firefly-tutorial-07-advanced_md_78cd29d1.md) · `wiki_public_ff_firefly-tutorial-07-advanced_md_78cd29d1` · 2026-11-07 · active · 本文是 Firefly 博客搭建教程的进阶可选功能合集，介绍绑定域名与启用 HTTPS、相册、本地音乐播放器、评论系统与访问统计、背景壁纸、字体和特效等配置方法，并给出统一验证与检查清单。
- [Firefly 博客搭建教程（八）：常见问题 FAQ（编译）](wiki/wiki_public_ff_firefly-tutorial-08-faq_md_449398c7.md) · `wiki_public_ff_firefly-tutorial-08-faq_md_449398c7` · 2026-11-07 · active · 这是 Firefly 博客搭建系列教程的最后一篇 FAQ，按现象整理了排查顺序、安装依赖、本地预览、构建失败、404 与样式图片问题、文章与搜索、字体下载、部署、域名 HTTPS、相册误删恢复及求助信息等常见问题。文中强调线上不生效多因未重
- [从“会说话”到“能干活”—— Agent 是什么（编译）](wiki/wiki_public_ff_from-chatgpt-to-agent_md_fdaf6f9b.md) · `wiki_public_ff_from-chatgpt-to-agent_md_fdaf6f9b` · 2026-12-07 · active · 文章从大模型只能输出文字、无法直接执行任务出发，说明 Agent 是能自主感知环境、调用工具、循环推理并完成复杂目标的系统，并拆解其 LLM、工具、记忆、规划与循环控制等模块，比较 ReAct 与 Plan-and-Execute，介绍工具
- [仪式感，还是消费主义？（编译）](wiki/wiki_public_ff_gift_or_onsumerism_md_1eb269d9.md) · `wiki_public_ff_gift_or_onsumerism_md_1eb269d9` · 2026-11-06 · active · 文章讨论恋爱中的仪式感与消费主义，认为送礼是否属于消费主义陷阱取决于动机，而非节日或礼物本身；反对以反消费主义为名拒绝一切节日和礼物，同时主张区分生造节日与传统节日，并强调仪式感应是双向的。文末说明文章由笔者提供思路、DeepSeek代工后
- [你好，世界（编译）](wiki/wiki_public_ff_hello-world_md_62471b2d.md) · `wiki_public_ff_hello-world_md_62471b2d` · 2026-08-22 · active · 这是一篇个人博客介绍，说明博客支持浏览文章、在 /chat 页面与大模型多轮对话及文章永久链接，并列出后端、数据库和大模型所用技术；发布新文章只需在 posts/ 目录新增 .md 文件，无需重新部署。
- [《P(doom)》歌词解析——AGI的神话与末日恐惧（编译）](wiki/wiki_public_ff_p-doom_md_65c6153c.md) · `wiki_public_ff_p-doom_md_65c6153c` · 2026-12-12 · active · 文章解析歌曲《P(doom)》的歌词，逐句介绍其中涉及的人工智能概念、典故与思想实验，并附作者对AI发展、P(doom)和就业焦虑的个人看法。
- [2020年的严寒（编译）](wiki/wiki_public_ff_pandemic-memories_md_bc95a42c.md) · `wiki_public_ff_pandemic-memories_md_bc95a42c` · 2026-08-23 · active · 作者回忆了2019年前的小学时光、2020年初疫情开始后的网课与初中生活、2022年末高一上学期疫情集中爆发时的经历，以及2025年接触AI后面对专业选择和经济下行的焦虑。文中还提到发烧时体温枪测得42.9℃。
- [个人视频作品集（编译）](wiki/wiki_public_ff_personal-video-work_md_1f5360f0.md) · `wiki_public_ff_personal-video-work_md_1f5360f0` · 2026-09-01 · active · 正文仅列出五个 Bilibili 视频嵌入标识，未提供其他说明。
- [严冬已至（编译）](wiki/wiki_public_ff_the-cold-winter_md_5b755ddf.md) · `wiki_public_ff_the-cold-winter_md_5b755ddf` · 2026-12-08 · active · 作者回顾去年十一月因骑车摔伤膝盖而长期宅在宿舍、停止跑步并陷入阴郁的冬天，又记录今年十月和十二月面对寒冷与迷茫时，仍能通过做有意义的事、产出成果和亲友的关爱坚定前行。
- [AI如何用代码制作视频？（编译）](wiki/wiki_public_ff_vibe-video_md_e9173dad.md) · `wiki_public_ff_vibe-video_md_e9173dad` · 2026-11-28 · active · 文章解释AI代码视频生成的基本原理：大模型根据自然语言需求编写代码，程序逐帧渲染并编码成视频；并比较其与视频生成模型在对象属性控制、可复现性和适用场景上的差异，最后给出使用WorkBuddy、Remotion等工具制作音乐MV的示例。

## raw

### firefly

- [我的名字](raw/firefly/ff_call-my-name_md_07c8e87e.md) · `ff_call-my-name_md_07c8e87e` · 2026-12-03 · active · ……
- [上下文工程入门：往窗口里塞最有用的内容](raw/firefly/ff_context-engineering_md_f0493fc7.md) · `ff_context-engineering_md_f0493fc7` · 2026-11-29 · active · 面向初学者介绍上下文工程，初步讲解上下文工程是什么、怎么做。
- [人在面对巨大的幸福会突然变得胆怯](raw/firefly/ff_courage-and-happiness_md_fb00c487.md) · `ff_courage-and-happiness_md_fb00c487` · 2026-10-09 · active · 一篇作文：人在面对巨大的幸福会突然变得胆怯，抓住幸福比忍耐痛苦更需要勇气。
- [开发日志](raw/firefly/ff_dev-log_md_8a7169a3.md) · `ff_dev-log_md_8a7169a3` · 2026-12-23 · active · 这是我的开发日志，记录本项目的开发过程
- [Firefly 博客搭建教程（一）：准备工作](raw/firefly/ff_firefly-tutorial-01-prepare_md_2be2cfd9.md) · `ff_firefly-tutorial-01-prepare_md_2be2cfd9` · 2026-11-07 · active · 面向 Windows 用户的零基础准备篇：注册 GitHub、安装 Git、Node.js 22、pnpm 和 Trae，并逐条验证环境是否可用。
- [Firefly 博客搭建教程（二）：拿到模板并本地跑起来](raw/firefly/ff_firefly-tutorial-02-template_md_5f52620e.md) · `ff_firefly-tutorial-02-template_md_5f52620e` · 2026-11-07 · active · Fork 官方仓库、浅克隆到本地、安装依赖并启动开发服务器。做完这一篇，你的电脑上会出现一个可以实时预览的博客。
- [Firefly 博客搭建教程（三）：改成你的博客](raw/firefly/ff_firefly-tutorial-03-customize_md_9f9e9e3f.md) · `ff_firefly-tutorial-03-customize_md_9f9e9e3f` · 2026-11-07 · active · 把模板里的示例身份信息全部换成你自己的：站点标题、描述、主题色、头像、签名、导航栏、侧边栏、关于页和 favicon。
- [Firefly 博客搭建教程（四）：写你的第一篇文章](raw/firefly/ff_firefly-tutorial-04-first-post_md_005830e3.md) · `ff_firefly-tutorial-04-first-post_md_005830e3` · 2026-11-07 · active · 从新建 Markdown 文件到让文章出现在首页、分类、标签、归档和搜索里：逐字段讲清 frontmatter，并掌握常用的 Markdown 写法与封面图配置。
- [Firefly 博客搭建教程（五）：部署上线：云服务器 + Nginx](raw/firefly/ff_firefly-tutorial-05-deploy-server_md_c5f103d0.md) · `ff_firefly-tutorial-05-deploy-server_md_c5f103d0` · 2026-11-07 · active · 面向 Windows 用户的云服务器部署全流程：买服务器、SSH 登录、安装 Node/pnpm/Nginx、拉代码构建、配置 Nginx、验收、日常更新、备份回滚。
- [Firefly 博客搭建教程（六）：免费的部署](raw/firefly/ff_firefly-tutorial-06-deploy-free_md_dad0b58e.md) · `ff_firefly-tutorial-06-deploy-free_md_dad0b58e` · 2026-11-07 · active · 不买服务器也能上线：用 Vercel 或 Cloudflare Pages 做免费托管。包含部署前准备、完整操作步骤、验收清单、日常更新和免费方案的坑。
- [Firefly 博客搭建教程（七）：进阶（按需选学）](raw/firefly/ff_firefly-tutorial-07-advanced_md_78cd29d1.md) · `ff_firefly-tutorial-07-advanced_md_78cd29d1` · 2026-11-07 · active · 可选功能合集：绑定域名与 HTTPS、相册、本地音乐、评论与统计、背景壁纸、字体和特效开关。挑需要的章节看即可。
- [Firefly 博客搭建教程（八）：常见问题 FAQ](raw/firefly/ff_firefly-tutorial-08-faq_md_449398c7.md) · `ff_firefly-tutorial-08-faq_md_449398c7` · 2026-11-07 · active · 搭建过程中最常见的报错与异常汇总：安装、构建、404、样式错乱、图片 403、搜索无结果、字体下载失败、部署与相册恢复。
- [从“会说话”到“能干活”—— Agent 是什么](raw/firefly/ff_from-chatgpt-to-agent_md_fdaf6f9b.md) · `ff_from-chatgpt-to-agent_md_fdaf6f9b` · 2026-12-07 · active · 从“LLM 只会输出 token”这个结构性短板出发，拆开 Agent 的四个模块与一个闭环，讲清 ReAct 与 Plan-and-Execute 的取舍、工具调用背后的训练方式，并给出一条从零手写循环到能落地小项目的路径。
- [仪式感，还是消费主义？](raw/firefly/ff_gift_or_onsumerism_md_1eb269d9.md) · `ff_gift_or_onsumerism_md_1eb269d9` · 2026-11-06 · active · 关于恋爱关系中，节日送礼、仪式感与消费主义的思考
- [你好，世界](raw/firefly/ff_hello-world_md_62471b2d.md) · `ff_hello-world_md_62471b2d` · 2026-08-22 · active · 这是本博客的第一篇示例文章，演示 Markdown 各类元素。
- [《P(doom)》歌词解析——AGI的神话与末日恐惧](raw/firefly/ff_p-doom_md_65c6153c.md) · `ff_p-doom_md_65c6153c` · 2026-12-12 · active · 本文对海外热门AI-mv《P(doom)》的歌词进行解析，并记录了一些个人看法
- [2020年的严寒](raw/firefly/ff_pandemic-memories_md_bc95a42c.md) · `ff_pandemic-memories_md_bc95a42c` · 2026-08-23 · active · 个人对疫情时代的一些回忆记录
- [个人视频作品集](raw/firefly/ff_personal-video-work_md_1f5360f0.md) · `ff_personal-video-work_md_1f5360f0` · 2026-09-01 · active · 本人的视频作品集，在本文中汇总，以bilibili视频卡片的形式呈现
- [严冬已至](raw/firefly/ff_the-cold-winter_md_5b755ddf.md) · `ff_the-cold-winter_md_5b755ddf` · 2026-12-08 · active · ——
- [AI如何用代码制作视频？](raw/firefly/ff_vibe-video_md_e9173dad.md) · `ff_vibe-video_md_e9173dad` · 2026-11-28 · active · 讲解AI代码生成视频原理，给出一个可以快速上手的例子。
