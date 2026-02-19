---
name: step-search
description: 使用 Stepsearch API（基于 Google）进行网络搜索。支持中文搜索，返回结构化的结果（标题、URL、摘要、来源、发布时间）。使用场景：需要高质量、可编程的网络搜索结果，特别是中文内容搜索。配置 STEPSEARCH_AUTH_KEY 环境变量后即可使用。
---

# Step Search

## 概述

Step Search 技能提供通过 Stepsearch API 进行网络搜索的能力。返回结构化的 JSON 数据，便于程序化处理和集成到工作流中。

**主要特点：**
- 基于 Google 搜索，中文优化（`mkt=zh-CN`）
- 返回结构化数据（标题、URL、摘要、来源、时间戳）
- 支持自定义结果数量（`topk` 参数）
- 适合自动化任务、信息收集、市场调研等场景

## 快速开始

### 1. 配置环境变量

```bash
export STEPSEARCH_AUTH_KEY="your_auth_key_here"
# 可选：自定义 API 地址
# export STEPSEARCH_BASE_URL="https://your-stepsearch-endpoint.com"
```

### 2. 执行搜索

```python
from skills.step-search.scripts.step_search import search

result = await search("Minimax M2.5 发布了什么", topk=5)

# result 结构：
# {
#   "query": "...",
#   "search_id": "...",
#   "total_results": 5,
#   "time_cost_ms": 1234,
#   "results": [
#     {
#       "title": "结果标题",
#       "url": "https://...",
#       "site": "来源网站",
#       "published_time": "发布时间",
#       "snippet": "摘要内容",
#       "content": "详细内容（如有）"
#     },
#     ...
#   ]
# }
```

## 使用示例

### 简单搜索
```python
result = await search("上海天气")
for r in result["results"]:
    print(f"{r['title']}\n{r['url']}\n{r['snippet']}\n")
```

### 批量查询（配合异步）
```python
import asyncio

queries = ["AI 最新动态", "OpenClaw 教程", "Python 异步编程"]
tasks = [search(q) for q in queries]
results = await asyncio.gather(*tasks)
```

### 提取关键信息
```python
def extract_urls(result):
    return [r["url"] for r in result["results"]]

def get_snippets(result):
    return {r["title"]: r["snippet"] for r in result["results"]}
```

## 错误处理

```python
import aiohttp
from skills.step-search.scripts.step_search import StepsearchError

try:
    result = await search("测试查询")
except StepsearchError as e:
    print(f"Stepsearch API 错误: {e}")
except aiohttp.ClientError as e:
    print(f"网络错误: {e}")
```

## 技术细节

### API 参数
- `query` (str, 必需): 搜索关键词
- `topk` (int, 默认 10): 返回结果数量（建议 1-20）
- 其他固定参数：
  - `mkt=zh-CN`（中文市场）
  - `location=CN`（中国地区）
  - `engine=google`（Google 搜索引擎）

### 返回格式
结果已从原始 XML 格式转换为易处理的 Python 字典。如果原始结果包含详细内容（`content`），会与摘要（`snippet`）分开存储。

## 资源说明

本技能包含：
- **scripts/step_search.py** - 核心搜索客户端，可直接导入使用
- **references/** - 暂不需要

## 故障排除

**问题：`STEPSEARCH_AUTH_KEY is required`**
解决：设置正确的认证密钥环境变量

**问题：网络超时**
解决：检查网络连接，或调整客户端 `timeout` 参数

**问题：无搜索结果**
检查：关键词是否过偏，或尝试更通用的查询词
