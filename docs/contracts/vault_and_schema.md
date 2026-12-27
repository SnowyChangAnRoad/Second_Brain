# 数据契约：Markdown Vault 规范、中间文档模型与 SQLite Schema

> **版本**：v1.0（M1.1 定稿）  
> **维护者**：`[强]`（架构/契约角色）  
> **配套文件**：[schema.sql](./schema.sql) ｜ [models.py](../../src/second_brain/models.py)  
> **变更纪律**：`[弱]` 严禁擅自修改本契约、`schema.sql` 或 `models.py` 的字段名、枚举值、表结构与 `visibility` 隔离语义。如需调整，请先停下并升级回 `[强]` 评审。

---

## 一、真源原则与 Vault 目录布局

**核心不变量**：`vault/` 中的 Markdown 文件是**唯一真源（Source of Truth）**；`data/brain.db` 是**可随时删除并全量重建的派生索引**。

```text
vault/
├── public/                        # visibility = "public"（可进入开源 Demo 与未来博客分身）
│   ├── raw/                       # 只读原料（仅由适配器写入，严禁 LLM / ingest 修改）
│   │   └── firefly/               # Firefly 公开博客标准化副本
│   ├── wiki/                      # 编译生成的概念页 / 摘要页 / 主题页
│   ├── index.md                   # 确定性生成的公开目录索引
│   └── log.md                     # 只追加（append-only）的公开操作日志
└── private/                       # visibility = "private"（已 .gitignore，严禁入 Git）
    ├── raw/                       # 只读原料（仅由适配器写入）
    │   ├── plan/                  # 学习计划工作区
    │   └── trilium/               # Trilium 只读副本白名单分支导出
    ├── wiki/                      # 编译生成的私有 wiki 页
    ├── index.md                   # 确定性生成的私有目录索引
    └── log.md                     # 只追加的私有操作日志
```

### 不可变与写入规则
1. **原始数据源只读**：适配器绝不修改 Firefly、学习计划或 Trilium 原始路径下的任何文件。Trilium 必须先复制到 `data/snapshots/trilium_backup.db` 后再以 SQLite `mode=ro` 打开。
2. **`raw/` 不可被编译改写**：`ingest`、LLM、`lint` 均不得改写 `vault/*/raw/`；仅对应适配器可创建副本，已有副本仅在规范化正文或有效元数据发生变化时更新。有效元数据指映射到 Vault frontmatter 的规范化字段值（如标题、标签、状态和来源更新时间），不包括 YAML 排版、未映射字段或本次运行时间。两者均未变时跳过写入。
3. **文件编码与换行**：所有写入 `vault/` 的 Markdown 统一使用 **UTF-8（无 BOM）** 与 **LF (`\n`)** 换行。
4. **Windows 文件名安全**：文件名禁用 `<>:"/\|?*` 与结尾空格/句点，建议以规范化 ASCII `id` 或安全 slug 命名，单段文件名长度不超过 120 字符。

---

## 二、标准 YAML Frontmatter 规范

每个位于 `vault/{scope}/{raw,wiki}/` 的 `.md` 文件顶部**必须**包含 YAML Frontmatter，核心 10 字段锁死如下：

| 字段 | 类型 | 必填 | 说明与约束 |
|---|---|---|---|
| `id` | `str` | 是 | 全局唯一、稳定、幂等的文档 ID，仅允许 `[a-z0-9_-]`（小写 ASCII） |
| `title` | `str` | 是 | 人类可读标题（可含中文） |
| `source_type` | `SourceType` | 是 | 枚举：`firefly` \| `plan` \| `trilium` \| `wiki` \| `manual` |
| `source_path` | `str` | 是 | 逻辑相对路径锚点（POSIX `/` 分隔）。**`public` 文档严禁写入本机用户绝对路径** |
| `source_hash` | `str` | 是 | 归一化正文（UTF-8 + LF）的哈希，固定格式：`sha256:<64位小写十六进制>` |
| `visibility` | `Visibility` | 是 | 枚举：`public` \| `private`（必须与所在 `vault/{scope}/` 目录一致） |
| `updated_at` | `str` | 是 | ISO-8601 时间字符串（优先源文档更新时间，如 `2026-11-15T08:00:00+08:00` 或 `2026-11-15`） |
| `tags` | `list[str]` | 是 | 标签列表（去首尾空白、保序去重），无则 `[]` |
| `status` | `DocumentStatus` | 是 | 枚举：`active` \| `archived` \| `superseded` \| `draft` \| `needs_review`，默认 `active` |
| `supersedes` | `list[str]` | 是 | 被本篇替代的旧文档 `id` 列表，无则 `[]`（解析时兼容 `null` 或单字符串自动归一化为列表） |

### 可选扩展字段
- `layer`: `"raw" | "wiki"`（默认按目录推导）
- `created_at`: `str | None`（创建/发布时间）
- `published_at`: `str | None`（博客发布时间等）
- `description`: `str`（源自带简介）
- `summary`: `str`（编译摘要，供渐进披露索引层使用）
- `aliases`: `list[str]`（双链匹配别名）
- `entities`: `list[str]`（编译关联实体名）
- `source_anchor`: `SourceAnchor` 对象（`note_id`、`date_created`、`date_modified`、`revision_count`、`revision_summary` 等）
- `extra`: `dict[str, Any]`（保留各数据源独有且已脱敏的非敏感元数据）

### 示例（公开博客 `vault/public/raw/firefly/ff_hello_world_a1b2c3d4.md`）

```markdown
---
id: ff_hello_world_a1b2c3d4
title: "Hello World"
source_type: firefly
source_path: "posts/hello-world.md"
source_hash: "sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
visibility: public
updated_at: "2026-05-01"
tags:
  - note
  - blog
status: active
supersedes: []
layer: raw
published_at: "2026-05-01"
---

正文内容……
```

---

## 三、`id` 生成与幂等性规则

| 数据源 | `id` 规则 | 示例 | 备注 |
|---|---|---|---|
| **Firefly** | `ff_` + 完整相对路径的安全 slug（含扩展名）+ `_` + `sha256(source_path.encode('utf-8')).hexdigest()[:8]` | `ff_rag-notes_md_a1b2c3d4` | 固定 `visibility: public`；所有路径均参与哈希，包括纯 ASCII。输入为相对源根的完整 POSIX 路径，保留目录、大小写和扩展名，不使用 slug 或仅文件名。示例哈希为占位值。<br>Firefly 与 Plan 使用文件系统 mtime 回退时，仅在创建副本或其他有效字段变化时刷新；单独触碰文件不触发更新。 |
| **学习计划** | `plan_` + 归一化相对路径安全 slug + `_` + `sha256(rel_path)[:8]`（确保中文文件名唯一且无碰撞） | `plan_week03_a1b2c3d4` | 固定 `visibility: private` |
| **Trilium** | `trilium_` + `noteId.lower()`（过滤非 `[a-z0-9_-]`） | `trilium_abc123def456` | 固定 `visibility: private`，依赖原生稳定 `noteId` |
| **Wiki 编译页** | `wiki_{public|private}_` + 安全 slug（必要时附加 `_<sha8>`） | `wiki_public_hybrid_search` | 由 `ingest` 生成 |
| **手工录入** | `manual_` + `slug_or_date` + `_` + `sha8` | `manual_20261226_1a2b3c4d` | CLI/MCP `ingest_note` |

**`source_hash` 计算口径**（由 `models.compute_source_hash(text)` 统一实现）：
1. 仅取正文，不包含 YAML frontmatter 或渲染器添加的分隔符；将 `\r\n` 与 `\r` 统一为 `\n`；
2. 去除开头 BOM（`\ufeff`）和文末空白，保留正文前导空白（含空行、缩进）与内部结构，不得对正文使用 `strip()` 或无参 `lstrip()`；
3. 对 UTF-8 字节流计算 SHA-256，返回 `"sha256:<64位小写hex>"`。

**`file_hash`**：对落盘后的完整 Vault `.md` 文件字节计算 SHA-256（用于增量索引跳过与 `lint` 索引漂移检测）。

---

## 四、统一中间模型 `SourceDocument` 与适配器契约

所有数据源适配器（M1.2 `firefly.py`、M1.3 `plan.py`、M1.6 `trilium.py`）**必须**返回 `list[SourceDocument]`（定义见 [models.py](../../src/second_brain/models.py)），并保证：
1. **严格只读**访问源目录 / 副本；
2. **固定 `visibility`**：`firefly` 恒为 `public`；`plan` 与 `trilium` 恒为 `private`；
3. **无隐私路径泄露**：`source_path` 必须是相对路径（或 `trilium://<noteId>`），绝不写入 `C:\Users\<name>\...`；
4. **Trilium 体积保护**：HTML 转为干净 Markdown，剥离 `data:image/...;base64,...` 内嵌大图（替换为占位符 `![embedded image stripped]()`），避免撑爆 token；
5. **幂等写入**：重复运行适配器，内容未变时输出文件内容与 `source_hash` 完全一致，不产生重复文件。
6. 使用 `doc.to_frontmatter(layer=VaultLayer.RAW)` 与 `render_vault_markdown(frontmatter, doc.content)` 生成标准 Vault 文件，严禁各适配器自行拼接 YAML 字符串。

---

## 五、`scope` 安全隔离硬契约

| `scope` 参数 | 允许读取的数据 | 允许用于 |
|---|---|---|
| `"public"`（**全局默认**） | 仅 `visibility == 'public'` | 公开 Demo、评测集 `eval/public/`、MCP 默认查询、二期博客数字分身 |
| `"private"` | 仅 `visibility == 'private'` | 私有笔记专用查询与 `eval/private/` |
| `"all"` | `public` + `private` | 仅限本人显式指定 `--scope all` 的本地自用场景 |

### 强制护栏
- **SQL 层硬过滤**：`pages`、`chunks`、`pages_fts`、`chunks_fts`、`chunk_vec_map`、`entities`、`links`、`facts`、`review_queue` 均冗余存储 `visibility` 字段。当 `scope != "all"` 时，**所有检索、向量召回、图邻域扩展、事实查询必须带 `WHERE visibility = ?`**。
- **图邻域防越界**：`get_neighbors(doc_id, depth, scope)` 必须同时校验 `links.visibility` 与目标页 `pages.visibility`，禁止从 `public` 节点跳入 `private` 节点。
- **金丝雀验收**：M4.3 必须在 `private` 注入随机 canary string，断言 `scope="public"` 在 FTS / 向量 / 图扩展 / 问答四条路径 **0 命中泄漏**。

---

## 六、SQLite 派生索引 Schema 概览

完整可执行的权威 DDL 位于 [schema.sql](./schema.sql)。核心表职责如下：

| 表名 | 类型 | 作用 |
|---|---|---|
| `meta` | 普通表 | 存储 `schema_version`、`embedding_model`、`embedding_dim`、`last_rebuild_at` |
| `pages` | 普通表 | 文档元数据镜像（`doc_id`、`layer`、`visibility`、`source_hash`、`file_hash`、`status`、`supersedes_id`） |
| `chunks` | 普通表 | 按 Markdown 标题层级 + 段落切分的语义块（含 `heading_path`、`char_start`/`char_end`、`content_hash`） |
| `pages_fts` | FTS5 虚表 | **页面级**中文预分词全文索引（供渐进披露索引检索） |
| `chunks_fts` | FTS5 虚表 | **块级**中文预分词全文索引（供与向量召回做 RRF 融合） |
| `chunk_vec_map` | 普通表 | `vec_rowid ↔ chunk_id` 映射与 `visibility` 过滤表（规避 `sqlite-vec` 版本差异） |
| `vec_chunks` | `vec0` 虚表 | `sqlite-vec` 向量存储（默认 `float[512]` 对应 `bge-small-zh-v1.5`，`bge-m3` 切为 `float[1024]`） |
| `entities` / `page_entities` | 普通表 | 实体节点与文档-实体共现关系 |
| `links` | 普通表 | 双链 `[[...]]`、内部链接与引用关系（`dst_doc_id IS NULL` 且 `is_resolved=0` 即为死链） |
| `facts` | 普通表 | 原子时序事实（含 `topic`、`evidence_quote`、`valid_from`、`status`、`supersedes_id`） |
| `review_queue` | 普通表 | 冲突候选待审队列（**严禁静默覆盖旧事实**） |
| `ingest_log` | 普通表 | 编译/同步/评测审计与 token/延迟统计（与 `log.md` 对应） |

### 关键实现约束
1. **连接初始化**：`index/db.py` 每次建连必须执行 `WAL`、`synchronous=NORMAL`、`foreign_keys=ON`、`busy_timeout=5000` 并调用 `sqlite_vec.load(conn)`。
2. **中文预分词**：`pages_fts` 与 `chunks_fts` 的 `*_seg` 列必须存入**空格分隔的预分词文本**（默认 `jieba` 搜索引擎模式 / 可切 `bigram`），查询侧使用**同一个分词函数**处理 query。
3. **增量幂等**：正文变化时按 `doc_id` 替换受影响的分块、FTS、向量及映射、出链和实体关联，清除过期记录。仅有效元数据变化时，更新 Vault、`pages`（含 `file_hash`）及受影响的 FTS、链接、实体和可见性字段；`source_hash` 不变，复用已有正文分块和向量，不重新向量化。
   - 文档级 `supersedes` 的完整列表按原顺序保存在 `pages.frontmatter_json` 的 `supersedes` 字段。每个目标各写一条 `links`（`link_type='supersedes'`），`raw_target` 保留原 ID；已解析时填 `dst_doc_id` 和 `is_resolved=1`，未解析时填 `NULL` 和 `is_resolved=0`。
   - 仅当列表长度为 1 且该目标已解析时，`pages.supersedes_id` 才填目标 ID；空列表、单个未解析目标、多目标（即使仅一个已解析）均为 `NULL`。此规则不改变 `facts.supersedes_id` 的事实级语义。
4. **可重建性**：`facts` 与 `review_queue` 的长期真相建议同步反映在对应 `wiki/` 页面 Frontmatter 或结构化区块中；M2 阶段需保证删除 `data/brain.db` 后重建 `pages` / `chunks` / FTS / `vec_chunks` / `links` / `entities` 的表行数与哈希分布完全一致。

---

## 七、`facts` 时序状态机与 `review_queue` 规则

```text
新抽取事实 ──(无同 topic current 事实)──► status = 'current'
           └─(发现同 topic current 事实且疑似冲突/替代)
                ├── 新事实写入 status = 'needs_review', supersedes_id = 旧fact_id (候选)
                └── 写入 review_queue(status = 'pending', conflict_type = 'supersedes_candidate' | 'contradiction')

人工裁决 (core/review.py)：
  - accepted_supersede : 旧事实 -> status='superseded', valid_to=新fact.valid_from
                         新事实 -> status='current', supersedes_id=旧fact_id
  - rejected_keep_old  : 新事实 -> status='retracted'；旧事实保持 'current'
  - coexist            : 两者均 -> status='current'（并存，不替代）
  - dismissed          : 仅关闭队列项，记录 resolution_note
```

- **环检测**：`core/temporal.py` 在计算 `supersedes_id` 链时必须检测环；发现环时抛出明确错误并拒绝写入 `accepted_supersede`。
- **问答防旧口径**：若检索命中 `superseded` 事实，默认以 `current` 口径作答，并在 `QueryResult.superseded_warnings` 中显式列出旧结论与替代依据。

---

## 八、`index.md` 与 `log.md` 规范

- **`vault/{scope}/index.md`**：按 `layer`（`wiki` / `raw`）与 `source_type` 分组的确定性 Markdown 目录，列出 `[title](相对路径)`、`id`、`updated_at`、`status` 与一行摘要。可随时根据当前 Vault 重新生成。
- **`vault/{scope}/log.md`**：只追加的运行日志，每条一行：
  ```markdown
  - `2026-12-26T19:00:00+08:00` | `ingest` | `ok` | `doc_id=ff_hello_world_a1b2c3d4` | `facts=3` | `reviews=0` | `tokens=1240` | `detail=...`
  ```
