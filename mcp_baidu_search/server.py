"""MCP server implementation for Baidu Search."""

import os
import asyncio
from typing import Any
from dotenv import load_dotenv

from mcp.server.lowlevel import Server
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from mcp.types import Tool, TextContent
from starlette.applications import Starlette
from starlette.routing import Route
from starlette.types import Scope, Receive, Send
import uvicorn

from .baidu_search import BaiduSearchClient

# Load environment variables
load_dotenv()


class StreamableHTTPASGIApp:
    """ASGI application for Streamable HTTP server transport."""

    def __init__(self, session_manager: StreamableHTTPSessionManager):
        self.session_manager = session_manager

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        await self.session_manager.handle_request(scope, receive, send)


class BaiduSearchServer:
    """MCP server for Baidu Search API."""

    def __init__(self):
        self.server = Server("mcp-baidu-search")
        self.search_client = BaiduSearchClient(
            access_token=os.getenv("BAIDU_ACCESS_TOKEN", "")
        )
        self.session_manager = StreamableHTTPSessionManager(self.server)
        self._setup_handlers()

    def _setup_handlers(self):
        """Setup MCP protocol handlers."""

        @self.server.list_tools()
        async def list_tools() -> list[Tool]:
            """List available tools."""
            return [
                Tool(
                    name="baidu_search",
                    description="Search the web using Baidu Qianfan AI Search API. Returns AI-enhanced search results with titles, URLs, and snippets. Supports time-based filtering.",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "Search query string"
                            },
                            "num_results": {
                                "type": "integer",
                                "description": "Number of results to return (default: 10, max: 50)",
                                "default": 10,
                                "minimum": 1,
                                "maximum": 50
                            },
                            "search_recency": {
                                "type": "string",
                                "description": "Time filter for search results (default: week)",
                                "enum": ["day", "week", "month", "year", "all"],
                                "default": "week"
                            }
                        },
                        "required": ["query"]
                    }
                )
            ]

        @self.server.call_tool()
        async def call_tool(name: str, arguments: Any) -> list[TextContent]:
            """Handle tool calls."""
            if name == "baidu_search":
                query = arguments.get("query")
                num_results = arguments.get("num_results", 10)
                search_recency = arguments.get("search_recency", "week")

                if not query:
                    return [TextContent(
                        type="text",
                        text="Error: query parameter is required"
                    )]

                try:
                    results = await self.search_client.search(
                        query,
                        num_results,
                        search_recency
                    )

                    if not results:
                        return [TextContent(
                            type="text",
                            text=f"No results found for query: {query}"
                        )]

                    # Format results
                    formatted_results = []
                    for i, result in enumerate(results, 1):
                        formatted_results.append(
                            f"{i}. {result['title']}\n"
                            f"   URL: {result['url']}\n"
                            f"   {result['snippet']}\n"
                        )

                    return [TextContent(
                        type="text",
                        text=f"Search results for '{query}':\n\n" + "\n".join(formatted_results)
                    )]

                except Exception as e:
                    return [TextContent(
                        type="text",
                        text=f"Error performing search: {str(e)}"
                    )]

            return [TextContent(
                type="text",
                text=f"Unknown tool: {name}"
            )]

    def create_app(self) -> Starlette:
        """Create Starlette application with Streamable HTTP transport."""
        # Create the ASGI app wrapper for session manager
        streamable_http_app = StreamableHTTPASGIApp(self.session_manager)

        return Starlette(
            routes=[
                Route("/mcp", endpoint=streamable_http_app),
            ],
            debug=True,
            lifespan=lambda app: self.session_manager.run(),
        )

    async def run(self, host: str = "0.0.0.0", port: int = 8000):
        """Run the MCP server with Streamable HTTP transport."""
        app = self.create_app()
        config = uvicorn.Config(
            app,
            host=host,
            port=port,
            log_level="info"
        )
        server = uvicorn.Server(config)
        await server.serve()


def main():
    """Main entry point."""
    # Get host and port from environment variables
    host = os.getenv("MCP_HOST", "0.0.0.0")
    port = int(os.getenv("MCP_PORT", "8000"))

    server = BaiduSearchServer()
    asyncio.run(server.run(host=host, port=port))


if __name__ == "__main__":
    main()
