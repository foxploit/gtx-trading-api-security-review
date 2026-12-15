<p align="center">
  <img src="static/banner.png" alt="GhostOrigin banner" width="100%">
</p>

<h1 align="center">GhostOrigin</h1>

<p align="center">
  <b>Origin validation bypass in the GTX Trading API security middleware</b><br>
  Omitting the <code>Origin</code> header lets any state-changing request through unchecked, leaking the admin account's credentials.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/OWASP-API8%3A2023-red?style=for-the-badge" alt="OWASP API8:2023">
  <img src="https://img.shields.io/badge/severity-critical-critical?style=for-the-badge" alt="Severity: Critical">
  <img src="https://img.shields.io/badge/status-confirmed-success?style=for-the-badge" alt="Status: Confirmed">
  <img src="https://img.shields.io/badge/python-3.11%2B-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/license-educational--use--only-lightgrey?style=for-the-badge" alt="License: Educational use only">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/target-GTX%20Trading%20API-black?style=flat-square" alt="Target: GTX Trading API">
  <img src="https://img.shields.io/badge/scope-all%20state--changing%20endpoints-black?style=flat-square" alt="Scope: all state-changing endpoints">
  <img src="https://img.shields.io/badge/root%20cause-missing%20Origin%20header-black?style=flat-square" alt="Root cause: missing Origin header">
</p>

<p align="center"> <sub>This README is in English. <a href="./README.es.md">Versión en español disponible aquí</a>.</sub> </p>

---

## Overview

`GhostOrigin` is a proof of concept demonstrating that the security middleware of the GTX Trading API, responsible for validating the `Origin` header on state-changing requests (`POST`/`PUT`/`PATCH`/`DELETE`), **only enforces the check when the header is present**. If the client simply omits `Origin`, the middleware treats it as valid and lets the request through with no further control.

The flaw lives in the global middleware, so it **affects every write endpoint in the API**, not a single route. The PoC demonstrates it against `POST /api/login` only because it was the first endpoint encountered during testing, not because it is the only one affected.

The script sends two identical login requests: one with a disallowed `Origin` (which the server correctly blocks) and one with no `Origin` header at all (which the server accepts), showing that simply not sending the header is enough to bypass this protection layer on any route behind the same middleware.

## Vulnerability

| Field | Detail |
|---|---|
| Classification | OWASP API8:2023 — Security Misconfiguration |
| Affected component | `security_middleware`, applied globally across the API |
| Scope | Every `POST`/`PUT`/`PATCH`/`DELETE` endpoint in the system |
| Endpoint used in the PoC | `POST /api/login` (the first one found, not the only one vulnerable) |
| Root cause | `if origin and origin not in ALLOWED_ORIGINS:` — a missing header short-circuits the `and`, so the check is never evaluated |
| Confirmation | Reliably reproduced against the training environment |

```python
if origin and origin not in ALLOWED_ORIGINS:
    return JSONResponse({"detail": "Origen no permitido"}, status_code=403)
```

With an `Origin` present but disallowed (e.g. `http://evil.example`), the condition is true and the request is blocked with `403`. With no `Origin` header, `origin` is `None`, the `and` never reaches `not in ALLOWED_ORIGINS`, and the request is processed normally. Since the check lives in the global middleware, the same bypass applies to any write route in the API, not just `/api/login`.

## Impact

- **Full bypass of the Origin control across the whole API.** Any client that isn't a browser (scripts, `curl`, Burp Suite, automation tools) can omit the `Origin` header and skip this protection layer on any `POST`/`PUT`/`PATCH`/`DELETE` endpoint, with no extra effort.
- **Sensitive data leaked in the response.** In the PoC against `/api/login`, the request with no `Origin` is not only accepted: it returns the `admin@gtx.local` account's `id`, `email`, `role`, `csrf_token`, `mfa_enabled` status and `signing_public_key` in the response body, exposing data that should be protected by this same control.
- **False sense of security.** The middleware appears to enforce a strict Origin policy (and it does, against an explicit, disallowed `Origin`), which can lead to relying on this protection as if it covered every case, when in fact it has a trivially exploitable gap affecting every route behind it.

Full technical write-up, PoC output, and remediation steps: [`GhostOrigin_Vulnerability.md`](./GhostOrigin_Vulnerability.md).

## Requirements

```
python >= 3.8
pwntools
requests
python-dotenv
```

## Installation

```bash
git clone https://github.com/foxploit/gtx-trading-api-security-review.git
pip install -r requirements.txt
cd GhostOrigin
cp .env.example .env   # fill in IP, ADMIN_MAIL, ADMIN_PASS
```

## Usage

```bash
python3 GhostOrigin/poc.py
```

The script sends two requests to `/api/login`: one with a disallowed `Origin` and one with no `Origin` header, printing the status code and server response for each. The endpoint is just a representative example of the bypass; the same behavior is reproducible against any other write route in the API.

## Sample output

<p align="center">
  <img src="static/PoC.png" alt="GhostOrigin PoC output" width="100%">
</p>

The request with `Origin: http://evil.example` is blocked with `403 Forbidden`. The request with no `Origin` header is accepted with `200 OK`, returning the `admin@gtx.local` account's data.

## Remediation

1. Change the condition to `if origin not in ALLOWED_ORIGINS:`, so a missing header is treated as disallowed, not as valid. Since the check lives in the global middleware, a single fix closes the gap across the entire API.
2. If legitimate server-to-server clients don't send `Origin`, require a CSRF token or an independent authentication mechanism for them instead of relying solely on the Origin check.
3. Audit the middleware's other controls (CSRF, security headers) to confirm none of them similarly depend on a header being present to be enforced.
4. Avoid returning sensitive fields (`csrf_token`, `signing_public_key`) in the login response body unless strictly necessary for the client.

Detailed analysis in [`GhostOrigin_Vulnerability.md`](./GhostOrigin_Vulnerability.md).

## Disclaimer

This is an educational proof of concept, developed as part of an authorized academic assessment (Unit 23 — Risk Analysis & System Testing) against a controlled training environment. It must not be run against production systems or any infrastructure without explicit authorization.

---

<p align="center">
  <sub>Finding documented and confirmed within the GTX Trading API academic project.</sub>
</p>
