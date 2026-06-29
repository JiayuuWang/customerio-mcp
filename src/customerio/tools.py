"""CustomerIO MCP tools - Type 3 DAuth implementation."""

import json
from typing import Optional

from mcp.types import TextContent
from dedalus_mcp import HttpMethod, HttpRequest, get_context, tool
from dedalus_mcp.auth import Connection, SecretKeys
from dedalus_mcp.types import ToolAnnotations

_BASE_URL = "https://api.customer.io/v1"

customerio = Connection(
    name="JiayuWang-customerio-mcp",
    secrets=SecretKeys(token="CUSTOMERIO_APP_API_KEY"),
    base_url=_BASE_URL,
    auth_header_format="Bearer {api_key}",
)

Result = list[TextContent]


async def _req(method: HttpMethod, path: str, body: dict | None = None, params: dict | None = None) -> Result:
    ctx = get_context()
    resp = await ctx.dispatch(
        "JiayuWang-customerio-mcp",
        HttpRequest(method=method, path=path, body=body, params=params),
    )
    if resp.success:
        return [TextContent(type="text", text=json.dumps(resp.response.body or {}, indent=2))]
    error = resp.error.message if resp.error else "Request failed"
    return [TextContent(type="text", text=json.dumps({"error": error}, indent=2))]


@tool(description="List all campaigns", annotations=ToolAnnotations(readOnlyHint=True))
async def list_campaigns() -> Result:
    """List all campaigns with their ids, names, and status."""
    return await _req(HttpMethod.GET, "/campaigns")


@tool(description="Get details of a specific campaign by ID", annotations=ToolAnnotations(readOnlyHint=True))
async def get_campaign(campaign_id: int) -> Result:
    """Get campaign details including trigger, tags, and metrics."""
    return await _req(HttpMethod.GET, f"/campaigns/{campaign_id}")


@tool(description="List all segments (user groups)", annotations=ToolAnnotations(readOnlyHint=True))
async def list_segments() -> Result:
    """List all manual and data-driven segments."""
    return await _req(HttpMethod.GET, "/segments")


@tool(description="Search for people (customers) by email or attribute", annotations=ToolAnnotations(readOnlyHint=True))
async def search_people(filter: str, limit: int = 50) -> Result:
    """Search customer profiles.
    
    Args:
        filter: JSON filter string, e.g. '{"attribute":{"field":"email","operator":"eq","value":"user@example.com"}}'
        limit: Max results (default 50)
    """
    body = {"filter": json.loads(filter), "limit": limit}
    return await _req(HttpMethod.POST, "/customers", body=body)


@tool(description="Send a transactional email or push message", annotations=ToolAnnotations(readOnlyHint=False))
async def send_transactional_message(
    transactional_message_id: str,
    to: str,
    identifiers: str,
    message_data: Optional[str] = None,
) -> Result:
    """Send a transactional message.
    
    Args:
        transactional_message_id: ID or name of the transactional message template
        to: Recipient email address
        identifiers: JSON object, e.g. '{"email": "user@example.com"}'
        message_data: Optional JSON for template variables
    """
    body = {
        "transactional_message_id": transactional_message_id,
        "to": to,
        "identifiers": json.loads(identifiers),
    }
    if message_data:
        body["message_data"] = json.loads(message_data)
    return await _req(HttpMethod.POST, "/send/email", body=body)


@tool(description="Get delivery metrics for a campaign or broadcast", annotations=ToolAnnotations(readOnlyHint=True))
async def get_delivery_metrics(
    campaign_id: Optional[int] = None,
    start: Optional[str] = None,
    end: Optional[str] = None,
) -> Result:
    """Get delivery metrics (sent, opened, clicked, etc).
    
    Args:
        campaign_id: Filter by campaign ID
        start: Unix timestamp start
        end: Unix timestamp end
    """
    params: dict = {}
    if campaign_id:
        params["id"] = campaign_id
    if start:
        params["start"] = start
    if end:
        params["end"] = end
    return await _req(HttpMethod.GET, "/campaigns/metrics", params=params)


customerio_tools = [
    list_campaigns,
    get_campaign,
    list_segments,
    search_people,
    send_transactional_message,
    get_delivery_metrics,
]

__all__ = ["customerio", "customerio_tools"]
