---
id: ff_firefly-tutorial-01-prepare_md_2be2cfd9
title: Firefly 博客搭建教程（一）：准备工作
source_type: firefly
source_path: firefly-tutorial-01-prepare.md
source_hash: sha256:73336db19104e7f0cf300e0d3e9d972df6305d91e5ff0f7b192e76efb9bbbaa2
visibility: public
updated_at: '2026-11-07'
tags:
- 教程
- 博客
- 环境搭建
- Windows
status: active
supersedes: []
layer: raw
published_at: '2026-11-07'
description: 面向 Windows 用户的零基础准备篇：注册 GitHub、安装 Git、Node.js 22、pnpm 和 Trae，并逐条验证环境是否可用。
---


## 零、写在开头

**你想要打造一个属于自己的博客吗？想要开辟一片真正属于你的互联网自留地，写一些小短文，放一些喜欢的照片，收藏一些音乐吗？**

**在科技极度发达的现在，有了AI的帮助，个人博客的门槛变得极低。不论你是完全零基础的小白，还是有一点基础的计算机初学者，跟着我的教程走，我将手把手带你打造属于你自己的博客。**

这是系列教程的第一篇。整个系列面向 **Windows 用户**，从零开始，不要求你会前端，也不要求你会命令行。

全系列一共 8 篇：

1. 准备工作（本篇）
2. 拿到模板并本地跑起来
3. 改成"你的博客"
4. 写你的第一篇文章
5. 部署上线：云服务器 + Nginx
6. 免费的部署：不买服务器也能上线
7. 进阶：域名、相册、音乐、评论、壁纸
8. 常见问题 FAQ

第 5 篇和第 6 篇是两条部署路线，**二选一即可**：想完全掌控服务器就选第 5 篇，想零成本先上线就选第 6 篇。

**本篇不需要写任何代码，所有命令都可以直接复制。**

## 一、先花两分钟搞懂你在做什么

Firefly 是一个**静态博客模板**。把它拆开看只有三件事：

| 名词 | 大白话解释 |
| --- | --- |
| 模板 | 别人写好的一整套网页，你只改文字和图片，不用从零设计页面 |
| 静态博客 | 访问时不需要数据库和后端程序，服务器只是把现成的 HTML 文件发给你 |
| 构建（build） | 把你写的 Markdown 文章和配置，"编译"成浏览器能直接打开的 HTML 文件 |

所以整个流程是：**先在自己的电脑上把模板跑起来 → 改成自己的信息 → 写文章 → 最后把生成好的文件放到网上**。

第一次接触这些名词觉得陌生很正常，你只需要记住一句话：**改配置、写 Markdown、执行命令，不碰核心代码。**

## 二、开始前请确认这些条件

- 一台 **Windows 10 或 Windows 11** 电脑
- 能正常上网，安装依赖时需要下载几百 MB 数据
- 一个邮箱，用来注册 GitHub
- 大约 1 小时不被打断的时间

本篇**不需要**买服务器、不需要买域名、不需要会 JavaScript。

建议把项目放在一个**路径简单、不含中文和空格**的目录，例如 `D:\blog\firefly`。这不是必须，但可以避开极少数脚本对特殊路径的兼容问题。

## 三、注册 GitHub 账号（Gitee 作为备选）

打开 <https://github.com>，点右上角 `Sign up`，用邮箱注册并完成验证。

已经有账号的直接登录即可。这个账号有两个用途：

- 第 2 篇：Fork 模板仓库，得到一份属于你自己的副本
- 第 5、6 篇：服务器拉取代码，或者免费托管平台自动构建

**Gitee 是什么？** 它是国内的代码托管平台。只有一种情况需要它：第 5 篇在服务器上克隆 GitHub 仓库特别慢时，可以把 GitHub 仓库导入 Gitee，再从 Gitee 拉取。现在**可以先不注册**，等真正遇到慢速问题再回来注册 <https://gitee.com> 即可。

## 四、安装 Git、Node.js 与 pnpm

### 安装 Git

Git 用来下载代码和记录改动。

1. 打开 <https://git-scm.com/download/win>，下载 64-bit 安装包。
2. 双击安装，**一路点 Next 使用默认选项**即可。
3. 安装完成后，按 `Win + R` 输入 `powershell` 回车，打开 PowerShell 窗口。
4. 执行验证命令：

```powershell
git --version
```

看到类似 `git version 2.xx.x` 就说明安装成功。

### 安装 Node.js

Node.js 是运行构建工具的"发动机"。项目要求 **Node.js 22.23.0 或更高版本**。

1. 打开 <https://nodejs.org/zh-cn/download>。
2. 下载 **LTS 版本**的 Windows 安装包（`.msi` 格式）。
3. 双击安装，同样一路默认选项。
4. **关掉之前打开的 PowerShell，重新打开一个**，然后执行：

```powershell
node -v
npm -v
```

正常情况下会输出类似 `v22.xx.x` 和 `10.x.x`。请确认 `node -v` 的数字**不低于 22.23.0**。

> 如果电脑里早就装过 Node.js，但版本是 18 或 20，请先卸载旧版本再安装新的，否则第 2 篇的 `pnpm install` 会直接报错。

### 启用 pnpm

Firefly **只允许用 pnpm 安装依赖**，用 `npm` 或 `yarn` 会被项目的预检查脚本直接拦下。pnpm 通过 Node.js 自带的 Corepack 启用。

在 PowerShell 中执行：

```powershell
corepack enable
```

然后固定 pnpm 版本并验证：

```powershell
corepack prepare pnpm@11.22.0 --activate
pnpm -v
```

预期输出 `11.22.0`。这个版本和项目 `package.json` 里固定的版本一致，能避免后面安装依赖时出现版本差异。

如果 `corepack enable` 提示权限不足：

- 右键开始菜单，选择"终端（管理员）"或"Windows PowerShell（管理员）"，重新执行一次；
- 或者改用下面的命令直接全局安装：

```powershell
npm install -g pnpm@11.22.0
```

安装完成后再次执行 `pnpm -v` 验证。

## 五、安装 Trae

Trae 是集成 AI 助手的代码编辑器。本教程后面改配置、写文章、执行命令都在它里面完成。

1. 打开 <https://www.trae.cn/> 下载 Windows 版安装包。
2. 双击安装，完成后启动 Trae。
3. 选择 **File → Open Folder**（打开文件夹），选中你准备放博客的目录，例如 `D:\blog`。
4. 需要执行命令时，使用 Trae 顶部的 **Terminal → New Terminal** 打开终端。它默认就是 PowerShell，可以直接粘贴本教程的命令。

如果你有别的代码编辑器，也可以直接用它，操作方式基本一致，不影响后续步骤。

## 六、逐条验证环境

重新打开一个 PowerShell（或 Trae 里的新终端），依次执行下面四条命令，把结果对照表格：

```powershell
git --version
node -v
npm -v
pnpm -v
```

| 命令 | 预期结果 | 不满足时怎么办 |
| --- | --- | --- |
| `git --version` | 输出 `git version 2.xx.x` | 重装 Git，装完重开终端 |
| `node -v` | `v22.23.0` 或更高 | 卸载旧版 Node，安装 Node 22 LTS |
| `npm -v` | 有版本号即可 | 通常随 Node.js 一起安装；缺失则重装 Node |
| `pnpm -v` | `11.22.0` | 重新执行 `corepack prepare pnpm@11.22.0 --activate`，或用 npm 全局安装 |

四条全部通过，准备工作就完成了。

## 七、新手常见安装坑

| 现象 | 原因 | 处理方式 |
| --- | --- | --- |
| `git` 不是内部或外部命令 | 安装后没有重新打开终端 | 关闭所有 PowerShell 窗口再重开，或重启电脑 |
| `node -v` 版本低于 22.23.0 | 电脑里残留旧版 Node | 在"设置 → 应用"里卸载 Node.js 后重新安装 |
| `pnpm` 不是内部或外部命令 | 没有执行 `corepack enable` | 执行一次；仍不行用 `npm i -g pnpm@11.22.0` |
| 执行 `corepack enable` 报权限错误 | Windows 需要管理员权限 | 用管理员终端执行 |
| 终端提示"禁止运行脚本" | PowerShell 执行策略过严 | 执行 `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`，然后重开终端 |
| 下载依赖很慢或超时 | 网络访问国外源不稳定 | 下一章会配置国内镜像，先不用处理 |
| 安装包下载到一半失败 | 网络中断 | 换用浏览器重新下载，不要用第三方下载器续传 |

> 关于 PowerShell 执行策略：`RemoteSigned` 表示允许运行本地脚本，从网上下载的脚本需要签名。这是 Windows 上运行开发工具的常规设置，不会关闭系统安全防护。

## 八、本篇检查清单

- [ ] 已注册 GitHub 账号
- [ ] `git --version` 有输出
- [ ] `node -v` 不低于 `v22.23.0`
- [ ] `pnpm -v` 输出 `11.22.0`
- [ ] 已安装 Trae，并能打开文件夹和终端
- [ ] 已确定项目要放的目录，例如 `D:\blog`

## 九、下一篇做什么

环境准备好后，下一篇会带你把模板真正下载到本地：

- Fork 官方仓库，得到自己的副本
- 用浅克隆方式下载代码（国内网络也给了备选方案）
- `pnpm install` 安装依赖
- `pnpm dev` 启动本地预览，在浏览器里看到博客
- 认识以后最常改的五个目录

做完之后，你的电脑上会出现一个可以实时预览的博客。
