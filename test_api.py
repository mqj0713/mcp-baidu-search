"""Test script to debug Baidu API calls."""

import asyncio
import httpx
import json
import os
from dotenv import load_dotenv

load_dotenv()

async def test_search():
    """Test Baidu Qianfan AI Search API directly."""
    access_token = os.getenv("BAIDU_ACCESS_TOKEN")

    payload = {
        "messages": [
            {
                "role": "user",
                "content": "财经新闻"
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

    url = "https://qianfan.baidubce.com/v2/ai_search/web_search"

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                url,
                headers=headers,
                data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                timeout=30.0
            )

            print(f"Status Code: {response.status_code}")
            print(f"Response Headers: {response.headers}")
            print(f"Response Text: {response.text}")

            if response.status_code == 200:
                data = response.json()
                print(f"\nParsed JSON:")
                print(json.dumps(data, indent=2, ensure_ascii=False))

                # Check for references
                if "references" in data:
                    print(f"\nFound {len(data['references'])} references")
                else:
                    print("\nNo 'references' field in response")
                    print(f"Available keys: {list(data.keys())}")
            else:
                print(f"\nError: {response.status_code}")

        except Exception as e:
            print(f"Exception: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_search())
