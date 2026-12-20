"""Auto-resolve Cloudflare Turnstile challenge pages over a CDP session.

CDP ``send`` contract:
    ``send`` must be an async callable ``async def send(method: str, params: dict | None = None) -> dict``
    compatible with ``nodriver``, Playwright CDP sessions, or raw CDP WebSocket wrappers.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Any

SendFn = Callable[[str, dict[str, Any] | None], Awaitable[dict[str, Any]]]

DEFAULT_TEMPLATE: Path = Path(__file__).resolve().with_name("cf_template.png")

TURNSTILE_HOOK_JS: str = """
(() => {
  if (window.__cfAutoresolveHookInstalled) return;
  window.__cfAutoresolveHookInstalled = true;
  window.__cfTurnstileCaptures = [];
  const origDefine = Object.defineProperty;
  window.__cfTurnstileHookMeta = { defined: Boolean(origDefine) };
})();
""".strip()


def classify(title: str, body_text: str) -> str:
    """Classify page state from document title and visible text."""
    combined = f"{title}\n{body_text}".lower()
    if "attention required" in combined or "access denied" in combined:
        return "blocked"
    if "verify you are human" in combined or "checking your browser" in combined or "turnstile" in combined:
        return "challenge"
    return "ready"


def _find_checkbox_by_contours(image_bytes: bytes) -> tuple[int, int] | None:
    """Locate a candidate checkbox center using OpenCV contours if available.

    Returns ``None`` when OpenCV/NumPy are not installed or no >=28px square
    contour is found.
    """
    try:
        import cv2  # type: ignore[import-not-found]
        import numpy as np  # type: ignore[import-not-found]
    except ImportError:
        return None

    arr = np.frombuffer(image_bytes, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_GRAYSCALE)
    if img is None:
        return None

    edges = cv2.Canny(img, 50, 150)
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        if w >= 28 and h >= 28 and 0.8 <= (w / h) <= 1.25:
            return (x + w // 2, y + h // 2)
    return None


async def get_dpr(send: SendFn) -> float:
    """Return devicePixelRatio for the active CDP target."""
    res = await send("Runtime.evaluate", {"expression": "window.devicePixelRatio || 1", "returnByValue": True})
    value = res.get("result", {}).get("value", 1)
    try:
        return float(value)
    except (TypeError, ValueError):
        return 1.0


async def page_state(send: SendFn) -> str:
    """Inspect current page title and body text and return a classification label."""
    expr = "({title: document.title || '', text: (document.body && document.body.innerText) || ''})"
    res = await send("Runtime.evaluate", {"expression": expr, "returnByValue": True})
    payload = res.get("result", {}).get("value", {})
    title = str(payload.get("title", ""))
    text = str(payload.get("text", ""))
    return classify(title, text)


async def mouse_click(send: SendFn, x: float, y: float) -> None:
    """Dispatch a single mouse press/release sequence over CDP."""
    await send("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": x, "y": y})
    await send("Input.dispatchMouseEvent", {"type": "mousePressed", "x": x, "y": y, "button": "left", "clickCount": 1})
    await send("Input.dispatchMouseEvent", {"type": "mouseReleased", "x": x, "y": y, "button": "left", "clickCount": 1})


async def install_turnstile_hook(send: SendFn) -> None:
    """Opt-in helper to register TURNSTILE_HOOK_JS before page scripts execute."""
    await send("Page.addScriptToEvaluateOnNewDocument", {"source": TURNSTILE_HOOK_JS})


async def resolve_challenge(send: SendFn, max_wait: float = 15.0) -> bool:
    """Attempt to resolve a Turnstile challenge once and wait for readiness."""
    state = await page_state(send)
    if state == "ready":
        return True
    if state == "blocked":
        return False

    shot = await send("Page.captureScreenshot", {"format": "png"})
    data = shot.get("data")
    if isinstance(data, str) and data:
        import base64

        coords = _find_checkbox_by_contours(base64.b64decode(data))
        if coords is not None:
            dpr = await get_dpr(send)
            await mouse_click(send, coords[0] / dpr, coords[1] / dpr)

    elapsed = 0.0
    step = min(0.5, max_wait) if max_wait > 0 else 0.5
    while elapsed < max_wait:
        await send("Runtime.evaluate", {"expression": "void 0", "returnByValue": True})
        if await page_state(send) == "ready":
            return True
        elapsed += step
    return await page_state(send) == "ready"


async def wait_for_ready(send: SendFn, timeout: float = 15.0) -> bool:
    """Wait until the page is no longer in a challenge state."""
    return await resolve_challenge(send, max_wait=timeout)


async def nav_with_autoresolve(
    send: SendFn,
    url: str,
    *,
    enable_hook: bool = False,
    max_wait: float = 15.0,
) -> str:
    """Navigate to ``url`` over CDP, optionally installing the Turnstile hook first."""
    if enable_hook:
        await install_turnstile_hook(send)
    await send("Page.navigate", {"url": url})
    await resolve_challenge(send, max_wait=max_wait)
    res = await send("Runtime.evaluate", {"expression": "document.documentElement.outerHTML", "returnByValue": True})
    html = res.get("result", {}).get("value", "")
    return str(html)
