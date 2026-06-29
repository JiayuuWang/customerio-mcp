# CustomerIO MCP Server

Type 3 DAuth MCP server for the [CustomerIO](https://customerio.com) API.

## Tools

| Tool | Description |
|------|-------------|
| `list_campaigns` | List Campaigns |
| `get_campaign` | Get Campaign |
| `list_segments` | List Segments |
| `search_people` | Search People |
| `send_transactional_message` | Send Transactional Message |
| `get_delivery_metrics` | Get Delivery Metrics |

## Auth Setup (App API key (Bearer))

1. Go to **CustomerIO → Settings → API Credentials → App API Keys**
2. Create an App API key

⚠️ `send_transactional_message` sends real emails to real users

## Environment Variables

```bash
CUSTOMERIO_APP_API_KEY=your_key
```

## Deploy

```bash
pip install -e .
python src/main.py
```

## Usage

```python
result = await runner.run(
    input="Show me customerio data",
    mcp_servers=["JiayuWang/customerio-mcp"],
)
```

## Safety Notes

- All read tools are safe for production
- Write tools are clearly marked with ⚠️ in their descriptions
