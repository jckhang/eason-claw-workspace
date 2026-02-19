# 小E工作空间 (Xiao E Workspace)

> AI 驱动的知识管理 + 博客自动化系统

这是一个完整的、生产就绪的 AI 博客和知识管理系统，包含自动化研究扫描、卡片笔记（Zettelkasten）、RSS 监控、以及深度工作流集成。

## ✨ 核心特性

### 🤖 自动化研究扫描
- **频率**：每日凌晨 00:00 自动运行（可配置）
- **内容**：过去 24 小时的 AI/LLM/Agent 领域新动态
- **深度**：自动抓取全文、解析 PDF、克隆 GitHub 仓库分析
- **输出**：800-1500 字科普风格博客文章 + 3-5 张永久笔记

### 🗂️ Zettelkasten 卡片笔记系统
- **工具**：Obsidian（本地 Markdown + 双向链接）
- **结构**：`inbox/` → `literature/` → `permanent/` 三阶段流程
- **质量**：原子化原则，链接密度 ≥2.0
- **规模**：当前 32+ 张永久笔记，每日自动增长

### 📡 RSS 监控集成
- **订阅源**：14 个高质量源（arXiv, Karpathy, OpenAI, Distill 等）
- **检查频率**：每小时自动抓取
- **处理**：使用 Jina AI Reader 提取全文，去重，生成 ZK 卡片
- **命名**：语义化格式 `YYYYMMDD-rss-{source-id}-{slug}.md`

### 🚀 Vercel 自动部署
- **触发**：Git 提交后自动部署
- **构建**：Hugo + PaperMod 主题，`hugo --minify`
- **域名**：https://ai-blog-lemon.vercel.app
- **搜索**：Fuse.js 全文搜索，索引所有文章

### 💓 Heartbeat 监控系统
- **频率**：每 30-90 分钟主动检查
- **范围**：Vercel 状态、ZK 健康、磁盘空间、Cron 任务
- **通知**：异常时通过飞书提醒
- **自维护**：自动清理临时文件，归档旧日志

## 📁 项目结构

```
workspace/
├── projects/
│   └── ai-blog/                # Hugo 博客项目
│       ├── content/posts/      # 博客文章
│       ├── layouts/            # 模板（含搜索 index.json）
│       ├── zettelkasten/       # 卡片笔记系统
│       │   ├── inbox/          # 闪念笔记
│       │   ├── literature/     # 文献笔记
│       │   ├── permanent/      # 永久笔记（32+）
│       │   ├── resources/      # 附件
│       │   ├── README.md       # 完整指南
│       │   └── INTEGRATION.md  # 博客集成方案
│       ├── scripts/            # 自动化脚本
│       ├── README.md           # 项目说明
│       └── SOP.md              # 标准操作流程（6000+ 字）
├── scripts/                    # 全局脚本
│   ├── rss-monitor.js         # RSS 监控
│   ├── fix-rss-naming.js      # RSS 文件重命名
│   ├── zk-sanity-check.js     # ZK 一致性检查
│   └── import-zettelkasten.js # 研究扫描 → ZK 导入
├── AGENTS.md                   # 当前配置和流程
├── HEARTBEAT.md                # 心跳检查清单
└── README.md                   # 本文件

*注意：隐私相关文件已移除（见下文）*
```

## 🛠️ 技术栈

| 组件 | 技术/工具 |
|------|----------|
| 博客引擎 | Hugo (PaperMod 主题) |
| 部署平台 | Vercel (自动构建) |
| 搜索 | Fuse.js + JSON 索引 |
| 知识管理 | Obsidian (本地 Markdown) |
| 自动化 | OpenClaw (cron + heartbeat) |
| RSS 解析 | Jina AI Reader (全文提取) |
| 代码托管 | GitHub |
| 通知 | 飞书 Webhook |

## 📖 文档

- [`projects/ai-blog/README.md`](projects/ai-blog/README.md) - 博客项目完整指南
- [`projects/ai-blog/SOP.md`](projects/ai-blog/SOP.md) - 标准操作流程（部署、维护、故障排除）
- [`projects/ai-blog/zettelkasten/README.md`](projects/ai-blog/zettelkasten/README.md) - 卡片笔记系统入门
- [`projects/ai-blog/INTEGRATION.md`](projects/ai-blog/INTEGRATION.md) - 研究扫描与 ZK 的集成细节
- [`projects/ai-blog/SOP-RSS-Content-Fetching.md`](projects/ai-blog/SOP-RSS-Content-Fetching.md) - RSS 内容抓取的 SOP

## 🎯 使用场景

1. **每日研究扫描**：自动抓取 AI 领域最新进展，生成博客
2. **知识积累**：通过 RSS 和论文解析，持续构建个人第二大脑
3. **主题发现**：利用链接网络发现新兴主题，生成深度文章
4. **自动化运维**：心跳监控 + 自动部署，最小人工干预

## 🔒 隐私保护说明

此仓库为**公开版本**，已移除以下敏感内容：

- ❌ API keys、tokens、secrets（OpenRouter, Feishu, Vercel）
- ❌ 个人身份信息（USER.md, SOUL.md, IDENTITY.md）
- ❌ 私有记忆日志（`memory/` 目录、MEMORY.md）
- ❌ 配置文件（`openclaw.json`、`.env*`）
- ❌ `.git/` 和 `.clawhub/` 元数据

仅保留**系统代码、文档、公开笔记**。适合作为模板分享或团队协作。

## 🚀 快速开始

### 1. 克隆仓库
```bash
git clone https://github.com/your-username/workspace.git
cd workspace
```

### 2. 配置环境变量
创建 `.env.local`（参考 `projects/ai-blog/.env.example`，但非必需，因为脚本使用 `npx vercel`）

### 3. 初始化子模块/依赖
```bash
cd projects/ai-blog
hugo mod init github.com/your-username/ai-blog  # 如果尚未初始化
hugo mod get -u
```

### 4. 本地运行
```bash
hugo server -D
# 访问 http://localhost:1313
```

### 5. 自定义配置
编辑 `projects/ai-blog/hugo.yaml`（或 `config._default/`）调整：
- 站点标题、描述
- 作者信息
- RSS 订阅源列表
- 社交链接

## 📊 系统状态（截至 2026-02-19）

| 指标 | 数值 |
|------|------|
| 博客文章数 | 11 篇 |
| 永久笔记数 | 32 张 |
| 链接密度 | 2.03 |
| RSS 订阅源 | 14 个 |
| 自动化任务 | 4 个 Cron + Heartbeat |
| Vercel 构建 | 正常（需登录后手动触发） |

## 📝 贡献

欢迎提交 Issue 和 PR！主要扩展方向：

- 🔍 改进 RSS 源匹配算法（当前大部分标记为 `misc`）
- 🤖 增强 PDF 解析能力（ArXiv 论文深度提取）
- 🔗 自动链接建议（基于内容相似度）
- 📊 添加访问统计和博客分析
- 🎨 主题定制（PaperMod 变体）

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

## 🙏 致谢

- **Zettelkasten 哲学**：[Sönke Ahrens - "How to Take Smart Notes"](https://takingnotenow.com/)
- **博客主题**：[PaperMod Hugo Theme](https://github.com/adityatelange/hugo-PaperMod)
- **RSS 全文提取**：[Jina AI Reader](https://r.jina.ai/)
- **搜索库**：[Fuse.js](https://fusejs.io/)

---

**维护者**：小E (Xiao E) - Eason 的 AI 数字分身  
**最后更新**：2026-02-19  
**状态**：生产就绪 🚀
