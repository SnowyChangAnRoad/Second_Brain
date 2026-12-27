---
id: ff_firefly-tutorial-02-template_md_5f52620e
title: Firefly 博客搭建教程（二）：拿到模板并本地跑起来
source_type: firefly
source_path: firefly-tutorial-02-template.md
source_hash: sha256:2aa82fcdbdb01414d4da95a195dce9957613f794a32bac4f0e5221645dfa2b36
visibility: public
updated_at: '2026-11-07'
tags:
- 教程
- 博客
- Astro
- Windows
status: active
supersedes: []
layer: raw
published_at: '2026-11-07'
description: Fork 官方仓库、浅克隆到本地、安装依赖并启动开发服务器。做完这一篇，你的电脑上会出现一个可以实时预览的博客。
---


上一篇装好了 Git、Node.js、pnpm 和 Trae。这一篇把模板真正拿到本地，并在浏览器里打开它。

完成后你会得到：

- 本地项目目录 `D:\blog\firefly`
- 一个运行在 `http://localhost:4321` 的博客
- 如果选择推荐的方式 A，还会得到一份属于你自己的 GitHub 仓库副本

## 2.1 Firefly 是什么

Firefly 是一个基于 **Astro + Svelte** 的静态博客模板，有三个特点：

| 特点 | 对你意味着什么 |
| --- | --- |
| 配置驱动 | 标题、头像、导航、页面开关都在 `src/config` 里改 |
| 内容即文件 | 每篇文章就是一个 Markdown 文件，不需要后台和数据库 |
| 静态输出 | 构建后是一堆 HTML/CSS/JS 文件，任何静态托管都能放 |

所以整个使用过程只有两步：**改配置**、**写 Markdown**。你不需要读懂页面组件，也不需要写 React 或 Vue。

## 2.2 获取模板：三种方式

官方仓库地址是：

```text
https://github.com/CuteLeaf/Firefly
```

### 方式 A：Fork 后浅克隆（推荐）

推荐这个方式的原因很实际：第 6 篇的免费部署需要你自己的 GitHub 仓库；现在 Fork 一次，后面不用重来。

1. 打开 <https://github.com/CuteLeaf/Firefly>。
2. 点右上角 `Fork` 按钮。
3. 新页面保持默认仓库名 `Firefly`，点 `Create fork`。
4. 等待几秒，你的账号下会出现一份完整副本。
5. 打开你自己的仓库页面，点绿色 `Code` 按钮，复制 HTTPS 地址，格式类似：

```text
https://github.com/<你的GitHub用户名>/Firefly.git
```

6. 在 Trae 的终端里执行（把地址换成你复制的地址）：

```powershell
cd D:\blog
git clone --depth 1 https://github.com/<你的GitHub用户名>/Firefly.git firefly
```

`--depth 1` 表示只下载最新一次提交，不下载全部历史。这个项目完整历史比较大，不加这个参数可能要等很久。

### 方式 B：直接克隆官方仓库

只想先在本地看看效果、暂时不打算部署：

```powershell
cd D:\blog
git clone --depth 1 https://github.com/CuteLeaf/Firefly.git firefly
```

缺点是以后部署时要再补一次 Fork，或者改成把自己的仓库作为远程地址。

### 方式 C：下载压缩包（完全不用 Git）

1. 打开仓库页面，点绿色 `Code` 按钮，选择 `Download ZIP`。
2. 解压到 `D:\blog\firefly`。
3. 确认解压后 `package.json` 直接位于 `D:\blog\firefly` 下，而不是多套一层 `Firefly-main` 目录。

这个方式最简单，但后续更新模板要重新下载，也不方便部署。**只建议用来临时看效果。**

### 国内网络太慢怎么办

按顺序尝试：

1. **Gitee 导入**：登录 <https://gitee.com>，新建仓库 → 选择"导入已有仓库" → 填入官方仓库地址。导入完成后从 Gitee 克隆，国内速度通常更快。
2. **下载压缩包**：浏览器直接下载 ZIP，比 Git 协议更容易成功。
3. **第三方加速地址**：例如 `https://ghproxy.net/https://github.com/...`。这类服务由第三方提供，地址可能失效，只建议临时使用。

### 验证是否下载成功

```powershell
cd D:\blog\firefly
dir
```

你应该能看到 `package.json`、`astro.config.mjs`、`src`、`public`、`scripts` 等文件或文件夹。

## 2.3 安装依赖

确认当前目录是项目根目录（命令行提示符里能看到 `firefly`），执行：

```powershell
pnpm install
```

这一步会把项目需要的所有工具和库下载到 `node_modules` 文件夹。首次执行通常需要几分钟，请耐心等待，不要中途关闭窗口。

成功的标志是最后出现类似 `Done in 2m 30s` 的字样，并且没有红色的 `ERR_` 报错。

如果下载很慢或频繁失败，切换国内镜像后重试：

```powershell
pnpm config set registry https://registry.npmmirror.com
pnpm install
```

> 不要因为好奇去用 `npm install`。项目在 `package.json` 的 `preinstall` 中写了 `only-allow pnpm`，用错包管理器会直接失败。

## 2.4 启动本地预览

执行：

```powershell
pnpm dev
```

终端会输出类似：

```text
  ASTRO v7.x.x  ready in 1234 ms
  ┃ Local    http://localhost:4321/
```

这时打开浏览器，访问 <http://localhost:4321>，你会看到 Firefly 的首页，带有演示文章和示例图片。

几个使用要点：

- 保持这个终端窗口不要关闭，它就是本地服务器。
- 修改配置文件或文章后，浏览器刷新即可看到变化，不需要重新执行命令。
- 想停止服务时，在这个窗口按 `Ctrl + C`。
- 如果 4321 端口被占用，可以换端口启动：

```powershell
pnpm dev --port 4322
```

### 开发模式的边界

`pnpm dev` 是"边改边看"模式，有几件事它不会做：

| 现象 | 原因 |
| --- | --- |
| 搜索页搜不到文章 | Pagefind 索引只在 `pnpm build` 后生成 |
| 草稿文章在列表里出现了 | 开发模式会显示草稿，正式构建会自动排除 |
| 看不到最终产物 | 开发模式不生成 `dist/`，只提供实时页面 |

这些都属于正常现象，后面的章节会用到完整构建。

## 2.5 目录结构速览

先认识以后最常碰的五个目录，不用背，混个眼熟即可。

| 路径 | 作用 | 你以后会在这里做什么 |
| --- | --- | --- |
| `src/config/` | 全部站点配置 | 改标题、头像、导航、页面开关 |
| `src/content/posts/` | 所有文章 | 新建 `.md` 文件写文章 |
| `src/content/spec/` | 关于页等固定页面 | 改"关于"页正文 |
| `public/` | 原样复制到网站的静态资源 | 放相册图片、音乐、favicon |
| `src/pages/` | 页面路由 | 一般不需要改，了解即可 |

另外还有两个值得先记住的路径：

- `src/assets/`：放在这里的图片会被自动压缩，适合头像、Logo、封面。
- `src/content.config.ts`：规定文章头部可以写哪些字段，第 4 篇会详细讲。

## 2.6 为什么必须用 pnpm

pnpm 和 npm、yarn 一样都是包管理器，但这个项目只支持 pnpm：

- `package.json` 里写了 `"preinstall": "npx only-allow pnpm"`，用 npm 或 yarn 安装会被直接拒绝。
- 项目自带 `pnpm-lock.yaml`，只有用 pnpm 才能保证依赖版本完全一致。
- pnpm 通过硬链接复用文件，`node_modules` 占用空间更小，安装也更快。

所以遇到"安装失败"时，第一件事就是确认自己敲的是 `pnpm install`，而不是 `npm install`。

## 2.7 常见问题

| 现象 | 原因 | 处理方式 |
| --- | --- | --- |
| `git clone` 卡住不动 | 访问 GitHub 慢 | 换 Gitee 导入或下载 ZIP |
| `pnpm install` 报 `ERR_PNPM_UNSUPPORTED_ENGINE` | Node 版本太低 | 升级到 Node 22.23.0 以上 |
| 安装报 `only-allow pnpm` | 用了 npm 或 yarn | 删除 `node_modules`，改用 `pnpm install` |
| `pnpm install` 中途失败 | 网络中断或镜像源异常 | 切换 `registry.npmmirror.com` 后重试 |
| `pnpm dev` 报端口被占用 | 4321 被其他程序使用 | `pnpm dev --port 4322` |
| 浏览器打开是空白页 | 构建还在启动中 | 等几秒刷新；仍空白就看终端报错 |
| 页面能开但图片全裂 | 模板资源没有下载完整 | 重新克隆或重新解压模板 |

## 2.8 本篇检查清单

- [ ] 已经 Fork 官方仓库（或明确知道自己选了另外两种方式）
- [ ] 项目位于 `D:\blog\firefly`，根目录能看到 `package.json`
- [ ] `pnpm install` 没有红色报错
- [ ] `pnpm dev` 能启动，浏览器能打开 `localhost:4321`
- [ ] 首页能显示演示文章，并且能点进文章详情
- [ ] 知道 `src/config`、`src/content/posts`、`public`、`src/assets` 分别放什么

## 2.9 下一篇做什么

现在你看到的还是模板作者的示例内容：标题、头像、个人签名、关于页都还是别人的。

下一篇会带你把它们全部换成你自己的：

- 站点标题、副标题、描述、关键词
- 头像、昵称、个人签名、社交链接
- 导航栏、侧边栏、页面开关
- 关于页与 favicon

改完之后，这个博客在视觉上就真正属于你了。
