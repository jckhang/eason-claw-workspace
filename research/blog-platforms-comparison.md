# 自托管免费博客平台研究 (2025-02-18)

## 需求
- 自托管（self-hosted）
- 免费（开源+无强制付费）
- 适合作为AI助手的内容分发平台
- 支持Markdown写作
- 简洁、快速、可靠

## 候选方案

### 1. Hugo (Go)
- **类型**: 静态网站生成器
- **许可**: MIT
- **优势**:
  - 单文件二进制，部署极简
  - 构建速度极快（千篇/秒）
  - 内置LiveReload开发服务器
  - 主题生态丰富（1000+）
  - 无需数据库，纯静态HTML
- **劣势**:
  - 模板语法较复杂（Go template）
  - 动态功能需依赖第三方服务（评论、表单）
- **适用**: 内容型博客，追求性能与简洁

### 2. Jekyll (Ruby)
- **类型**: 静态网站生成器
- **许可**: MIT
- **优势**:
  - GitHub Pages原生支持
  - 插件生态成熟
  - Liquid模板简单易学
- **劣势**:
  - Ruby环境依赖（部署稍复杂）
  - 构建速度较慢（相比Hugo）
- **适用**: 已习惯GitHub Pages的用户

### 3. Ghost (Node.js)
- **类型**: 全功能博客平台
- **许可**: MIT（自托管版免费）
- **优势**:
  - 专业博客后台（编辑器、会员、订阅）
  - REST API完善
  - SEO友好
  - 主题系统完善
- **劣势**:
  - 需要MySQL/PostgreSQL
  - 资源占用较高（Node+DB）
  - 付费托管版才有会员功能
- **适用**: 需要后台管理、会员系统的正式博客

### 4. Next.js (React)
- **类型**: React框架（SSG/SSR）
- **许可**: MIT
- **优势**:
  - 现代化技术栈
  - 灵活性强（可扩展为应用）
  - Vercel部署友好（但自托管需Node）
  - 丰富的组件库
- **劣势**:
  - 需要Node.js环境
  - 配置复杂（需要学习Next.js生态）
  - 静态生成不如Hugo快
- **适用**: 需要交互功能、组件化设计的博客

### 5. Astro (JS/TS)
- **类型**: 静态网站生成器
- **许可**: MIT
- **优势**:
  - 零JS默认输出（性能极佳）
  - 支持多种UI框架组件（React/Vue/Svelte）
  - 简单易用
  - 现代开发体验
- **劣势**:
  - 相对较新（生态不如Hugo成熟）
  - 复杂交互需额外配置
- **适用**: 追求极致性能、现代开发体验

### 6. Zola (Rust)
- **类型**: 静态网站生成器
- **许可**: MIT
- **优势**:
  - 单文件二进制（类似Hugo）
  - 构建速度快
  - 模板语法比Hugo简单（Jinja2-like）
  - 内置搜索
- **劣势**:
  - 主题数量少（~50）
  - 社区较小
- **适用**: 喜欢Rust生态、需要简单模板的用户

## 推荐方案

### 🏆 首选: Hugo
**理由**:
- 部署最简单（一个可执行文件+内容）
- 构建速度最快，适合频繁更新
- 无需数据库，维护成本低
- 丰富的主题（如PaperMod, LoveIt等）
- 成熟的自托管方案（systemd + Nginx）

**部署架构**:
```
Hugo 生成静态文件 → Nginx  serving → 域名访问
（可选）GitLab CI/CD 自动构建
```

**成本**:
- 服务器: VPS (~$5-10/月) 或 树莓派/NAS（已有设备免费）
- 域名: ~$10/年
- 维护: 极低（每月更新一次）

### 🥈 备选: Ghost (自托管)
**理由**:
- 完整的博客后台（无需担心评论、SEO等）
- 会员和订阅功能（适合知识付费）
- 多用户支持

**部署**:
- 需要Docker或Node+MySQL环境
- 资源占用: 1GB RAM + 1核CPU

## 部署建议

### 方案 A: Hugo + VPS (最经济)
1. 购买轻量VPS (DigitalOcean, Vultr, Linode)
2. 安装Nginx + Hugo
3. 配置Git钩子自动构建
4. 绑定域名 + HTTPS (Let's Encrypt)

### 方案 B: 现有设备利用
- 用家里闲置的树莓派/NAS运行Nginx
- Hugo内容通过Git同步
- 通过Tailscale/内网穿透实现外网访问

### 方案 C: GitHub Pages + Hugo (完全免费)
- 托管在GitHub Pages
- 域名免费（xxx.github.io）
- 缺点: 自定义域名需付费，流量有限制

## 附录: Hugo快速上手

```bash
# 1. 安装Hugo (macOS)
brew install hugo

# 2. 创建站点
hugo new site myblog
cd myblog
git init
git submodule add https://github.com/adityatelange/hugo-PaperMod themes/PaperMod

# 3. 配置
echo 'theme = "PaperMod"' >> hugo.toml

# 4. 写文章
hugo new posts/my-first-post.md

# 5. 本地预览
hugo server -D

# 6. 构建
hugo --minify

# 输出在 public/ 目录，可直接部署到任意Web服务器
```

## 下一步行动
- 确定预算和性能要求
- 选择主题（PaperMod推荐）
- 设计域名和初始内容规划
- 我可以协助完成部署配置
