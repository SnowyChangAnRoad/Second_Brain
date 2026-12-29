---
id: wiki_public_ff_firefly-tutorial-04-first-post_md_005830e3
title: Firefly 博客搭建教程（四）：写你的第一篇文章（编译）
source_type: wiki
source_path: firefly-tutorial-04-first-post.md
source_hash: sha256:ffc7d5271cbb04639e542bf33c69513911b956cf585a9c4baca056b1729af1ce
visibility: public
updated_at: '2026-11-07'
tags:
- 教程
- 博客
- Markdown
- Windows
status: active
supersedes: []
layer: wiki
summary: Firefly 没有后台管理界面，一篇文章就是一个 Markdown 文件，可通过脚手架命令或手动新建，并用 frontmatter 描述元信息。文章
  URL 由文件路径决定，草稿在本地预览可见但正式构建时排除，搜索索引只在完整构建后生成。
entities:
- Firefly
- Markdown
- Trae
- Pagefind
- Nginx
- Node
- pnpm
- Git
- Windows
- SSH
- GitHub
extra:
  m3:
    version: 1
    raw_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
    fingerprint: sha256:fdc097516364bbceca129af0c8e18006336cea4ccba9b5bbd0bb206366c1551a
    facts:
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - 文章创建
      - Firefly
      - 后台管理界面
      - 没有
      - Firefly 没有后台管理界面，一篇文章就是一个 Markdown 文件。
      - null
      - null
      - Firefly 没有后台管理界面，**一篇文章就是一个 Markdown 文件**。
      fact:
        fact_id: fact_8fe437e937797b0c970519bad1407449dff2f52a9049a1ce2f63ff0ba0875d66
        topic: 文章创建
        subject: Firefly
        predicate: 后台管理界面
        object: 没有
        statement: Firefly 没有后台管理界面，一篇文章就是一个 Markdown 文件。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: Firefly 没有后台管理界面，**一篇文章就是一个 Markdown 文件**。
        evidence_anchor: L4-L4
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.99
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - 文章创建
      - pnpm new-post my-first-post
      - 生成文件
      - src/content/posts/my-first-post.md
      - 在项目根目录执行 pnpm new-post my-first-post 会在 src/content/posts/ 下生成 my-first-post.md，并自动填好
        frontmatter 模板。
      - null
      - null
      - 它会在 `src/content/posts/` 下生成 `my-first-post.md`，并自动填好 frontmatter 模板。
      fact:
        fact_id: fact_9c71f2ec0c98fedc45b8206b197a3f1000a1cd00b09bf666d5662be907f3f597
        topic: 文章创建
        subject: pnpm new-post my-first-post
        predicate: 生成文件
        object: src/content/posts/my-first-post.md
        statement: 在项目根目录执行 pnpm new-post my-first-post 会在 src/content/posts/ 下生成
          my-first-post.md，并自动填好 frontmatter 模板。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: 它会在 `src/content/posts/` 下生成 `my-first-post.md`，并自动填好 frontmatter
          模板。
        evidence_anchor: L18-L18
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - 文章创建
      - 脚手架生成的 frontmatter
      - title 默认值
      - 文件名
      - 脚手架生成的 frontmatter 中 title 默认是文件名，需要改成真正的文章标题。
      - null
      - null
      - 生成后的 `title` 默认是文件名，记得改成真正的文章标题。
      fact:
        fact_id: fact_4c3ac8ed25fad02bb24272847238846e050a51c0f1988b45f42c961bb8b51cde
        topic: 文章创建
        subject: 脚手架生成的 frontmatter
        predicate: title 默认值
        object: 文件名
        statement: 脚手架生成的 frontmatter 中 title 默认是文件名，需要改成真正的文章标题。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: 生成后的 `title` 默认是文件名，记得改成真正的文章标题。
        evidence_anchor: L18-L18
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.97
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - 文章地址
      - 文章 URL
      - 决定因素
      - 文件路径
      - 文章 URL 由文件路径决定。
      - null
      - null
      - 文章 URL 由文件路径决定：
      fact:
        fact_id: fact_87014c8eed5266065c3908ee77f85a5e1b2352b0d942590f988a402714818469
        topic: 文章地址
        subject: 文章 URL
        predicate: 决定因素
        object: 文件路径
        statement: 文章 URL 由文件路径决定。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: 文章 URL 由文件路径决定：
        evidence_anchor: L26-L26
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.99
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - 文章地址
      - frontmatter 的 slug 字段
      - 对文章 URL 的影响
      - 不改变
      - frontmatter 里的 slug 字段不会改变文章 URL，它主要用于站内 Wiki Link 引用。
      - null
      - null
      - frontmatter 里的 `slug` 字段不会改变文章 URL，它主要用于站内 Wiki Link 引用。
      fact:
        fact_id: fact_462b20b5bfb19b9e99b25bca51cd4105371641616e3c58c70c1db470518694fa
        topic: 文章地址
        subject: frontmatter 的 slug 字段
        predicate: 对文章 URL 的影响
        object: 不改变
        statement: frontmatter 里的 slug 字段不会改变文章 URL，它主要用于站内 Wiki Link 引用。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: frontmatter 里的 `slug` 字段不会改变文章 URL，它主要用于站内 Wiki Link 引用。
        evidence_anchor: L39-L39
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - frontmatter
      - frontmatter 的 title 字段
      - 是否必填
      - 是
      - frontmatter 的 title 字段是必填的字符串字段。
      - null
      - null
      - '| `title` | 是 | 字符串 | 文章标题 |'
      fact:
        fact_id: fact_14139a899fee05f5300eca1714fd070b17a89400ecfb174526f71664e8adfb8f
        topic: frontmatter
        subject: frontmatter 的 title 字段
        predicate: 是否必填
        object: 是
        statement: frontmatter 的 title 字段是必填的字符串字段。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: '| `title` | 是 | 字符串 | 文章标题 |'
        evidence_anchor: L66-L66
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.97
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - frontmatter
      - frontmatter 的 published 字段
      - 是否必填
      - 是
      - frontmatter 的 published 字段是必填的日期字段，写成 2026-11-07 且不要加引号。
      - null
      - null
      - '| `published` | 是 | 日期 | 发布日期，写成 `2026-11-07`，**不要加引号** |'
      fact:
        fact_id: fact_a245c9d5c5ce2acca69556bd9e60b9354d991afaedee1247cef03347e08acfaa
        topic: frontmatter
        subject: frontmatter 的 published 字段
        predicate: 是否必填
        object: 是
        statement: frontmatter 的 published 字段是必填的日期字段，写成 2026-11-07 且不要加引号。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: '| `published` | 是 | 日期 | 发布日期，写成 `2026-11-07`，**不要加引号** |'
        evidence_anchor: L67-L67
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.97
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - frontmatter
      - frontmatter 的 draft 字段
      - true 的含义
      - 草稿
      - frontmatter 的 draft 字段为 true 时表示草稿，正式构建时会被排除。
      - null
      - null
      - '| `draft` | 否 | 布尔 | `true` 为草稿，正式构建时排除 |'
      fact:
        fact_id: fact_3b73e8e4ab644353a7bc0cd642e977b0ce701f12650826d7c582732761b1fd2f
        topic: frontmatter
        subject: frontmatter 的 draft 字段
        predicate: true 的含义
        object: 草稿
        statement: frontmatter 的 draft 字段为 true 时表示草稿，正式构建时会被排除。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: '| `draft` | 否 | 布尔 | `true` 为草稿，正式构建时排除 |'
        evidence_anchor: L71-L71
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.97
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - frontmatter
      - frontmatter 的 category 字段
      - 数量限制
      - 一个
      - 一篇文章只能有一个分类。
      - null
      - null
      - '| `category` | 否 | 字符串 | 分类，一篇文章只能有一个 |'
      fact:
        fact_id: fact_09ceba67f0e6e1dc4f13512f5d60c73521264698f9d81a4f0c47adda1c8ac71c
        topic: frontmatter
        subject: frontmatter 的 category 字段
        predicate: 数量限制
        object: 一个
        statement: 一篇文章只能有一个分类。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: '| `category` | 否 | 字符串 | 分类，一篇文章只能有一个 |'
        evidence_anchor: L72-L72
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.97
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - frontmatter
      - frontmatter 的 comment 字段
      - 默认值
      - 'true'
      - frontmatter 的 comment 字段默认值为 true。
      - null
      - null
      - '| `comment` | 否 | 布尔 | 是否允许评论，默认 `true` |'
      fact:
        fact_id: fact_eb2ed29266b5c7b0667e5677e13e9669923ff5e1edd17cd0c119f65e72be7e8f
        topic: frontmatter
        subject: frontmatter 的 comment 字段
        predicate: 默认值
        object: 'true'
        statement: frontmatter 的 comment 字段默认值为 true。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: '| `comment` | 否 | 布尔 | 是否允许评论，默认 `true` |'
        evidence_anchor: L80-L80
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.97
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - frontmatter
      - frontmatter 的 prevTitle、prevSlug、nextTitle、nextSlug 字段
      - 维护方式
      - 程序自动填写
      - prevTitle、prevSlug、nextTitle、nextSlug 由程序自动填写，不要手动改。
      - null
      - null
      - '`prevTitle`、`prevSlug`、`nextTitle`、`nextSlug` 是程序自动填写的，**不要手动改**。'
      fact:
        fact_id: fact_4919d05251784fdbb26b6f05701867afa6eadd3187cc46d61812c34cfc2a7671
        topic: frontmatter
        subject: frontmatter 的 prevTitle、prevSlug、nextTitle、nextSlug 字段
        predicate: 维护方式
        object: 程序自动填写
        statement: prevTitle、prevSlug、nextTitle、nextSlug 由程序自动填写，不要手动改。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: '`prevTitle`、`prevSlug`、`nextTitle`、`nextSlug` 是程序自动填写的，**不要手动改**。'
        evidence_anchor: L86-L86
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - frontmatter
      - frontmatter 的 published 字段
      - 加引号的后果
      - 构建报错
      - published 日期加引号会导致构建报错。
      - null
      - null
      - '**日期不要加引号。** 下面这种写法会导致构建报错：'
      fact:
        fact_id: fact_99f50f68d7dbd3c881f7915c369aa1ee04b77ed97e045a2201e3d0db8176b3d5
        topic: frontmatter
        subject: frontmatter 的 published 字段
        predicate: 加引号的后果
        object: 构建报错
        statement: published 日期加引号会导致构建报错。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: '**日期不要加引号。** 下面这种写法会导致构建报错：'
        evidence_anchor: L90-L90
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.96
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - frontmatter
      - frontmatter 的 title 字段
      - 含冒号时的写法
      - 必须加引号
      - 标题里有冒号时，title 必须加引号。
      - null
      - null
      - '**标题里有冒号时必须加引号：**'
      fact:
        fact_id: fact_18dfb10d1a4b499763f93e1b2887b5633c66dbc438fbf8e11252b84a51b57628
        topic: frontmatter
        subject: frontmatter 的 title 字段
        predicate: 含冒号时的写法
        object: 必须加引号
        statement: 标题里有冒号时，title 必须加引号。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: '**标题里有冒号时必须加引号：**'
        evidence_anchor: L102-L102
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.96
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - frontmatter
      - frontmatter
      - 分隔符要求
      - 开头和结尾各一条 ---
      - frontmatter 必须有开头和结尾的两条 ---，少一条会导致整段内容被当成正文或直接报错。
      - null
      - null
      - '**frontmatter 必须有开头和结尾的两条 `---`。** 少一条会导致整段内容被当成正文，或者直接报错。'
      fact:
        fact_id: fact_5d86703bb31c4d4fcbc560c64792611c4b8da852f6945a06042c4ba196a31b50
        topic: frontmatter
        subject: frontmatter
        predicate: 分隔符要求
        object: 开头和结尾各一条 ---
        statement: frontmatter 必须有开头和结尾的两条 ---，少一条会导致整段内容被当成正文或直接报错。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: '**frontmatter 必须有开头和结尾的两条 `---`。** 少一条会导致整段内容被当成正文，或者直接报错。'
        evidence_anchor: L108-L108
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.97
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - Markdown 正文
      - 文章标题
      - 决定字段
      - frontmatter 的 title
      - '文章标题由 frontmatter 的 title 决定，正文里不要再用 # 写一级标题。'
      - null
      - null
      - 文章标题由 frontmatter 的 `title` 决定，正文里不要再用 `#` 写一级标题。
      fact:
        fact_id: fact_553a5d765278ab6f7620092838dc27a4471216923fa3abc5970b531530673a93
        topic: Markdown 正文
        subject: 文章标题
        predicate: 决定字段
        object: frontmatter 的 title
        statement: '文章标题由 frontmatter 的 title 决定，正文里不要再用 # 写一级标题。'
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: 文章标题由 frontmatter 的 `title` 决定，正文里不要再用 `#` 写一级标题。
        evidence_anchor: L121-L121
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.97
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - Markdown 正文
      - Firefly
      - 换行插件
      - remark-breaks
      - Firefly 开启了 remark-breaks，单个换行会直接变成页面上的换行。
      - null
      - null
      - Firefly 开启了 `remark-breaks`，**单个换行会直接变成页面上的换行**。
      fact:
        fact_id: fact_a2c8af0e79da3b5da4523ebe7bcc943689d8a90cfe71f2fbdd9864ff05d15df3
        topic: Markdown 正文
        subject: Firefly
        predicate: 换行插件
        object: remark-breaks
        statement: Firefly 开启了 remark-breaks，单个换行会直接变成页面上的换行。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: Firefly 开启了 `remark-breaks`，**单个换行会直接变成页面上的换行**。
        evidence_anchor: L176-L176
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - 封面图
      - 封面图
      - 控制字段
      - frontmatter 的 image
      - 封面图由 frontmatter 的 image 字段控制，会显示在文章卡片和文章详情页。
      - null
      - null
      - 封面图由 frontmatter 的 `image` 字段控制，会显示在文章卡片和文章详情页。
      fact:
        fact_id: fact_6873c351172b1c8d5a034e50ba7cfad3652b47214c293ff668c11532811b4833
        topic: 封面图
        subject: 封面图
        predicate: 控制字段
        object: frontmatter 的 image
        statement: 封面图由 frontmatter 的 image 字段控制，会显示在文章卡片和文章详情页。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: 封面图由 frontmatter 的 `image` 字段控制，会显示在文章卡片和文章详情页。
        evidence_anchor: L186-L186
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - 封面图
      - public 绝对路径封面图
      - 是否压缩
      - 否
      - 使用 public 绝对路径写法的封面图不会被压缩。
      - null
      - null
      - '| `public` 绝对路径 | `/assets/images/covers/first.jpg` | 否 | 最省事，推荐新手 |'
      fact:
        fact_id: fact_b80f7344724e4c3223e851dcb39353f0faa4672f9ca42d01cb0559eec8b4eb4c
        topic: 封面图
        subject: public 绝对路径封面图
        predicate: 是否压缩
        object: 否
        statement: 使用 public 绝对路径写法的封面图不会被压缩。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: '| `public` 绝对路径 | `/assets/images/covers/first.jpg` | 否 |
          最省事，推荐新手 |'
        evidence_anchor: L192-L192
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - 封面图
      - src/assets 相对路径封面图
      - 是否压缩
      - 是
      - 使用 src/assets 相对路径写法的封面图会被压缩，构建会变慢但体积更小。
      - null
      - null
      - '| `src/assets` 相对路径 | `assets/images/covers/first.jpg` | 是 | 构建会变慢，但体积更小
        |'
      fact:
        fact_id: fact_bd1c86e031ff5f153fa23534739b7c33f464b0ba212a656236a40773254cec12
        topic: 封面图
        subject: src/assets 相对路径封面图
        predicate: 是否压缩
        object: 是
        statement: 使用 src/assets 相对路径写法的封面图会被压缩，构建会变慢但体积更小。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: '| `src/assets` 相对路径 | `assets/images/covers/first.jpg` |
          是 | 构建会变慢，但体积更小 |'
        evidence_anchor: L193-L193
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - 封面图
      - 随机封面
      - 启用配置
      - randomCoverImage.enable 改为 true
      - 使用随机封面需要把 image 写成 api，并把 src/config/coverImageConfig.ts 中的 randomCoverImage.enable
        改为 true。
      - null
      - null
      - 然后打开 `src/config/coverImageConfig.ts`，把 `randomCoverImage.enable` 改为 `true`。
      fact:
        fact_id: fact_408a534ac68f7aeb382bc06962b9e763dfea080c7a84862ab05582688c9f2fc4
        topic: 封面图
        subject: 随机封面
        predicate: 启用配置
        object: randomCoverImage.enable 改为 true
        statement: 使用随机封面需要把 image 写成 api，并把 src/config/coverImageConfig.ts 中的 randomCoverImage.enable
          改为 true。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: 然后打开 `src/config/coverImageConfig.ts`，把 `randomCoverImage.enable`
          改为 `true`。
        evidence_anchor: L214-L214
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.96
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - 封面图
      - 随机封面
      - 加载失败时的表现
      - 占位渐变色
      - 随机封面依赖第三方图片 API，加载失败时只显示占位渐变色。
      - null
      - null
      - 随机封面依赖第三方图片 API，加载失败时只显示占位渐变色。
      fact:
        fact_id: fact_17ca2fc366cccd486d0759ad7427c3b3ddd51b9ac41ae972b163c38ba3dbcb3f
        topic: 封面图
        subject: 随机封面
        predicate: 加载失败时的表现
        object: 占位渐变色
        statement: 随机封面依赖第三方图片 API，加载失败时只显示占位渐变色。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: 随机封面依赖第三方图片 API，加载失败时只显示占位渐变色。
        evidence_anchor: L216-L216
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.97
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - 草稿机制
      - pnpm dev 本地预览
      - 草稿可见性
      - 可见
      - pnpm dev 本地预览时草稿仍然可见，方便边写边看。
      - null
      - null
      - '| `pnpm dev` 本地预览 | 草稿仍然可见，方便边写边看 |'
      fact:
        fact_id: fact_4313f950a43b07249027e4bdcd239ae8fa8f737151645bcfe87f9b8e509d8964
        topic: 草稿机制
        subject: pnpm dev 本地预览
        predicate: 草稿可见性
        object: 可见
        statement: pnpm dev 本地预览时草稿仍然可见，方便边写边看。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: '| `pnpm dev` 本地预览 | 草稿仍然可见，方便边写边看 |'
        evidence_anchor: L234-L234
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.97
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - 草稿机制
      - pnpm build 正式构建
      - 草稿可见性
      - 不出现在任何页面
      - pnpm build 正式构建时草稿不会出现在任何页面。
      - null
      - null
      - '| `pnpm build` 正式构建 | 草稿不会出现在任何页面 |'
      fact:
        fact_id: fact_4daf0a4ca707e131962c349138bdc1f525f697c5b6902caa5ef78051715fd950
        topic: 草稿机制
        subject: pnpm build 正式构建
        predicate: 草稿可见性
        object: 不出现在任何页面
        statement: pnpm build 正式构建时草稿不会出现在任何页面。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: '| `pnpm build` 正式构建 | 草稿不会出现在任何页面 |'
        evidence_anchor: L235-L235
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.97
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - 草稿机制
      - 部署到线上
      - 草稿发布状态
      - 不会被发布
      - 部署到线上时草稿不会被发布。
      - null
      - null
      - '| 部署到线上 | 草稿不会被发布 |'
      fact:
        fact_id: fact_b98fa64ea33e3f4eb91f94d113b88fcfd788d8ee9f296c400bf034aabfd47d42
        topic: 草稿机制
        subject: 部署到线上
        predicate: 草稿发布状态
        object: 不会被发布
        statement: 部署到线上时草稿不会被发布。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: '| 部署到线上 | 草稿不会被发布 |'
        evidence_anchor: L236-L236
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.97
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - 分类
      - 文章分类
      - 留空时的归类
      - 未分类
      - 文章分类留空会归入“未分类”。
      - null
      - null
      - '- 留空会归入"未分类"'
      fact:
        fact_id: fact_5c977e6df4baa70fa95b01af98d93230082f4c0f70ffabb91a6a16cab7b616ae
        topic: 分类
        subject: 文章分类
        predicate: 留空时的归类
        object: 未分类
        statement: 文章分类留空会归入“未分类”。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: '- 留空会归入"未分类"'
        evidence_anchor: L253-L253
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.96
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - 标签
      - 文章标签
      - 建议数量
      - 2 到 4 个
      - 建议每篇文章使用 2 到 4 个标签，不要堆砌。
      - null
      - null
      - '- 建议每篇 2 到 4 个，不要堆砌'
      fact:
        fact_id: fact_16f1453836c0669b4bca47d719ac2486fc7ea1d1939bd9c71e48ce439fbfcf1f
        topic: 标签
        subject: 文章标签
        predicate: 建议数量
        object: 2 到 4 个
        statement: 建议每篇文章使用 2 到 4 个标签，不要堆砌。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: '- 建议每篇 2 到 4 个，不要堆砌'
        evidence_anchor: L264-L264
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - 归档
      - 归档
      - 分组方式
      - 按年份自动分组
      - 归档按年份自动分组，不需要任何配置。
      - null
      - null
      - 归档按年份自动分组，不需要任何配置。
      fact:
        fact_id: fact_14eae208fe5aaf716b82553eb6be33e2e43e9aea886063912292187e4891a2b1
        topic: 归档
        subject: 归档
        predicate: 分组方式
        object: 按年份自动分组
        statement: 归档按年份自动分组，不需要任何配置。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: 归档按年份自动分组，不需要任何配置。
        evidence_anchor: L268-L268
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.97
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - 搜索
      - 搜索
      - 索引生成时机
      - 完整构建后
      - 搜索使用 Pagefind，索引只在执行完整构建后生成。
      - null
      - null
      - 搜索使用 Pagefind，索引只在执行完整构建后生成：
      fact:
        fact_id: fact_d974955e1d44503400b7316783ce265bf0b8ec160c41565efb785ae2bd0965f7
        topic: 搜索
        subject: 搜索
        predicate: 索引生成时机
        object: 完整构建后
        statement: 搜索使用 Pagefind，索引只在执行完整构建后生成。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: 搜索使用 Pagefind，索引只在执行完整构建后生成：
        evidence_anchor: L283-L283
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - 搜索
      - pnpm dev 开发模式
      - 搜索文章结果
      - 搜索不到
      - pnpm dev 开发模式下搜索不到文章是正常现象。
      - null
      - null
      - '`pnpm dev` 开发模式下搜索不到文章是正常现象，不要在这里浪费时间排查。'
      fact:
        fact_id: fact_334e3ec336217483afdd362eb2fc56e8dde4969d2ab17a983b711899f2c2f850
        topic: 搜索
        subject: pnpm dev 开发模式
        predicate: 搜索文章结果
        object: 搜索不到
        statement: pnpm dev 开发模式下搜索不到文章是正常现象。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: '`pnpm dev` 开发模式下搜索不到文章是正常现象，不要在这里浪费时间排查。'
        evidence_anchor: L289-L289
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.97
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - 示例文章清理
      - src/content/spec/
      - 删除限制
      - 不要动
      - 清理示例文章时只删 src/content/posts/ 下的文件，不要动 src/content/spec/。
      - null
      - null
      - '- 只删 `src/content/posts/` 下的文件，不要动 `src/content/spec/`（关于页还在那里）。'
      fact:
        fact_id: fact_6158c48d77e9b0e2e5dcaf0bd28c30758b876fb2de3ffbcdb338d3537681fabb
        topic: 示例文章清理
        subject: src/content/spec/
        predicate: 删除限制
        object: 不要动
        statement: 清理示例文章时只删 src/content/posts/ 下的文件，不要动 src/content/spec/。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: '- 只删 `src/content/posts/` 下的文件，不要动 `src/content/spec/`（关于页还在那里）。'
        evidence_anchor: L302-L302
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.97
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - 示例文章清理
      - 删除示例文章
      - 需要重新构建
      - 是
      - 删除示例文章后需要重新构建，线上才会同步。
      - null
      - null
      - '- 删除后需要重新构建，线上才会同步。'
      fact:
        fact_id: fact_4467dca6328b1c67d518251971a07d09a101b725dace90f2f0dccf302c6cf1ce
        topic: 示例文章清理
        subject: 删除示例文章
        predicate: 需要重新构建
        object: 是
        statement: 删除示例文章后需要重新构建，线上才会同步。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: '- 删除后需要重新构建，线上才会同步。'
        evidence_anchor: L303-L303
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.96
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - 常见问题
      - 构建报 Required
      - 原因
      - 缺少 title 或 published
      - 构建报 Required 的原因是缺少 title 或 published 字段。
      - null
      - null
      - '| 构建报 `Required` | 缺少 `title` 或 `published` | 补齐必填字段 |'
      fact:
        fact_id: fact_09764be4b90d22bd362b1d3ac78faf4ebaa4282e8531f55cd75538387d346eee
        topic: 常见问题
        subject: 构建报 Required
        predicate: 原因
        object: 缺少 title 或 published
        statement: 构建报 Required 的原因是缺少 title 或 published 字段。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: '| 构建报 `Required` | 缺少 `title` 或 `published` | 补齐必填字段 |'
        evidence_anchor: L316-L316
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.96
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - 常见问题
      - 文章地址出现 %E4%...
      - 原因
      - 文件名用了中文
      - 文章地址变成一串 %E4%... 的原因是文件名用了中文。
      - null
      - null
      - '| 文章地址变成一串 `%E4%...` | 文件名用了中文 | 改文件名，用英文小写加连字符 |'
      fact:
        fact_id: fact_7e3abcd4b8b53b7f5d1528f7aa3d7c46959b952e7c7d87eec53d1621bb82dfda
        topic: 常见问题
        subject: 文章地址出现 %E4%...
        predicate: 原因
        object: 文件名用了中文
        statement: 文章地址变成一串 %E4%... 的原因是文件名用了中文。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: '| 文章地址变成一串 `%E4%...` | 文件名用了中文 | 改文件名，用英文小写加连字符 |'
        evidence_anchor: L318-L318
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.96
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    - identity:
      - ff_firefly-tutorial-04-first-post_md_005830e3
      - 常见问题
      - 首页顺序
      - 排序依据
      - 日期或置顶
      - 首页顺序按日期排序，或受 pinned 置顶设置影响。
      - null
      - null
      - '| 首页顺序不对 | 按日期排序，或设置了置顶 | 检查 `published` 和 `pinned` |'
      fact:
        fact_id: fact_41bd0b2c97f71208bf8362c1e6da55c00eb413cf884814b4e4411ce64c5493d1
        topic: 常见问题
        subject: 首页顺序
        predicate: 排序依据
        object: 日期或置顶
        statement: 首页顺序按日期排序，或受 pinned 置顶设置影响。
        visibility: public
        source_doc_id: ff_firefly-tutorial-04-first-post_md_005830e3
        evidence_quote: '| 首页顺序不对 | 按日期排序，或设置了置顶 | 检查 `published` 和 `pinned` |'
        evidence_anchor: L322-L322
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.94
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:31:42+00:00'
        updated_at: '2026-12-29T08:31:42+00:00'
    reviews: []
---

## 摘要

Firefly 没有后台管理界面，一篇文章就是一个 Markdown 文件，可通过脚手架命令或手动新建，并用 frontmatter 描述元信息。文章 URL 由文件路径决定，草稿在本地预览可见但正式构建时排除，搜索索引只在完整构建后生成。

## 主张

- Firefly 没有后台管理界面，一篇文章就是一个 Markdown 文件。（`fact_8fe437e937797b0c970519bad1407449dff2f52a9049a1ce2f63ff0ba0875d66`，`L4-L4`，现行）
- 在项目根目录执行 pnpm new-post my-first-post 会在 src/content/posts/ 下生成 my-first-post.md，并自动填好 frontmatter 模板。（`fact_9c71f2ec0c98fedc45b8206b197a3f1000a1cd00b09bf666d5662be907f3f597`，`L18-L18`，现行）
- 脚手架生成的 frontmatter 中 title 默认是文件名，需要改成真正的文章标题。（`fact_4c3ac8ed25fad02bb24272847238846e050a51c0f1988b45f42c961bb8b51cde`，`L18-L18`，现行）
- 文章 URL 由文件路径决定。（`fact_87014c8eed5266065c3908ee77f85a5e1b2352b0d942590f988a402714818469`，`L26-L26`，现行）
- frontmatter 里的 slug 字段不会改变文章 URL，它主要用于站内 Wiki Link 引用。（`fact_462b20b5bfb19b9e99b25bca51cd4105371641616e3c58c70c1db470518694fa`，`L39-L39`，现行）
- frontmatter 的 title 字段是必填的字符串字段。（`fact_14139a899fee05f5300eca1714fd070b17a89400ecfb174526f71664e8adfb8f`，`L66-L66`，现行）
- frontmatter 的 published 字段是必填的日期字段，写成 2026-11-07 且不要加引号。（`fact_a245c9d5c5ce2acca69556bd9e60b9354d991afaedee1247cef03347e08acfaa`，`L67-L67`，现行）
- frontmatter 的 draft 字段为 true 时表示草稿，正式构建时会被排除。（`fact_3b73e8e4ab644353a7bc0cd642e977b0ce701f12650826d7c582732761b1fd2f`，`L71-L71`，现行）
- 一篇文章只能有一个分类。（`fact_09ceba67f0e6e1dc4f13512f5d60c73521264698f9d81a4f0c47adda1c8ac71c`，`L72-L72`，现行）
- frontmatter 的 comment 字段默认值为 true。（`fact_eb2ed29266b5c7b0667e5677e13e9669923ff5e1edd17cd0c119f65e72be7e8f`，`L80-L80`，现行）
- prevTitle、prevSlug、nextTitle、nextSlug 由程序自动填写，不要手动改。（`fact_4919d05251784fdbb26b6f05701867afa6eadd3187cc46d61812c34cfc2a7671`，`L86-L86`，现行）
- published 日期加引号会导致构建报错。（`fact_99f50f68d7dbd3c881f7915c369aa1ee04b77ed97e045a2201e3d0db8176b3d5`，`L90-L90`，现行）
- 标题里有冒号时，title 必须加引号。（`fact_18dfb10d1a4b499763f93e1b2887b5633c66dbc438fbf8e11252b84a51b57628`，`L102-L102`，现行）
- frontmatter 必须有开头和结尾的两条 ---，少一条会导致整段内容被当成正文或直接报错。（`fact_5d86703bb31c4d4fcbc560c64792611c4b8da852f6945a06042c4ba196a31b50`，`L108-L108`，现行）
- 文章标题由 frontmatter 的 title 决定，正文里不要再用 # 写一级标题。（`fact_553a5d765278ab6f7620092838dc27a4471216923fa3abc5970b531530673a93`，`L121-L121`，现行）
- Firefly 开启了 remark-breaks，单个换行会直接变成页面上的换行。（`fact_a2c8af0e79da3b5da4523ebe7bcc943689d8a90cfe71f2fbdd9864ff05d15df3`，`L176-L176`，现行）
- 封面图由 frontmatter 的 image 字段控制，会显示在文章卡片和文章详情页。（`fact_6873c351172b1c8d5a034e50ba7cfad3652b47214c293ff668c11532811b4833`，`L186-L186`，现行）
- 使用 public 绝对路径写法的封面图不会被压缩。（`fact_b80f7344724e4c3223e851dcb39353f0faa4672f9ca42d01cb0559eec8b4eb4c`，`L192-L192`，现行）
- 使用 src/assets 相对路径写法的封面图会被压缩，构建会变慢但体积更小。（`fact_bd1c86e031ff5f153fa23534739b7c33f464b0ba212a656236a40773254cec12`，`L193-L193`，现行）
- 使用随机封面需要把 image 写成 api，并把 src/config/coverImageConfig.ts 中的 randomCoverImage.enable 改为 true。（`fact_408a534ac68f7aeb382bc06962b9e763dfea080c7a84862ab05582688c9f2fc4`，`L214-L214`，现行）
- 随机封面依赖第三方图片 API，加载失败时只显示占位渐变色。（`fact_17ca2fc366cccd486d0759ad7427c3b3ddd51b9ac41ae972b163c38ba3dbcb3f`，`L216-L216`，现行）
- pnpm dev 本地预览时草稿仍然可见，方便边写边看。（`fact_4313f950a43b07249027e4bdcd239ae8fa8f737151645bcfe87f9b8e509d8964`，`L234-L234`，现行）
- pnpm build 正式构建时草稿不会出现在任何页面。（`fact_4daf0a4ca707e131962c349138bdc1f525f697c5b6902caa5ef78051715fd950`，`L235-L235`，现行）
- 部署到线上时草稿不会被发布。（`fact_b98fa64ea33e3f4eb91f94d113b88fcfd788d8ee9f296c400bf034aabfd47d42`，`L236-L236`，现行）
- 文章分类留空会归入“未分类”。（`fact_5c977e6df4baa70fa95b01af98d93230082f4c0f70ffabb91a6a16cab7b616ae`，`L253-L253`，现行）
- 建议每篇文章使用 2 到 4 个标签，不要堆砌。（`fact_16f1453836c0669b4bca47d719ac2486fc7ea1d1939bd9c71e48ce439fbfcf1f`，`L264-L264`，现行）
- 归档按年份自动分组，不需要任何配置。（`fact_14eae208fe5aaf716b82553eb6be33e2e43e9aea886063912292187e4891a2b1`，`L268-L268`，现行）
- 搜索使用 Pagefind，索引只在执行完整构建后生成。（`fact_d974955e1d44503400b7316783ce265bf0b8ec160c41565efb785ae2bd0965f7`，`L283-L283`，现行）
- pnpm dev 开发模式下搜索不到文章是正常现象。（`fact_334e3ec336217483afdd362eb2fc56e8dde4969d2ab17a983b711899f2c2f850`，`L289-L289`，现行）
- 清理示例文章时只删 src/content/posts/ 下的文件，不要动 src/content/spec/。（`fact_6158c48d77e9b0e2e5dcaf0bd28c30758b876fb2de3ffbcdb338d3537681fabb`，`L302-L302`，现行）
- 删除示例文章后需要重新构建，线上才会同步。（`fact_4467dca6328b1c67d518251971a07d09a101b725dace90f2f0dccf302c6cf1ce`，`L303-L303`，现行）
- 构建报 Required 的原因是缺少 title 或 published 字段。（`fact_09764be4b90d22bd362b1d3ac78faf4ebaa4282e8531f55cd75538387d346eee`，`L316-L316`，现行）
- 文章地址变成一串 %E4%... 的原因是文件名用了中文。（`fact_7e3abcd4b8b53b7f5d1528f7aa3d7c46959b952e7c7d87eec53d1621bb82dfda`，`L318-L318`，现行）
- 首页顺序按日期排序，或受 pinned 置顶设置影响。（`fact_41bd0b2c97f71208bf8362c1e6da55c00eb413cf884814b4e4411ce64c5493d1`，`L322-L322`，现行）

## 相关

（暂无已核实的双链）

## 来源

- 原始文档：`ff_firefly-tutorial-04-first-post_md_005830e3`（`public/raw/firefly/ff_firefly-tutorial-04-first-post_md_005830e3.md`）
