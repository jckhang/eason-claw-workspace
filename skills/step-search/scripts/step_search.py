"""
Step Search Skill

使用 Stepsearch API 进行网络搜索。
"""

import os
import json
import aiohttp
from typing import Dict, Any, Optional
from urllib.parse import urljoin

class StepsearchError(Exception):
    """Stepsearch API 错误"""
    pass

class StepSearchClient:
    """Stepsearch API 客户端"""

    DEFAULT_BASE_URL = "https://staging-stepsearch-enginemixer.stepfun-inc.com"

    def __init__(
        self,
        base_url: Optional[str] = None,
        auth_key: Optional[str] = None,
        timeout: float = 30.0,
    ) -> None:
        """初始化客户端

        Args:
            base_url: API 基础 URL，默认从 STEPSEARCH_BASE_URL 环境变量读取
            auth_key: 认证密钥，默认从 STEPSEARCH_AUTH_KEY 环境变量读取
            timeout: 请求超时时间（秒）

        Raises:
            ValueError: 如果未提供 auth_key 且环境变量也未设置
        """
        self.base_url = base_url or os.environ.get("STEPSEARCH_BASE_URL") or self.DEFAULT_BASE_URL
        self.auth_key = auth_key or os.environ.get("STEPSEARCH_AUTH_KEY")
        self.timeout = timeout

        if not self.auth_key:
            raise ValueError(
                "STEPSEARCH_AUTH_KEY environment variable is required but not set"
            )

    async def search(self, query: str, topk: int = 10) -> Dict[str, Any]:
        """执行搜索查询

        Args:
            query: 搜索关键词
            topk: 返回结果数量（默认 10）

        Returns:
            格式化后的搜索结果字典

        Raises:
            StepsearchError: API 返回错误
            aiohttp.ClientError: HTTP 请求失败
        """
        url = urljoin(self.base_url, "/v1/search")
        headers = {"x-stepsearch-auth": self.auth_key}

        request_params = {
            "topk": topk,
            "query": query,
            "mkt": "zh-CN",
            "location": "CN",
            "app_id": 6,
            "channel": "default",
            "abparams": json.dumps({
                "enable_abparams": True,
                "mixer_params": {"fusion_engine_results": True},
                "retriever_params": {
                    "engine_fusion_items": [
                        {"engine_name": "google", "fusion_num": 2}
                    ]
                },
            }),
        }

        timeout = aiohttp.ClientTimeout(total=self.timeout)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url, params=request_params, headers=headers) as response:
                response.raise_for_status()
                response_json = await response.json()

        if "error" in response_json:
            error = response_json["error"]
            error_msg = error.get("message", "Unknown error")
            error_type = error.get("type", "unknown")
            raise StepsearchError(f"{error_type}: {error_msg}")

        return self._format_search_result(response_json)

    def _format_search_result(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """格式化搜索结果为易读结构

        Args:
            result: API 原始响应

        Returns:
            格式化后的结果
        """
        formatted = {
            "query": result.get("query", ""),
            "search_id": result.get("search_id", ""),
            "total_results": len(result.get("search_results", [])),
            "time_cost_ms": result.get("time_cost_ms", 0),
            "results": []
        }

        for item in result.get("search_results", []):
            formatted_item = {
                "title": item.get("title", "无标题"),
                "url": item.get("url", ""),
                "site": item.get("site", ""),
                "published_time": item.get("time", ""),
                "snippet": item.get("snippet", ""),
            }
            # 如果有详细内容且与摘要不同，也包含
            content = item.get("content", "")
            if content and content.strip() and content != item.get("snippet", ""):
                formatted_item["content"] = content[:1024]  # 截断过长内容

            formatted["results"].append(formatted_item)

        return formatted


async def search(query: str, topk: int = 10) -> Dict[str, Any]:
    """便捷函数：执行搜索

    Args:
        query: 搜索关键词
        topk: 结果数量

    Returns:
        格式化搜索结果

    Example:
        result = await search("上海天气")
        print(json.dumps(result, ensure_ascii=False, indent=2))
    """
    client = StepSearchClient()
    return await client.search(query, topk)


if __name__ == "__main__":
    import asyncio

    async def test():
        try:
            result = await search("Minimax M2.5", topk=5)
            print(json.dumps(result, ensure_ascii=False, indent=2))
        except Exception as e:
            import traceback
            traceback.print_exc()
            print(f"Error: {e}")

    asyncio.run(test())
