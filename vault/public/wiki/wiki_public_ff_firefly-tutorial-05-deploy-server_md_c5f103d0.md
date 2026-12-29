---
id: wiki_public_ff_firefly-tutorial-05-deploy-server_md_c5f103d0
title: Firefly 博客搭建教程（五）：部署上线：云服务器 + Nginx（编译）
source_type: wiki
source_path: firefly-tutorial-05-deploy-server.md
source_hash: sha256:a1dcc944cf066ac7ad6550263a6005e04c37632952d689e5a0159a3b8544ff05
visibility: public
updated_at: '2026-11-07'
tags:
- 教程
- 部署
- Nginx
- Linux
status: active
supersedes: []
layer: wiki
summary: 本文介绍 Firefly 博客的第一条部署路线：购买云服务器，在服务器上安装 Git、Node.js 22、pnpm 和 Nginx，拉取并构建代码，配置
  Nginx 后通过公网 IP 访问站点。文中还说明了相册与音乐资源上传、日常更新、备份回滚、常见问题及三条操作红线。
entities:
- Firefly
- Windows
- PowerShell
- SSH
- Ubuntu
- CentOS
- Rocky Linux
- AlmaLinux
- 阿里云
- 腾讯云
- 华为云
- Git
- Node.js
- pnpm
- Nginx
- Gitee
- GitHub
- ghproxy
- Pagefind
- Vercel
- Cloudflare Pages
extra:
  m3:
    version: 1
    raw_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
    fingerprint: sha256:67b4c71d0b79146fa54d47af7a8f715b3605876dded6d6022727f82e2f379adc
    facts:
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客部署路线
      - 路线选择
      - 两条路线只需选一条
      - Firefly 博客有云服务器和免费部署两条路线，只需要选一条；本篇是第一条路线。
      - null
      - null
      - 这是两条部署路线中的第一条。如果你暂时不想买服务器，请直接阅读第 6 篇的免费部署；两条路线**只需要选一条**。
      fact:
        fact_id: fact_aec3feccded04cb68b5b08e4519002561df5982f909feeb677d1fd8d46caa55c
        topic: 云服务器部署
        subject: Firefly 博客部署路线
        predicate: 路线选择
        object: 两条路线只需选一条
        statement: Firefly 博客有云服务器和免费部署两条路线，只需要选一条；本篇是第一条路线。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: 这是两条部署路线中的第一条。如果你暂时不想买服务器，请直接阅读第 6 篇的免费部署；两条路线**只需要选一条**。
        evidence_anchor: L4-L4
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.97
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客服务器配置
      - CPU / 内存
      - 2 核 2 GB 起步
      - Firefly 博客服务器配置建议为 2 核 2 GB 起步；1 GB 也能运行，但构建容易内存不足。
      - null
      - null
      - '| CPU / 内存 | 2 核 2 GB 起步；1 GB 也能跑，但构建容易内存不足 |'
      fact:
        fact_id: fact_e34832ead02039ecc92333b3455ab0a61df688fd3e77fa2efb0d75526378db66
        topic: 云服务器部署
        subject: Firefly 博客服务器配置
        predicate: CPU / 内存
        object: 2 核 2 GB 起步
        statement: Firefly 博客服务器配置建议为 2 核 2 GB 起步；1 GB 也能运行，但构建容易内存不足。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: '| CPU / 内存 | 2 核 2 GB 起步；1 GB 也能跑，但构建容易内存不足 |'
        evidence_anchor: L17-L17
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客服务器配置
      - 系统盘
      - 40 GB 以上
      - Firefly 博客服务器系统盘建议为 40 GB 以上。
      - null
      - null
      - '| 系统盘 | 40 GB 以上 |'
      fact:
        fact_id: fact_6e76aa7060d0521ced07f3849619ee27c4ea61e346c5f732a484062676928f18
        topic: 云服务器部署
        subject: Firefly 博客服务器配置
        predicate: 系统盘
        object: 40 GB 以上
        statement: Firefly 博客服务器系统盘建议为 40 GB 以上。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: '| 系统盘 | 40 GB 以上 |'
        evidence_anchor: L18-L18
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客服务器配置
      - 操作系统
      - Ubuntu 22.04 或 24.04 LTS
      - Firefly 博客服务器操作系统建议使用 Ubuntu 22.04 或 24.04 LTS，新手首选。
      - null
      - null
      - '| 操作系统 | Ubuntu 22.04 或 24.04 LTS（新手首选） |'
      fact:
        fact_id: fact_d851f615d24add32ac1ce0c4eedba546c4e07d7f83eacb0352d20d7cf98c75cb
        topic: 云服务器部署
        subject: Firefly 博客服务器配置
        predicate: 操作系统
        object: Ubuntu 22.04 或 24.04 LTS
        statement: Firefly 博客服务器操作系统建议使用 Ubuntu 22.04 或 24.04 LTS，新手首选。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: '| 操作系统 | Ubuntu 22.04 或 24.04 LTS（新手首选） |'
        evidence_anchor: L19-L19
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客服务器配置
      - 带宽
      - 1 到 3 Mbps 固定带宽
      - 个人博客使用 1 到 3 Mbps 固定带宽足够。
      - null
      - null
      - '| 带宽 | 个人博客 1 到 3 Mbps 固定带宽足够 |'
      fact:
        fact_id: fact_e16e7c1a7b571f5f4fa33e470e7bde5e43c8ceda41825085ac26e1099518afc1
        topic: 云服务器部署
        subject: Firefly 博客服务器配置
        predicate: 带宽
        object: 1 到 3 Mbps 固定带宽
        statement: 个人博客使用 1 到 3 Mbps 固定带宽足够。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: '| 带宽 | 个人博客 1 到 3 Mbps 固定带宽足够 |'
        evidence_anchor: L21-L21
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客公网 IP 直接访问
      - 域名备案要求
      - 不需要域名备案
      - 使用公网 IP 直接访问 Firefly 博客不需要域名备案；只有绑定国内服务器域名时才涉及备案。
      - null
      - null
      - 使用公网 IP 直接访问**不需要域名备案**。只有绑定国内服务器域名时才涉及备案，第 7 篇会讲。
      fact:
        fact_id: fact_163c97f8ad6021312d373086406ec7355b5f6091d5ac37c45f204122d2770bcf
        topic: 云服务器部署
        subject: Firefly 博客公网 IP 直接访问
        predicate: 域名备案要求
        object: 不需要域名备案
        statement: 使用公网 IP 直接访问 Firefly 博客不需要域名备案；只有绑定国内服务器域名时才涉及备案。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: 使用公网 IP 直接访问**不需要域名备案**。只有绑定国内服务器域名时才涉及备案，第 7 篇会讲。
        evidence_anchor: L25-L25
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客服务器安全组
      - 放行端口
      - 22、80、443
      - Firefly 博客服务器安全组或防火墙需要放行 22、80 和 443 端口，其中 443 用于后续启用 HTTPS，为可选项。
      - null
      - null
      - '在云厂商控制台找到"安全组"或"防火墙"，放行：


        | 端口 | 协议 | 用途 |

        | --- | --- | --- |

        | 22 | TCP | SSH 登录 |

        | 80 | TCP | HTTP 访问 |

        | 443 | TCP | 后续启用 HTTPS（可选） |'
      fact:
        fact_id: fact_268bd3b17ebd9f35087df3c0265ee03d289870f6f93147adbd7d89e1e9a04a99
        topic: 云服务器部署
        subject: Firefly 博客服务器安全组
        predicate: 放行端口
        object: 22、80、443
        statement: Firefly 博客服务器安全组或防火墙需要放行 22、80 和 443 端口，其中 443 用于后续启用 HTTPS，为可选项。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: '在云厂商控制台找到"安全组"或"防火墙"，放行：


          | 端口 | 协议 | 用途 |

          | --- | --- | --- |

          | 22 | TCP | SSH 登录 |

          | 80 | TCP | HTTP 访问 |

          | 443 | TCP | 后续启用 HTTPS（可选） |'
        evidence_anchor: L29-L35
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.96
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客服务器运行环境
      - 需要安装的软件
      - Git、Node.js 22、pnpm、Nginx
      - Firefly 博客服务器需要安装 Git、Node.js 22、pnpm 和 Nginx。
      - null
      - null
      - 需要安装：Git、Node.js 22、pnpm、Nginx。
      fact:
        fact_id: fact_2d1edd138de0fa925814c3184694f49f3a06fe086799fa713d7837ef4b2e7da0
        topic: 云服务器部署
        subject: Firefly 博客服务器运行环境
        predicate: 需要安装的软件
        object: Git、Node.js 22、pnpm、Nginx
        statement: Firefly 博客服务器需要安装 Git、Node.js 22、pnpm 和 Nginx。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: 需要安装：Git、Node.js 22、pnpm、Nginx。
        evidence_anchor: L97-L97
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客服务器运行环境
      - Node.js 版本要求
      - '>= v22.23.0'
      - Firefly 博客服务器上的 Node.js 版本必须不低于 v22.23.0。
      - null
      - null
      - 'node -v      # 必须 >= v22.23.0'
      fact:
        fact_id: fact_79c052743967cb318558c0f3e5d68ff19b4264ad529713aec56a50432c830e58
        topic: 云服务器部署
        subject: Firefly 博客服务器运行环境
        predicate: Node.js 版本要求
        object: '>= v22.23.0'
        statement: Firefly 博客服务器上的 Node.js 版本必须不低于 v22.23.0。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: 'node -v      # 必须 >= v22.23.0'
        evidence_anchor: L127-L127
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客服务器运行环境
      - pnpm 版本
      - 11.22.0
      - Firefly 博客服务器上的 pnpm 版本应为 11.22.0。
      - null
      - null
      - 'pnpm -v      # 应为 11.22.0'
      fact:
        fact_id: fact_81207df0a049b25ae5b6fcdd256034f2359712920d613de907e93388f0dd4401
        topic: 云服务器部署
        subject: Firefly 博客服务器运行环境
        predicate: pnpm 版本
        object: 11.22.0
        statement: Firefly 博客服务器上的 pnpm 版本应为 11.22.0。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: 'pnpm -v      # 应为 11.22.0'
        evidence_anchor: L128-L128
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客服务器（内存 1 GB）
      - Swap 建议
      - 2 GB
      - 如果服务器内存只有 1 GB，建议先加 2 GB Swap，否则 pnpm build 可能被系统杀掉。
      - null
      - null
      - 如果服务器内存只有 1 GB，建议先加 2 GB Swap，否则构建可能被系统杀掉：
      fact:
        fact_id: fact_57ace9a5d08b2f0f0b471396c218b0c91de15c5c4bec5857a98f0fdd7e4df1b7
        topic: 云服务器部署
        subject: Firefly 博客服务器（内存 1 GB）
        predicate: Swap 建议
        object: 2 GB
        statement: 如果服务器内存只有 1 GB，建议先加 2 GB Swap，否则 pnpm build 可能被系统杀掉。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: 如果服务器内存只有 1 GB，建议先加 2 GB Swap，否则构建可能被系统杀掉：
        evidence_anchor: L135-L135
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.97
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客代码目录
      - 目录路径
      - /var/www/blog_firefly
      - Firefly 博客代码准备放在 /var/www/blog_firefly 目录，并调整目录所有者以便后续克隆、安装和构建不需要 sudo。
      - null
      - null
      - 'sudo mkdir -p /var/www/blog_firefly

        sudo chown -R $(whoami):$(whoami) /var/www/blog_firefly'
      fact:
        fact_id: fact_37bcad1c2481dd52c7a489e999079486a541bb1ed820fc2d7049f60ff4080c37
        topic: 云服务器部署
        subject: Firefly 博客代码目录
        predicate: 目录路径
        object: /var/www/blog_firefly
        statement: Firefly 博客代码准备放在 /var/www/blog_firefly 目录，并调整目录所有者以便后续克隆、安装和构建不需要
          sudo。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: 'sudo mkdir -p /var/www/blog_firefly

          sudo chown -R $(whoami):$(whoami) /var/www/blog_firefly'
        evidence_anchor: L153-L154
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.96
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客仓库克隆
      - 克隆方式
      - 浅克隆 --depth 1
      - Firefly 博客仓库使用 --depth 1 浅克隆，只下载最新提交，速度更快且占用空间更小。
      - null
      - null
      - git clone --depth 1 <你的仓库地址> /var/www/blog_firefly
      fact:
        fact_id: fact_bc7e00db8de6e59c5b896ac4a483df1b28079923daa5e67a9c8fbddc7e9d79c6
        topic: 云服务器部署
        subject: Firefly 博客仓库克隆
        predicate: 克隆方式
        object: 浅克隆 --depth 1
        statement: Firefly 博客仓库使用 --depth 1 浅克隆，只下载最新提交，速度更快且占用空间更小。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: git clone --depth 1 <你的仓库地址> /var/www/blog_firefly
        evidence_anchor: L164-L164
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客 site_url
      - 配置要求
      - 最终访问地址
      - src/config/siteConfig.ts 中的 site_url 必须改成最终访问地址；如果暂时只有 IP，则设为 http://<服务器IP>。
      - null
      - null
      - '`src/config/siteConfig.ts` 里的 `site_url` 必须改成最终访问地址。如果暂时只有 IP：


        ```ts

        site_url: "http://<服务器IP>",

        ```'
      fact:
        fact_id: fact_284532b2246bf64b0615e186b5df02529c00c87ebd446aa2a30a0ae24dbb38bf
        topic: 云服务器部署
        subject: Firefly 博客 site_url
        predicate: 配置要求
        object: 最终访问地址
        statement: src/config/siteConfig.ts 中的 site_url 必须改成最终访问地址；如果暂时只有 IP，则设为 http://<服务器IP>。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: '`src/config/siteConfig.ts` 里的 `site_url` 必须改成最终访问地址。如果暂时只有
          IP：


          ```ts

          site_url: "http://<服务器IP>",

          ```'
        evidence_anchor: L187-L191
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.97
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客相册和音乐资源
      - 上传要求
      - 单独上传
      - 如果相册、音乐文件没有提交进 Git，需要单独上传，否则构建出的相册为空、音乐会 404；不使用相册和音乐可以跳过，但需把 siteConfig.pages.gallery
        设为 false。
      - null
      - null
      - '如果你的相册、音乐文件没有提交进 Git，需要单独上传，否则构建出来的相册是空的、音乐会 404。


        **不使用相册和音乐可以跳过本节。** 但请记得把 `siteConfig.pages.gallery` 设为 `false`。'
      fact:
        fact_id: fact_6fee45d6124268ec95eab71f4379864da6eb44191424e0612e2e1759433d930f
        topic: 云服务器部署
        subject: Firefly 博客相册和音乐资源
        predicate: 上传要求
        object: 单独上传
        statement: 如果相册、音乐文件没有提交进 Git，需要单独上传，否则构建出的相册为空、音乐会 404；不使用相册和音乐可以跳过，但需把 siteConfig.pages.gallery
          设为 false。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: '如果你的相册、音乐文件没有提交进 Git，需要单独上传，否则构建出来的相册是空的、音乐会 404。


          **不使用相册和音乐可以跳过本节。** 但请记得把 `siteConfig.pages.gallery` 设为 `false`。'
        evidence_anchor: L206-L208
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.96
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客构建
      - 构建命令
      - pnpm install --frozen-lockfile 和 pnpm build
      - Firefly 博客在服务器上通过 pnpm install --frozen-lockfile 和 pnpm build 完成依赖安装与构建。
      - null
      - null
      - 'cd /var/www/blog_firefly

        pnpm install --frozen-lockfile

        pnpm build'
      fact:
        fact_id: fact_73b2216d727b752dac1bd78b41bc3149984c938e167a768b76105edacb20463a
        topic: 云服务器部署
        subject: Firefly 博客构建
        predicate: 构建命令
        object: pnpm install --frozen-lockfile 和 pnpm build
        statement: Firefly 博客在服务器上通过 pnpm install --frozen-lockfile 和 pnpm build 完成依赖安装与构建。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: 'cd /var/www/blog_firefly

          pnpm install --frozen-lockfile

          pnpm build'
        evidence_anchor: L238-L240
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.97
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客 pnpm build
      - 构建步骤
      - LQIP、静态页面、看板娘裁剪、字体子集化、Pagefind 索引
      - pnpm build 会依次生成图片占位数据（LQIP）、生成静态页面到 dist/、裁剪未使用的看板娘资源、进行字体子集化并生成 Pagefind
        搜索索引。
      - null
      - null
      - '`pnpm build` 会依次完成：


        1. 生成图片占位数据（LQIP）

        2. 生成静态页面到 `dist/`

        3. 裁剪未使用的看板娘资源

        4. 字体子集化

        5. 生成 Pagefind 搜索索引'
      fact:
        fact_id: fact_48d493703bdd55889bc7123e8094c29d570e02483cc53ad73bb9c858765e8bc6
        topic: 云服务器部署
        subject: Firefly 博客 pnpm build
        predicate: 构建步骤
        object: LQIP、静态页面、看板娘裁剪、字体子集化、Pagefind 索引
        statement: pnpm build 会依次生成图片占位数据（LQIP）、生成静态页面到 dist/、裁剪未使用的看板娘资源、进行字体子集化并生成
          Pagefind 搜索索引。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: '`pnpm build` 会依次完成：


          1. 生成图片占位数据（LQIP）

          2. 生成静态页面到 `dist/`

          3. 裁剪未使用的看板娘资源

          4. 字体子集化

          5. 生成 Pagefind 搜索索引'
        evidence_anchor: L243-L249
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.96
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客构建
      - 成功标志
      - dist/index.html 存在
      - 如果 dist/index.html 存在，说明 Firefly 博客构建成功。
      - null
      - null
      - 如果 `dist/index.html` 存在，说明构建成功。
      fact:
        fact_id: fact_8a0225774a1b6a5bbe5f32322f7bfbdc424ef68b6a58a2aa002c94ee27f92247
        topic: 云服务器部署
        subject: Firefly 博客构建
        predicate: 成功标志
        object: dist/index.html 存在
        statement: 如果 dist/index.html 存在，说明 Firefly 博客构建成功。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: 如果 `dist/index.html` 存在，说明构建成功。
        evidence_anchor: L262-L262
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客 Nginx 配置
      - 站点根目录
      - /var/www/blog_firefly/dist
      - Firefly 博客的 Nginx 配置中 root 指向 /var/www/blog_firefly/dist，并监听 80 端口。
      - null
      - null
      - "server {\n    listen 80;\n    server_name <服务器IP>;\n\n    root /var/www/blog_firefly/dist;\n\
        \    index index.html;"
      fact:
        fact_id: fact_58b06ca06a1373e0accff0cab018fa164acfa2c41b4c3f51d70c478498a21783
        topic: 云服务器部署
        subject: Firefly 博客 Nginx 配置
        predicate: 站点根目录
        object: /var/www/blog_firefly/dist
        statement: Firefly 博客的 Nginx 配置中 root 指向 /var/www/blog_firefly/dist，并监听 80
          端口。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: "server {\n    listen 80;\n    server_name <服务器IP>;\n\n  \
          \  root /var/www/blog_firefly/dist;\n    index index.html;"
        evidence_anchor: L275-L280
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.96
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客 Nginx 配置
      - 启用前检查
      - nginx -t 通过
      - Nginx 配置必须通过 nginx -t 检查，显示 syntax is ok 和 test is successful 后才能 reload。
      - null
      - null
      - '`nginx -t` 必须显示 `syntax is ok` 和 `test is successful`，否则不要 reload，按报错行号检查。'
      fact:
        fact_id: fact_b15f23e25a7835fd8ec0cc1ab29fd528d183380af54037e41d63d26d198a7115
        topic: 云服务器部署
        subject: Firefly 博客 Nginx 配置
        predicate: 启用前检查
        object: nginx -t 通过
        statement: Nginx 配置必须通过 nginx -t 检查，显示 syntax is ok 和 test is successful 后才能
          reload。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: '`nginx -t` 必须显示 `syntax is ok` 和 `test is successful`，否则不要
          reload，按报错行号检查。'
        evidence_anchor: L319-L319
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.97
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客线上验收
      - 预期状态码
      - 200 OK
      - 首页、文章页、rss.xml 和 sitemap-index.xml 的 curl 检查预期都返回 HTTP/1.1 200 OK。
      - null
      - null
      - 'curl -I http://<服务器IP>/

        curl -I http://<服务器IP>/posts/<你的第一篇文章>/

        curl -I http://<服务器IP>/rss.xml

        curl -I http://<服务器IP>/sitemap-index.xml

        ```


        预期都返回 `HTTP/1.1 200 OK`。'
      fact:
        fact_id: fact_a2b8ebbc84a478a2fd07ae88baadf9cff715f5db61a631082f8533859df41d6b
        topic: 云服务器部署
        subject: Firefly 博客线上验收
        predicate: 预期状态码
        object: 200 OK
        statement: 首页、文章页、rss.xml 和 sitemap-index.xml 的 curl 检查预期都返回 HTTP/1.1 200
          OK。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: 'curl -I http://<服务器IP>/

          curl -I http://<服务器IP>/posts/<你的第一篇文章>/

          curl -I http://<服务器IP>/rss.xml

          curl -I http://<服务器IP>/sitemap-index.xml

          ```


          预期都返回 `HTTP/1.1 200 OK`。'
        evidence_anchor: L339-L345
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.96
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客线上验收
      - 不存在地址的预期状态码
      - '404'
      - 访问不存在的地址预期返回 404，并显示自定义 404 页面。
      - null
      - null
      - 'curl -I http://<服务器IP>/not-exist-page

        ```


        预期返回 404，并显示自定义 404 页面。'
      fact:
        fact_id: fact_3228324bc1975bb132ec000d8dfa7b8ce04d8c9c679a239ef36c85a94d7db7be
        topic: 云服务器部署
        subject: Firefly 博客线上验收
        predicate: 不存在地址的预期状态码
        object: '404'
        statement: 访问不存在的地址预期返回 404，并显示自定义 404 页面。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: 'curl -I http://<服务器IP>/not-exist-page

          ```


          预期返回 404，并显示自定义 404 页面。'
        evidence_anchor: L350-L353
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.97
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客内容更新
      - 生效条件
      - 重新构建
      - 静态博客改了内容必须重新构建才会生效。
      - null
      - null
      - 静态博客和传统博客最大的区别：**改了内容必须重新构建才会生效**。
      fact:
        fact_id: fact_cf5382d37ab0dcb7b95a2ac0ab5820ae4b3b4a04d2bdfeea6aff175d015b9dca
        topic: 云服务器部署
        subject: Firefly 博客内容更新
        predicate: 生效条件
        object: 重新构建
        statement: 静态博客改了内容必须重新构建才会生效。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: 静态博客和传统博客最大的区别：**改了内容必须重新构建才会生效**。
        evidence_anchor: L367-L367
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客直接上传文章
      - 旧文章处理
      - 不会自动删除
      - 用 scp 直接上传文章不会删除服务器上多出来的旧文章，删除文章需要手动删服务器文件或在服务器上执行 git reset --hard。
      - null
      - null
      - 注意：`scp` 不会删除服务器上多出来的旧文章。删除文章需要手动删服务器文件，或在服务器上执行 `git reset --hard`。
      fact:
        fact_id: fact_f069c610d535738d92b5583e4ea5ef9e25cbdeb55ac98e5b792398aaaec46c15
        topic: 云服务器部署
        subject: Firefly 博客直接上传文章
        predicate: 旧文章处理
        object: 不会自动删除
        statement: 用 scp 直接上传文章不会删除服务器上多出来的旧文章，删除文章需要手动删服务器文件或在服务器上执行 git reset --hard。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: 注意：`scp` 不会删除服务器上多出来的旧文章。删除文章需要手动删服务器文件，或在服务器上执行 `git reset
          --hard`。
        evidence_anchor: L410-L410
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.96
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客构建产物回滚
      - 回滚方式
      - 用 dist.bak 替换 dist
      - 新构建页面异常时，可删除 dist 并将 dist.bak 重命名为 dist，然后 reload Nginx 来回滚构建产物。
      - null
      - null
      - 'cd /var/www/blog_firefly

        rm -rf dist

        mv dist.bak dist

        sudo systemctl reload nginx'
      fact:
        fact_id: fact_7f442a76ea90e687c14724369808c51be2e29ffb26e1ebd5e16058be7fd640a1
        topic: 云服务器部署
        subject: Firefly 博客构建产物回滚
        predicate: 回滚方式
        object: 用 dist.bak 替换 dist
        statement: 新构建页面异常时，可删除 dist 并将 dist.bak 重命名为 dist，然后 reload Nginx 来回滚构建产物。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: 'cd /var/www/blog_firefly

          rm -rf dist

          mv dist.bak dist

          sudo systemctl reload nginx'
        evidence_anchor: L447-L450
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客代码回滚
      - 历史拉取方式
      - git fetch --deepen=20
      - 浅克隆默认只有最新一次提交，需要回滚代码时先用 git fetch --deepen=20 拉取更多历史，再检出上一个正常提交并重新构建。
      - null
      - null
      - '浅克隆默认只有最新一次提交，`git log` 看不到更早的历史。需要先拉取更多历史：


        ```bash

        cd /var/www/blog_firefly

        git fetch --deepen=20 origin <分支名>

        git log --oneline -5

        git checkout <上一个正常提交>

        pnpm install --frozen-lockfile

        pnpm build

        ```'
      fact:
        fact_id: fact_8c7d6c33aa87b7e742a4b395b42922be8f911df1237661066f1536bb93316dd1
        topic: 云服务器部署
        subject: Firefly 博客代码回滚
        predicate: 历史拉取方式
        object: git fetch --deepen=20
        statement: 浅克隆默认只有最新一次提交，需要回滚代码时先用 git fetch --deepen=20 拉取更多历史，再检出上一个正常提交并重新构建。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: '浅克隆默认只有最新一次提交，`git log` 看不到更早的历史。需要先拉取更多历史：


          ```bash

          cd /var/www/blog_firefly

          git fetch --deepen=20 origin <分支名>

          git log --oneline -5

          git checkout <上一个正常提交>

          pnpm install --frozen-lockfile

          pnpm build

          ```'
        evidence_anchor: L455-L464
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.95
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客服务器
      - 禁止操作
      - git clean -fdx
      - 禁止在服务器执行 git clean -fdx，因为它会删除未入库的相册原图和音乐文件。
      - null
      - null
      - 1. **禁止在服务器执行 `git clean -fdx`。** 它会删除未入库的相册原图和音乐文件。
      fact:
        fact_id: fact_9a6bbf86247780ff6df5c62b2daa52b6f7abd41982e9f8dbc5553fea410686f5
        topic: 云服务器部署
        subject: Firefly 博客服务器
        predicate: 禁止操作
        object: git clean -fdx
        statement: 禁止在服务器执行 git clean -fdx，因为它会删除未入库的相册原图和音乐文件。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: 1. **禁止在服务器执行 `git clean -fdx`。** 它会删除未入库的相册原图和音乐文件。
        evidence_anchor: L470-L470
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客 dist 目录
      - 修改限制
      - 不要直接修改
      - 不要直接修改 dist/，它是构建产物，下次构建会被覆盖；要改内容应改 src/ 后重新构建。
      - null
      - null
      - 2. **不要直接修改 `dist/`。** `dist/` 是构建产物，下次构建会被覆盖。要改内容就改 `src/`，然后重新构建。
      fact:
        fact_id: fact_ff9b8e9cea2f940e66d2fbdf0de5589f913b2f3e71ea6a652e9231112bb30195
        topic: 云服务器部署
        subject: Firefly 博客 dist 目录
        predicate: 修改限制
        object: 不要直接修改
        statement: 不要直接修改 dist/，它是构建产物，下次构建会被覆盖；要改内容应改 src/ 后重新构建。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: 2. **不要直接修改 `dist/`。** `dist/` 是构建产物，下次构建会被覆盖。要改内容就改 `src/`，然后重新构建。
        evidence_anchor: L471-L471
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    - identity:
      - ff_firefly-tutorial-05-deploy-server_md_c5f103d0
      - 云服务器部署
      - Firefly 博客相册和音乐
      - Git 保护状态
      - 未入库则不受保护
      - 相册和音乐如果没有入库，就不受 Git 保护；换服务器、重装系统、清理仓库前务必先备份这两类文件。
      - null
      - null
      - 3. **相册和音乐如果没有入库，就不受 Git 保护。** 换服务器、重装系统、清理仓库前，务必先备份这两类文件。
      fact:
        fact_id: fact_accf00c55d0624d1c9c176aac49cc5bd3dd68bde0a0b2edc52cf944b61ecf173
        topic: 云服务器部署
        subject: Firefly 博客相册和音乐
        predicate: Git 保护状态
        object: 未入库则不受保护
        statement: 相册和音乐如果没有入库，就不受 Git 保护；换服务器、重装系统、清理仓库前务必先备份这两类文件。
        visibility: public
        source_doc_id: ff_firefly-tutorial-05-deploy-server_md_c5f103d0
        evidence_quote: 3. **相册和音乐如果没有入库，就不受 Git 保护。** 换服务器、重装系统、清理仓库前，务必先备份这两类文件。
        evidence_anchor: L472-L472
        valid_from: null
        valid_to: null
        status: current
        supersedes_id: null
        confidence: 0.98
        extracted_by: deepseek-flash
        created_at: '2026-12-29T08:32:02+00:00'
        updated_at: '2026-12-29T08:32:02+00:00'
    reviews: []
---

## 摘要

本文介绍 Firefly 博客的第一条部署路线：购买云服务器，在服务器上安装 Git、Node.js 22、pnpm 和 Nginx，拉取并构建代码，配置 Nginx 后通过公网 IP 访问站点。文中还说明了相册与音乐资源上传、日常更新、备份回滚、常见问题及三条操作红线。

## 主张

- Firefly 博客有云服务器和免费部署两条路线，只需要选一条；本篇是第一条路线。（`fact_aec3feccded04cb68b5b08e4519002561df5982f909feeb677d1fd8d46caa55c`，`L4-L4`，现行）
- Firefly 博客服务器配置建议为 2 核 2 GB 起步；1 GB 也能运行，但构建容易内存不足。（`fact_e34832ead02039ecc92333b3455ab0a61df688fd3e77fa2efb0d75526378db66`，`L17-L17`，现行）
- Firefly 博客服务器系统盘建议为 40 GB 以上。（`fact_6e76aa7060d0521ced07f3849619ee27c4ea61e346c5f732a484062676928f18`，`L18-L18`，现行）
- Firefly 博客服务器操作系统建议使用 Ubuntu 22.04 或 24.04 LTS，新手首选。（`fact_d851f615d24add32ac1ce0c4eedba546c4e07d7f83eacb0352d20d7cf98c75cb`，`L19-L19`，现行）
- 个人博客使用 1 到 3 Mbps 固定带宽足够。（`fact_e16e7c1a7b571f5f4fa33e470e7bde5e43c8ceda41825085ac26e1099518afc1`，`L21-L21`，现行）
- 使用公网 IP 直接访问 Firefly 博客不需要域名备案；只有绑定国内服务器域名时才涉及备案。（`fact_163c97f8ad6021312d373086406ec7355b5f6091d5ac37c45f204122d2770bcf`，`L25-L25`，现行）
- Firefly 博客服务器安全组或防火墙需要放行 22、80 和 443 端口，其中 443 用于后续启用 HTTPS，为可选项。（`fact_268bd3b17ebd9f35087df3c0265ee03d289870f6f93147adbd7d89e1e9a04a99`，`L29-L35`，现行）
- Firefly 博客服务器需要安装 Git、Node.js 22、pnpm 和 Nginx。（`fact_2d1edd138de0fa925814c3184694f49f3a06fe086799fa713d7837ef4b2e7da0`，`L97-L97`，现行）
- Firefly 博客服务器上的 Node.js 版本必须不低于 v22.23.0。（`fact_79c052743967cb318558c0f3e5d68ff19b4264ad529713aec56a50432c830e58`，`L127-L127`，现行）
- Firefly 博客服务器上的 pnpm 版本应为 11.22.0。（`fact_81207df0a049b25ae5b6fcdd256034f2359712920d613de907e93388f0dd4401`，`L128-L128`，现行）
- 如果服务器内存只有 1 GB，建议先加 2 GB Swap，否则 pnpm build 可能被系统杀掉。（`fact_57ace9a5d08b2f0f0b471396c218b0c91de15c5c4bec5857a98f0fdd7e4df1b7`，`L135-L135`，现行）
- Firefly 博客代码准备放在 /var/www/blog_firefly 目录，并调整目录所有者以便后续克隆、安装和构建不需要 sudo。（`fact_37bcad1c2481dd52c7a489e999079486a541bb1ed820fc2d7049f60ff4080c37`，`L153-L154`，现行）
- Firefly 博客仓库使用 --depth 1 浅克隆，只下载最新提交，速度更快且占用空间更小。（`fact_bc7e00db8de6e59c5b896ac4a483df1b28079923daa5e67a9c8fbddc7e9d79c6`，`L164-L164`，现行）
- src/config/siteConfig.ts 中的 site_url 必须改成最终访问地址；如果暂时只有 IP，则设为 http://<服务器IP>。（`fact_284532b2246bf64b0615e186b5df02529c00c87ebd446aa2a30a0ae24dbb38bf`，`L187-L191`，现行）
- 如果相册、音乐文件没有提交进 Git，需要单独上传，否则构建出的相册为空、音乐会 404；不使用相册和音乐可以跳过，但需把 siteConfig.pages.gallery 设为 false。（`fact_6fee45d6124268ec95eab71f4379864da6eb44191424e0612e2e1759433d930f`，`L206-L208`，现行）
- Firefly 博客在服务器上通过 pnpm install --frozen-lockfile 和 pnpm build 完成依赖安装与构建。（`fact_73b2216d727b752dac1bd78b41bc3149984c938e167a768b76105edacb20463a`，`L238-L240`，现行）
- pnpm build 会依次生成图片占位数据（LQIP）、生成静态页面到 dist/、裁剪未使用的看板娘资源、进行字体子集化并生成 Pagefind 搜索索引。（`fact_48d493703bdd55889bc7123e8094c29d570e02483cc53ad73bb9c858765e8bc6`，`L243-L249`，现行）
- 如果 dist/index.html 存在，说明 Firefly 博客构建成功。（`fact_8a0225774a1b6a5bbe5f32322f7bfbdc424ef68b6a58a2aa002c94ee27f92247`，`L262-L262`，现行）
- Firefly 博客的 Nginx 配置中 root 指向 /var/www/blog_firefly/dist，并监听 80 端口。（`fact_58b06ca06a1373e0accff0cab018fa164acfa2c41b4c3f51d70c478498a21783`，`L275-L280`，现行）
- Nginx 配置必须通过 nginx -t 检查，显示 syntax is ok 和 test is successful 后才能 reload。（`fact_b15f23e25a7835fd8ec0cc1ab29fd528d183380af54037e41d63d26d198a7115`，`L319-L319`，现行）
- 首页、文章页、rss.xml 和 sitemap-index.xml 的 curl 检查预期都返回 HTTP/1.1 200 OK。（`fact_a2b8ebbc84a478a2fd07ae88baadf9cff715f5db61a631082f8533859df41d6b`，`L339-L345`，现行）
- 访问不存在的地址预期返回 404，并显示自定义 404 页面。（`fact_3228324bc1975bb132ec000d8dfa7b8ce04d8c9c679a239ef36c85a94d7db7be`，`L350-L353`，现行）
- 静态博客改了内容必须重新构建才会生效。（`fact_cf5382d37ab0dcb7b95a2ac0ab5820ae4b3b4a04d2bdfeea6aff175d015b9dca`，`L367-L367`，现行）
- 用 scp 直接上传文章不会删除服务器上多出来的旧文章，删除文章需要手动删服务器文件或在服务器上执行 git reset --hard。（`fact_f069c610d535738d92b5583e4ea5ef9e25cbdeb55ac98e5b792398aaaec46c15`，`L410-L410`，现行）
- 新构建页面异常时，可删除 dist 并将 dist.bak 重命名为 dist，然后 reload Nginx 来回滚构建产物。（`fact_7f442a76ea90e687c14724369808c51be2e29ffb26e1ebd5e16058be7fd640a1`，`L447-L450`，现行）
- 浅克隆默认只有最新一次提交，需要回滚代码时先用 git fetch --deepen=20 拉取更多历史，再检出上一个正常提交并重新构建。（`fact_8c7d6c33aa87b7e742a4b395b42922be8f911df1237661066f1536bb93316dd1`，`L455-L464`，现行）
- 禁止在服务器执行 git clean -fdx，因为它会删除未入库的相册原图和音乐文件。（`fact_9a6bbf86247780ff6df5c62b2daa52b6f7abd41982e9f8dbc5553fea410686f5`，`L470-L470`，现行）
- 不要直接修改 dist/，它是构建产物，下次构建会被覆盖；要改内容应改 src/ 后重新构建。（`fact_ff9b8e9cea2f940e66d2fbdf0de5589f913b2f3e71ea6a652e9231112bb30195`，`L471-L471`，现行）
- 相册和音乐如果没有入库，就不受 Git 保护；换服务器、重装系统、清理仓库前务必先备份这两类文件。（`fact_accf00c55d0624d1c9c176aac49cc5bd3dd68bde0a0b2edc52cf944b61ecf173`，`L472-L472`，现行）

## 相关

（暂无已核实的双链）

## 来源

- 原始文档：`ff_firefly-tutorial-05-deploy-server_md_c5f103d0`（`public/raw/firefly/ff_firefly-tutorial-05-deploy-server_md_c5f103d0.md`）
