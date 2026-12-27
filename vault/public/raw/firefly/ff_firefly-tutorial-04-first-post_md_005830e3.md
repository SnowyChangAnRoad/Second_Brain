---
id: ff_firefly-tutorial-04-first-post_md_005830e3
title: Firefly 博客搭建教程（四）：写你的第一篇文章
source_type: firefly
source_path: firefly-tutorial-04-first-post.md
source_hash: sha256:7bf31a520d8992c64bd0fcc2da78b4a3a06df2f2fc293f0bfd0f327ada15bc34
visibility: public
updated_at: '2026-11-07'
tags:
- 教程
- 博客
- Markdown
- Windows
status: active
supersedes: []
layer: raw
published_at: '2026-11-07'
description: 从新建 Markdown 文件到让文章出现在首页、分类、标签、归档和搜索里：逐字段讲清 frontmatter，并掌握常用的 Markdown
  写法与封面图配置。
---


配置改完了，博客现在属于你，但内容还是空的。这一篇开始写文章。

Firefly 没有后台管理界面，**一篇文章就是一个 Markdown 文件**。写完后保存，页面会自动更新；构建之后文章就会出现在首页、归档、分类、标签和搜索结果里。

## 4.1 新建一篇文章

有两种方式，任选一种。

### 方式 A：用脚手架命令（推荐）

在项目根目录执行：

```powershell
pnpm new-post my-first-post
```

它会在 `src/content/posts/` 下生成 `my-first-post.md`，并自动填好 frontmatter 模板。生成后的 `title` 默认是文件名，记得改成真正的文章标题。

### 方式 B：手动新建

在 Trae 里右键 `src/content/posts/`，新建文件 `my-first-post.md`，然后粘贴下一节的 frontmatter。

### 文件名决定文章地址

文章 URL 由文件路径决定：

| 文件 | 生成的地址 |
| --- | --- |
| `src/content/posts/my-first-post.md` | `/posts/my-first-post/` |
| `src/content/posts/notes/hello.md` | `/posts/notes/hello/` |

所以文件名建议：

- 使用英文小写
- 用 `-` 连接单词
- 不要用空格、中文或特殊符号

> frontmatter 里的 `slug` 字段不会改变文章 URL，它主要用于站内 Wiki Link 引用。想让地址好看，直接改文件名即可。

## 4.2 frontmatter：文章头部字段

Markdown 文件最上方用两条 `---` 包起来的部分叫 frontmatter，用来描述这篇文章的元信息。

一个完整可用的例子：

```yaml
---
title: "我的第一篇文章"
published: 2026-11-07
updated: 2026-11-08
description: "这篇文章记录我开始写博客的第一天。"
image: "/assets/images/covers/first-post.jpg"
draft: false
category: "生活"
tags: ["随笔", "开始"]
pinned: false
author: "你的昵称"
---
```

### 字段速查表

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `title` | 是 | 字符串 | 文章标题 |
| `published` | 是 | 日期 | 发布日期，写成 `2026-11-07`，**不要加引号** |
| `updated` | 否 | 日期 | 更新日期，超过阈值时显示"上次编辑" |
| `description` | 否 | 字符串 | 文章摘要，显示在卡片和搜索结果里 |
| `image` | 否 | 字符串 | 封面图路径，见 4.4 |
| `draft` | 否 | 布尔 | `true` 为草稿，正式构建时排除 |
| `category` | 否 | 字符串 | 分类，一篇文章只能有一个 |
| `tags` | 否 | 字符串数组 | 标签，可以有多个 |
| `pinned` | 否 | 布尔 | `true` 置顶到文章列表最前 |
| `author` | 否 | 字符串 | 作者名，默认用站点信息 |
| `lang` | 否 | 字符串 | 文章语言，留空跟随站点 |
| `sourceLink` | 否 | 字符串 | 原文链接，转载时使用 |
| `licenseName` | 否 | 字符串 | 版权协议名称 |
| `licenseUrl` | 否 | 字符串 | 版权协议链接 |
| `comment` | 否 | 布尔 | 是否允许评论，默认 `true` |
| `password` | 否 | 字符串 | 文章访问密码，留空不加密 |
| `passwordHint` | 否 | 字符串 | 密码提示 |
| `series` | 否 | 字符串 | 系列名称 |
| `seriesOrder` | 否 | 数字 | 系列中的顺序 |

`prevTitle`、`prevSlug`、`nextTitle`、`nextSlug` 是程序自动填写的，**不要手动改**。

### 几个容易踩的格式问题

**日期不要加引号。** 下面这种写法会导致构建报错：

```yaml
published: "2026-11-07"
```

正确写法：

```yaml
published: 2026-11-07
```

**标题里有冒号时必须加引号：**

```yaml
title: "Firefly 教程：准备工作"
```

**frontmatter 必须有开头和结尾的两条 `---`。** 少一条会导致整段内容被当成正文，或者直接报错。

## 4.3 Markdown 常用写法

正文就是普通的 Markdown。下面这些足够写 90% 的文章。

### 标题

```markdown
## 二级标题
### 三级标题
```

文章标题由 frontmatter 的 `title` 决定，正文里不要再用 `#` 写一级标题。

### 加粗、斜体、删除线

```markdown
**加粗**
*斜体*
~~删除线~~
```

### 列表

```markdown
- 第一项
- 第二项
  - 子项

1. 第一步
2. 第二步
```

### 表格

```markdown
| 名称 | 说明 |
| --- | --- |
| 文章 | 用 Markdown 编写 |
| 相册 | 图片放在 public/gallery |
```

### 代码块

````markdown
```python
print("hello")
```
````

写代码块时，三个反引号后面加上语言名，页面会自动高亮。

### 引用

```markdown
> 任何足够先进的科技，都与魔法无异。
```

### 链接与图片

```markdown
[链接文字](https://example.com)
![图片说明](/assets/images/example.jpg)
```

### 换行规则

Firefly 开启了 `remark-breaks`，**单个换行会直接变成页面上的换行**。这和老式博客的 `nl2br` 行为一致。

因此：

- 段落之间留一个空行
- 同一段内想换行，直接回车即可
- 不要用大量空行排版，页面会显得很空

## 4.4 封面图

封面图由 frontmatter 的 `image` 字段控制，会显示在文章卡片和文章详情页。

### 三种路径写法

| 写法 | 示例 | 是否压缩 | 说明 |
| --- | --- | --- | --- |
| `public` 绝对路径 | `/assets/images/covers/first.jpg` | 否 | 最省事，推荐新手 |
| `src/assets` 相对路径 | `assets/images/covers/first.jpg` | 是 | 构建会变慢，但体积更小 |
| 远程地址 | `https://example.com/cover.jpg` | 否 | 图片放在图床 |

新手推荐：

1. 在 `public/assets/images/covers/` 下新建目录（如果不存在就创建）。
2. 把封面图放进去，例如 `first.jpg`。
3. frontmatter 写：

```yaml
image: "/assets/images/covers/first.jpg"
```

### 使用随机封面

项目内置了随机封面功能。把 `image` 写成：

```yaml
image: "api"
```

然后打开 `src/config/coverImageConfig.ts`，把 `randomCoverImage.enable` 改为 `true`。

随机封面依赖第三方图片 API，加载失败时只显示占位渐变色。**正式站点建议用自己的图片，稳定可控。**

### 不想要封面

把 `image` 留空或直接删掉这一行即可。文章卡片会显示纯文字样式。

## 4.5 草稿机制

写作过程中不希望文章提前出现在列表里，就用草稿：

```yaml
draft: true
```

规则：

| 场景 | 行为 |
| --- | --- |
| `pnpm dev` 本地预览 | 草稿仍然可见，方便边写边看 |
| `pnpm build` 正式构建 | 草稿不会出现在任何页面 |
| 部署到线上 | 草稿不会被发布 |

写完后改成 `draft: false`，重新构建即可发布。

> 如果你在本地看到了草稿文章，不要误以为它已经发布。以正式构建结果为准。

## 4.6 分类、标签、归档与搜索

这些页面都不需要手动维护，只要 frontmatter 写对，内容会自动汇总。

### 分类

```yaml
category: "技术文档"
```

- 一篇文章只能有一个分类
- 留空会归入"未分类"
- 所有分类自动出现在 `/categories/`

### 标签

```yaml
tags: ["教程", "博客", "Windows"]
```

- 一篇文章可以有多个标签
- 所有标签自动出现在 `/tags/`
- 建议每篇 2 到 4 个，不要堆砌

### 归档

归档按年份自动分组，不需要任何配置。访问 `/archive/` 即可看到。

### 系列

如果文章属于一个连续教程，可以用系列字段：

```yaml
series: "Firefly 博客搭建教程"
seriesOrder: 4
```

系列会自动出现在 `/series/`，文章详情页也会显示"上一篇 / 下一篇"导航。

### 搜索

搜索使用 Pagefind，索引只在执行完整构建后生成：

```powershell
pnpm build
```

`pnpm dev` 开发模式下搜索不到文章是正常现象，不要在这里浪费时间排查。

## 4.7 删除模板自带的示例文章

模板仓库里通常带有几篇演示文章。确认你自己的文章能正常显示后，就可以清理它们。

1. 打开 `src/content/posts/`。
2. 逐篇打开，确认不是你写的内容。
3. 在 Trae 里右键删除对应的 `.md` 文件。
4. 刷新首页，确认列表只剩你的文章。

注意：

- 只删 `src/content/posts/` 下的文件，不要动 `src/content/spec/`（关于页还在那里）。
- 删除后需要重新构建，线上才会同步。第 5、6 篇会讲具体流程。
- 如果删错了，可以用 Git 恢复：

```powershell
git status
git checkout -- src/content/posts/某个文件.md
```

## 4.8 常见问题

| 现象 | 原因 | 处理方式 |
| --- | --- | --- |
| 文章不显示 | `draft: true`、文件不在 `posts/`、或构建没跑 | 改成 `false`，确认路径，执行 `pnpm build` |
| 构建报 `Required` | 缺少 `title` 或 `published` | 补齐必填字段 |
| 构建报日期错误 | 日期加了引号或格式不对 | 写成 `2026-11-07`，不加引号 |
| 文章地址变成一串 `%E4%...` | 文件名用了中文 | 改文件名，用英文小写加连字符 |
| 封面不显示 | 路径写错，或图片没有放在对应目录 | 检查路径大小写，确认文件在 `public` 或 `src/assets` 下 |
| 分类或标签页是空的 | frontmatter 没写或写错字段名 | 确认是 `category` 和 `tags` |
| 搜索没结果 | 只跑了 `pnpm dev` | 执行 `pnpm build` 生成索引 |
| 首页顺序不对 | 按日期排序，或设置了置顶 | 检查 `published` 和 `pinned` |

## 4.9 本篇检查清单

- [ ] 已成功新建一篇文章
- [ ] `title`、`published` 等必填字段完整
- [ ] 正文能正常显示标题、列表、表格、代码块
- [ ] 封面图能正常显示（如果配置了）
- [ ] 分类、标签、归档页面能看到这篇文章
- [ ] `pnpm build` 后搜索页能搜到
- [ ] 模板自带的示例文章已清理
- [ ] 知道 `draft: true` 和 `draft: false` 的区别

## 4.10 下一篇做什么

内容准备好了，接下来要让它上线。下一篇是两条部署路线中的第一条：**云服务器 + Nginx**。

会讲：

- 买服务器、选系统、放行 80 端口
- 从 Windows 用 SSH 登录服务器
- 在服务器安装 Node、pnpm、Git、Nginx
- 拉取代码、构建、配置 Nginx
- 日常更新、备份与回滚

如果你不想买服务器，也可以直接跳到第 6 篇的免费部署。
