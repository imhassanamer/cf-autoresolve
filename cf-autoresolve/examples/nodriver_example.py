"""Minimal example showing how to wire cf-autoresolve to a CDP send callable."""

import asyncio
from typing import Any

from cf_autoresolve import nav_with_autoresolve


async def dummy_cdp_send(method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    """Placeholder CDP transport; replace with nodriver tab.send or Playwright CDPSession.send."""
    if method == "Runtime.evaluate":
        expr = (params or {}).get("expression", "")
        if "outerHTML" in expr:
            return {"result": {"value": "<html><body>Ready</body></html>"}}
        return {"result": {"value": {"title": "Ready", "text": "Ready"}}}
    return {}


async def main() -> None:
    html = await nav_with_autoresolve(dummy_cdp_send, "https://example.com", enable_hook=False)
    print(f"Fetched HTML length: {len(html)}")


if __name__ == "__main__":
    asyncio.run(main())
