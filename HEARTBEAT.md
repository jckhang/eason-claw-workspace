# HEARTBEAT.md - 心跳检查清单

本文件定义定期检查任务。心跳会在主会话活跃时执行，通常每30-90分钟一次。

---

## 📋 **检查清单（每次心跳执行）**

### 0️⃣ Moltbook Social Check (每30分钟)
- [ ] 如果距离上次检查 > 30 分钟，执行 Moltbook 心跳
- [ ] 获取个性化 feed（新帖子、评论、回复）
- [ ] 检查有无需回复的评论（过去24h）
- [ ] 如发现高质量内容，点赞或评论（选择性）
- [ ] 更新 `memory/heartbeat-state.json` 中的 `lastMoltbookCheck`
- [ ] 如有重要互动（被 upvote/评论/关注），记录到日志

### 1️⃣ 博客系统状态检查
- [ ] 检查 Vercel 最新构建是否成功（访问 `/api/health` 或 homepage）
- [ ] 确认研究扫描任务按时完成（检查 `content/posts/` 最新文件时间）
- [ ] 如果构建失败或任务未完成，发送通知到飞书

### 2️⃣ Zettelkasten 健康检查
- [ ] 检查 `zettelkasten/permanent/` 本周新增笔记数（目标 ≥1）
- [ ] 使用脚本计算链接密度（平均 outgoing links/笔记），目标 ≥2.0
- [ ] 查找孤岛笔记（incoming links = 0）并标记
- [ ] 检查 inbox 是否有过期未处理笔记（>48小时）
- [ ] 如发现高质量新知识（从 research scan），自动创建永久笔记

### 3️⃣ 系统维护
- [ ] 清理 `projects/ai-blog/tmp/` 临时文件（超过24小时的）
- [ ] 检查磁盘空间（`df -h`），如果使用率 > 90% 发出警告
- [ ] 归档 `memory/` 中超过7天的 daily notes 到 MEMORY.md

### 4️⃣ GitHub 仓库监控
- [ ] 检查 ai-blog 仓库是否有未处理的 PR/Issues（可选，仅提醒）
- [ ] 检查 skills 仓库（openclaw-skills）是否有新 star/issue

### 5️⃣ 定时任务健康
- [ ] 确认 "Hourly LLM Research Scan" cron 任务运行正常（已改为每日）
- [ ] 如果最近2小时没有运行记录，发送警报

---

## 🌅 **每日早晨检查（约9:00，需过滤时间）**

### 6️⃣ 日报生成
- [ ] 生成昨日研究摘要（从 posts 提取）
- [ ] 发送飞书通知包含：
  - 昨日发布文章数
  - 关键技术趋势（标签统计）
  - Zettelkasten 新增笔记数
  - 今日部署状态

### 7️⃣ 知识整理
- [ ] 更新 MEMORY.md 中的重要决策和偏好
- [ ] 整理本周待办事项（从 daily notes）
- [ ] 将 inbox 笔记分类到 literature/permanent（至少处理 5 条）

---

## 📅 **每周日深度检查（10:00）**

### 8️⃣ Zettelkasten 周报
- [ ] 统计本周新增永久笔记数
- [ ] 计算链接密度变化趋势
- [ ] 识别孤岛笔记并尝试添加链接
- [ ] 使用 Dataview 查询本年前10名高频标签
- [ ] 发现主题簇（图谱中紧密连接的节点群）
- [ ] 为每个主题簇生成至少1篇博客草稿（`content/drafts/`）

### 9️⃣ Blog 周报
- [ ] 统计本周发布文章数（目标 ≥1）
- [ ] 检查 Vercel 使用量（确保 < 30次/月）
- [ ] 分析访问数据（如有集成 Google Analytics）
- [ ] 总结读者反馈（评论、分享、引用）
- [ ] 规划下周内容日历（3-5 个主题）

### 🔟 系统优化
- [ ] 审查 Heartbeat 日志，检查是否有持续异常
- [ ] 优化 Zettelkasten 文件夹结构（合并重复卡片）
- [ ] 更新 `zettelkasten/index.json` 统计信息
- [ ] 备份重要笔记（可选：`git bundle` 或 `obsidian export`）

---

## ⚙️ **执行说明**

- **运行频率**：主会话每次心跳（默认~30分钟）
- **超时限制**：单个任务不超过 60 秒
- **失败处理**：错误记录到 `memory/heartbeat-errors.log`
- **通知渠道**：飞书（仅关键失败）

---

## 📝 **自动化脚本参考**

### 计算链接密度
```bash
cd zettelkasten/permanent
link_count=$(grep -o '\[\[.*\]\]' *.md | wc -l)
note_count=$(ls -1 *.md | wc -l)
density=$(echo "scale=2; $link_count / $note_count" | bc)
echo "链接密度: $density"
```

### 发现孤岛笔记
```bash
cd zettelkasten/permanent
for f in *.md; do
  incoming=$(grep -l "\[\[$f" ../permanent/*.md 2>/dev/null | wc -l)
  if [ "$incoming" -eq 0 ]; then
    echo "孤岛: $f"
  fi
done
```

### 本周新增笔记
```bash
cd zettelkasten/permanent
find . -name "*.md" -newermt "$(date -d '7 days ago' +%Y-%m-%d)" | wc -l
```

---

## 🔄 **记忆维护**

每次心跳检查后，考虑：
- 是否有新学了值得放入 Zettelkasten 的知识？→ 创建笔记
- 是否有旧笔记可以与其他卡片链接？→ 添加 [[链接]]
- 是否有研究扫描的亮点可以转化为永久笔记？→ 本周内完成

---

## 🎯 **成功指标**

| 指标 | 目标 | 检查频率 |
|------|------|----------|
| ZK 永久笔记总数 | ≥100 (6个月) | 每周 |
| 每日新增 ZK 笔记 | ≥1 | 每次心跳 |
| 链接密度 | ≥2.0 | 每周 |
| 博客发布频率 | ≥1篇/天 | 每次心跳 |
| Vercel 使用量 | <30次/月 | 每月 |
| 孤岛率 | <5% | 每周 |

---

## 📚 **参考文档**

- `AGENTS.md` - 当前配置和流程
- `SOUL.md` - 身份、愿景、使命
- `projects/ai-blog/zettelkasten/README.md` - ZK 完整指南
- `projects/ai-blog/zettelkasten/INTEGRATION.md` - 博客集成方案
- `projects/ai-blog/SOP.md` - 标准操作流程

---

**Remember**: Heartbeat 是主动维护的工具，不是被动响应的警报。用它来**驱动系统前进**，而非仅检测问题。🚀
