#!/usr/bin/env python3
"""搜索今天的新闻 - 带调试信息"""

import asyncio
import os
import json
from dotenv import load_dotenv
from mcp_baidu_search.baidu_search import BaiduSearchClient
import httpx

# 加载环境变量
load_dotenv()


async def debug_search():
    """带调试信息的搜索"""
    access_token = os.getenv("BAIDU_ACCESS_TOKEN", "")
    if not access_token:
        print("错误: 未找到 BAIDU_ACCESS_TOKEN 环境变量")
        return

    # 直接调用 API 查看原始响应
    query = "今日新闻"
    base_url = "https://qianfan.baidubce.com/v2/ai_search/web_search"

    payload = {
        "messages": [
            {
                "role": "user",
                "content": query
            }
        ],
        "edition": "standard",
        "search_source": "baidu_search_v2",
        "search_recency_filter": "week"
    }

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {access_token}"
    }

    print(f"正在搜索: {query}")
    print(f"API URL: {base_url}")
    print(f"请求头: {headers}")
    print(f"请求体: {json.dumps(payload, ensure_ascii=False, indent=2)}")
    print("\n" + "=" * 80 + "\n")

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                base_url,
                headers=headers,
                data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                timeout=30.0
            )

            print(f"响应状态码: {response.status_code}")
            print(f"响应头: {dict(response.headers)}")
            print("\n响应内容:")
            print("=" * 80)

            response.encoding = "utf-8"
            data = response.json()
            print(json.dumps(data, ensure_ascii=False, indent=2))

            # 检查错误
            if "error_code" in data:
                print(f"\n错误: {data.get('error_msg', 'Unknown error')}")
                return

            # 解析结果
            search_results = data.get("result", {}).get("search_results", [])
            print(f"\n找到 {len(search_results)} 条搜索结果")

            if search_results:
                print("\n搜索结果:")
                print("=" * 80)
                for i, item in enumerate(search_results[:5], 1):
                    print(f"\n{i}. {item.get('title', 'No title')}")
                    print(f"   URL: {item.get('url', '')}")
                    print(f"   摘要: {item.get('content', item.get('abstract', 'No description'))}")

    except httpx.HTTPStatusError as e:
        print(f"HTTP 错误: {e}")
        print(f"响应内容: {e.response.text}")
    except Exception as e:
        print(f"搜索失败: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(debug_search())
