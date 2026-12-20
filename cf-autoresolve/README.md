# cf-autoresolve

Auto-resolves Cloudflare Turnstile (`Verify you are human`) pages over an existing
CDP session so a script doesn't stall on the challenge interstitial.

<!-- TODO(human): write the 1–2 sentence pitch above in YOUR OWN WORDS.
     Must include the primary keyword in the first 160 chars. No hype adjectives.
     Plain verbs: is, has, runs, parses. -->

[![CI](https://github.com/OWNER/cf-autoresolve/actions/workflows/ci.yml/badge.svg)](https://github.com/OWNER/cf-autoresolve/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/cf-autoresolve.svg)](https://pypi.org/project/cf-autoresolve/)
[![Python](https://img.shields.io/pypi/pyversions/cf-autoresolve.svg)](https://pypi.org/project/cf-autoresolve/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

<!-- Above-the-fold demo: add docs/assets/demo.gif at launch (Tier 2 — you record
     it by hand with VHS). Use <picture> for light/dark if you ship both. -->

## Who it is for

- Python devs driving Chromium via `nodriver`, Playwright, or a raw CDP session
  who hit a Turnstile interstitial on a page they **own or have permission to test**.

<!-- TODO(human): expand this section with your OWN intended-use wording.
     Do not paste AI text — HN, r/Python, and r/webdev penalize it. -->

## Install

```bash
uv add cf-autoresolve
# or, for the contour/template detector:
uv add "cf-autoresolve[detect]"
# or
pip install "cf-autoresolve[detect]"
```

## Quick start

```python
import asyncio
from cf_autoresolve import nav_with_autoresolve, install_turnstile_hook

async def main(send):
    # `send(method, params)` is your CDP session's async call helper.
    await install_turnstile_hook(send)
    html = await nav_with_autoresolve(send, "https://example.com/your-page", enable_hook=False)
    print(len(html))

# asyncio.run(main(tab.send))  # nodriver
```

<!-- TODO(human): replace the example URL and add the exact nodriver/Playwright
     wiring. 5–12 lines, must produce a visible result. -->

## What it does

- Detects Turnstile challenge pages via `document.title` / body text classification.
- Locates the checkbox via OpenCV template match, contour-shape detection, or both.
- Clicks the checkbox once, then waits for the widget to clear (no repeated clicking,
  which has been observed to trigger stray navigations).
- Optional: hooks `window.turnstile.render` before target scripts run to capture
  the sitekey and callback.

<!-- TODO(human): add a "verified on <date> / Chrome <version> / OS" note here
     once you've run bench/. -->

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). By submitting a PR you confirm you own
every line and can explain the design on request.

## Support

- Questions -> [GitHub Discussions](https://github.com/OWNER/cf-autoresolve/discussions)
- Bugs -> [Issues](https://github.com/OWNER/cf-autoresolve/issues)
- Vulnerabilities -> [SECURITY.md](SECURITY.md) (private reporting)

## License

MIT — see [LICENSE](LICENSE).
