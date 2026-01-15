"""Baidu Qianfan AI Search API client."""

import httpx
import json
from typing import List, Dict, Any


class BaiduSearchClient:
    """Client for Baidu Qianfan AI Search API."""

    def __init__(self, access_token: str):
        """
        Initialize Baidu Qianfan AI Search client.

        Args:
            access_token: Baidu Qianfan access token (Bearer token)
        """
        self.access_token = access_token
        self.base_url = "https://qianfan.baidubce.com/v2/ai_search/web_search"

    async def search(
        self,
        query: str,
        num_results: int = 10,
        search_recency: str = "week"
    ) -> List[Dict[str, Any]]:
        """
        Perform a web search using Baidu Qianfan AI Search API.

        Args:
            query: Search query string
            num_results: Number of results to return (1-50)
            search_recency: Time filter for search results.
                Options: "day", "week", "month", "year", "all"

        Returns:
            List of search results, each containing:
                - title: Result title
                - url: Result URL
                - snippet: Result description/snippet

        Raises:
            Exception: If search fails
        """
        payload = {
            "messages": [
                {
                    "role": "user",
                    "content": query
                }
            ],
            "edition": "standard",
            "search_source": "baidu_search_v2",
            "search_recency_filter": search_recency
        }

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.access_token}"
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.base_url,
                headers=headers,
                data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                timeout=30.0
            )
            response.raise_for_status()
            response.encoding = "utf-8"
            data = response.json()

            # Check for API errors
            if "error_code" in data:
                raise Exception(f"Baidu API error: {data.get('error_msg', 'Unknown error')}")

            # Parse results from AI search response
            results = []
            search_results = data.get("references", [])

            for item in search_results[:num_results]:
                results.append({
                    "title": item.get("title", "No title"),
                    "url": item.get("url", ""),
                    "snippet": item.get("snippet", item.get("content", "No description"))
                })

            return results
