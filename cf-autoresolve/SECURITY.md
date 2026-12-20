# Security Policy

## Reporting a vulnerability

Use GitHub's private vulnerability reporting:
https://github.com/OWNER/cf-autoresolve/security/advisories/new

Do not open a public issue for security problems.

## Scope

In scope:
- The library itself (`cf_autoresolve`).
- Defaults that send user data somewhere unexpected.
- Injection vectors in `install_turnstile_hook`.

Out of scope:
- Cloudflare's own Turnstile implementation.
- Sites you target with the tool.
