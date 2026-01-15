# MCP Baidu Search

这是一个基于百度搜索API的 MCP (Model Context Protocol) 服务，为 Claude 提供网页搜索能力。

**部署模式**: 远程 MCP 服务器，通过 Streamable HTTP 提供服务。

## 功能特性

- 通过百度搜索API进行网页搜索
- 返回搜索结果的标题、URL和摘要
- 支持自定义返回结果数量（1-50条）
- 使用 Pixi 作为包管理器
- 支持远程部署，通过 Streamable HTTP 协议通信

## 前置要求

- Python 3.10+
- [Pixi](https://pixi.sh/) 包管理器
- 百度搜索API凭证（API Key 和 Secret Key）

### 获取百度API凭证

1. 访问 [百度智能云](https://cloud.baidu.com/)
2. 注册并登录账号
3. 创建应用并获取 API Key 和 Secret Key

## 安装

1. 克隆仓库:
```bash
git clone <repository-url>
cd mcp-baidu-search
```

2. 安装 Pixi（如果尚未安装）:
```bash
curl -fsSL https://pixi.sh/install.sh | bash
```

3. 使用 Pixi 安装依赖:
```bash
pixi install
```

4. 配置环境变量:
```bash
cp .env.example .env
# 编辑 .env 文件，填入你的百度API凭证
```

## 配置

在 `.env` 文件中配置以下环境变量:

```env
# 百度API凭证（必需）
BAIDU_API_KEY=your_api_key_here
BAIDU_SECRET_KEY=your_secret_key_here

# MCP服务器配置（可选）
MCP_HOST=0.0.0.0
MCP_PORT=8000
```

## 使用方法

### 作为远程 MCP 服务器运行

1. 启动服务器:
```bash
pixi run dev
```

服务器将在 `http://0.0.0.0:8000` 上启动，提供以下端点：
- `POST /mcp`: Streamable HTTP 端点（用于双向通信）

2. 服务器启动后，可以通过以下方式连接：
   - Claude Desktop
   - Claude Code
   - 其他支持 MCP 协议的客户端

### 在 Claude Desktop 中配置

在 Claude Desktop 的配置文件中添加此 MCP 服务器:

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "baidu-search": {
      "url": "http://localhost:8000/mcp"
    }
  }
}
```

如果服务器部署在其他机器上，将 `localhost` 替换为实际的服务器地址。

### 在 Claude Code 中配置

在 Claude Code 配置中添加远程 MCP 服务器:

```json
{
  "mcpServers": {
    "baidu-search": {
      "url": "http://localhost:8000/mcp"
    }
  }
}
```

## 可用工具

### baidu_search

使用百度搜索API进行网页搜索。

**参数**:
- `query` (string, 必需): 搜索查询字符串
- `num_results` (integer, 可选): 返回结果数量，默认10，最大50

**示例**:
```json
{
  "query": "Python MCP server",
  "num_results": 10
}
```

## 开发

### 项目结构

```
mcp-baidu-search/
├── mcp_baidu_search/
│   ├── __init__.py       # 包初始化
│   ├── server.py         # MCP服务器实现
│   └── baidu_search.py   # 百度搜索API客户端
├── pixi.toml             # Pixi配置
├── pyproject.toml        # Python项目配置
├── .env.example          # 环境变量模板
└── README.md
```

### 运行测试

```bash
pixi run dev
```

## 许可证

MIT
