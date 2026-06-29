# Copyright (c) 2026 Dedalus Labs, Inc. and its contributors
# SPDX-License-Identifier: MIT

"""End-to-end client test for the CustomerIO MCP server.

Required environment variables:
    DEDALUS_API_KEY       dsk-live-...
    CUSTOMERIO_APP_API_KEY  CustomerIO App API key

Optional:
    MCP_SERVER_SLUG   default: JiayuWang/customerio-mcp

Usage:
    python src/_client.py
"""

import asyncio
import os
import sys

from dotenv import load_dotenv
load_dotenv()

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from customerio import customerio  # noqa: E402
from dedalus_mcp.auth import Connection as _Conn
from dedalus_labs.lib.mcp.request import slug_to_connection_name as _s2c


def _rebind(conn, slug):
    return _Conn(name=_s2c(slug), secrets=conn.secrets, base_url=conn.base_url,
                 auth_header_name=conn.auth_header_name, auth_header_format=conn.auth_header_format)


DEDALUS_API_KEY = os.getenv("DEDALUS_API_KEY", "")
DEDALUS_API_URL = os.getenv("DEDALUS_API_URL", "https://api.dedaluslabs.ai")
DEDALUS_AS_URL  = os.getenv("DEDALUS_AS_URL", "https://as.dedaluslabs.ai")
CUSTOMERIO_APP_API_KEY = os.getenv("CUSTOMERIO_APP_API_KEY", "")
MCP_SERVER_SLUG = os.getenv("MCP_SERVER_SLUG", "JiayuWang/customerio-mcp")
MODEL           = os.getenv("DEDALUS_TEST_MODEL", "anthropic/claude-sonnet-4-5")

REQUIRED_TOOLS = ["list_campaigns", "get_campaign", "list_segments", "search_people", "send_transactional_message", "get_delivery_metrics"]


def _passed(tool_name: str, tool_events: list) -> bool:
    if not tool_events:
        return False
    for event in tool_events:
        if hasattr(event, "name") and tool_name in event.name:
            return True
        if isinstance(event, dict) and tool_name in event.get("name", ""):
            return True
    return False


async def _run_tool(runner, creds, tool_name: str, instruction: str) -> bool:
    print(f"\n--- {tool_name} ---")
    tool_events = []

    def on_tool_event(event):
        tool_events.append(event)

    try:
        result = await runner.run(
            input=instruction,
            model=MODEL,
            mcp_servers=[MCP_SERVER_SLUG],
            credentials=creds,
            max_steps=4,
            max_tokens=2000,
            on_tool_event=on_tool_event,
        )
        output = getattr(result, "output", str(result)) or ""
        print(output[:400])
        ok = _passed(tool_name, tool_events)
        if ok:
            print(f"✓ Tool called: {len(tool_events)} invocation(s)")
    except Exception as exc:
        print(f"exception: {exc!r}")
        ok = False
    print(f"[{'PASS' if ok else 'FAIL'}] {tool_name}")
    return ok


async def main() -> int:
    if not DEDALUS_API_KEY:
        print("Error: DEDALUS_API_KEY not set"); return 1
    if not CUSTOMERIO_APP_API_KEY:
        print("Error: CUSTOMERIO_APP_API_KEY not set"); return 1
    from dedalus_labs import AsyncDedalus, DedalusRunner
    from dedalus_mcp.auth import SecretValues

    creds = [SecretValues(_rebind(customerio, MCP_SERVER_SLUG), token=CUSTOMERIO_APP_API_KEY)]
    client = AsyncDedalus(api_key=DEDALUS_API_KEY, base_url=DEDALUS_API_URL, as_base_url=DEDALUS_AS_URL)
    runner = DedalusRunner(client)

    print(f"Testing CustomerIO MCP server: {MCP_SERVER_SLUG}")
    print("=" * 60)

    results: dict[str, bool] = {}

    results["list_campaigns"] = await _run_tool(runner, creds, "list_campaigns",
        "Call list_campaigns and show each campaign id and name.")
    results["get_campaign"] = await _run_tool(runner, creds, "get_campaign",
        "Call list_campaigns to get a campaign id, then call get_campaign on it.")
    results["list_segments"] = await _run_tool(runner, creds, "list_segments",
        "Call list_segments and show segment names.")
    results["search_people"] = await _run_tool(runner, creds, "search_people",
        "Call search_people with filter='{\"attribute\":{\"field\":\"email\",\"operator\":\"like\",\"value\":\"@example.com\"}}'.")
    results["get_delivery_metrics"] = await _run_tool(runner, creds, "get_delivery_metrics",
        "Call get_delivery_metrics and show delivered/opened counts.")
    results["send_transactional_message"] = await _run_tool(runner, creds, "send_transactional_message",
        "Call send_transactional_message with transactional_message_id='1', to='test@example.com', identifiers='{\"email\":\"test@example.com\"}'.")

    print("\n" + "=" * 60)
    print("Summary")
    for name in REQUIRED_TOOLS:
        ok = results.get(name, False)
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    all_pass = all(results.get(t, False) for t in REQUIRED_TOOLS)
    print("\nRESULT:", "ALL PASS" if all_pass else "SOME FAILED")
    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
