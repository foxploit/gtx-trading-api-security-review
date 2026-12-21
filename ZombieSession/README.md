<p align="center">
  <img src="static/banner.png" alt="ZombieSession banner" width="100%">
</p>

<h1 align="center">ZombieSession</h1>

<p align="center">
  <b>Insufficient Session Expiration on Logout (OWASP API2:2023 / CWE-613) in the GTX Trading API</b><br>
  Logging out deletes the browser's cookies — it never revokes the JWT that actually grants access.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/OWASP-API2%3A2023-red?style=for-the-badge" alt="OWASP API2:2023">
  <img src="https://img.shields.io/badge/CWE-613-red?style=for-the-badge" alt="CWE-613">
  <img src="https://img.shields.io/badge/severity-medium--high-orange?style=for-the-badge" alt="Severity: Medium-High">
  <img src="https://img.shields.io/badge/status-reported-yellow?style=for-the-badge" alt="Status: Reported">
  <img src="https://img.shields.io/badge/python-3.11%2B-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/license-educational--use--only-lightgrey?style=for-the-badge" alt="License: Educational use only">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/target-GTX%20Trading%20API-black?style=flat-square" alt="Target: GTX Trading API">
  <img src="https://img.shields.io/badge/endpoint-POST%20%2Fapi%2Flogout-black?style=flat-square" alt="Endpoint">
  <img src="https://img.shields.io/badge/role%20abused-any%20authenticated%20role-black?style=flat-square" alt="Role abused: any authenticated role">
</p>

<p align="center"> <sub>This README is in English. <a href="./README.es.md">Versión en español disponible aquí</a>.</sub> </p>

---

## Overview

`ZombieSession` is a proof of concept demonstrating that `POST /api/logout` in the GTX Trading API does not actually end a session — it only deletes the `gtx_session` and `gtx_csrf` cookies from the **client's** browser. The server never revokes, blacklists, or otherwise invalidates the underlying JWT, so a copy of the cookies captured *before* logout remains fully valid and replayable for the rest of the token's original lifetime, as if the user had never logged out at all.

The script creates a fresh login as an administrator, captures its session cookies, calls `/api/logout`, and then replays the pre-logout cookies from a brand-new, unrelated `requests.Session` against `GET /api/me`. The replayed request succeeds and returns the admin's full identity, proving the credential that actually grants access was never revoked.

## Vulnerability

| Field | Detail |
|---|---|
| Classification | OWASP API2:2023 — Broken Authentication (Insufficient Session Expiration) / CWE-613 |
| Affected endpoint | `POST /api/logout` |
| Missing control | Server-side session/token revocation (`jti` denylist or equivalent) on logout |
| Role used in the PoC | `admin` (impact scales with role privilege) |
| Underlying effect | `current_user()` accepts any syntactically and cryptographically valid, non-expired token regardless of whether `/api/logout` was ever called for it |
| Status | Reported, pending confirmation by the project maintainer |

`logout()` only calls `response.delete_cookie(...)` for `gtx_session` and `gtx_csrf`; it never touches the database, never checks a revocation list, and never rotates `JWT_SECRET`. `current_user()` has no equivalent check either — it accepts any token whose signature and `exp` claim are still valid and whose `sub` still maps to an active user. There is no server-side concept of "this session has ended" independent of the token's own expiry (`JWT_TTL`, 15 minutes by default).

## Impact

- **Logout does not end a session.** Anyone who has obtained a copy of a user's `gtx_session` cookie — via XSS, a compromised extension, a shared/public machine, a proxy or log capture, or a leaked HAR file — retains full access as that user for up to `JWT_TTL` minutes **regardless of whether the legitimate user has logged out**. The "Log out" button gives a false sense of security.
- **No incident-response lever.** There is no way to immediately invalidate a suspected-compromised session (no revocation list, no token versioning, no "log out everywhere"). The only mitigation today is waiting out the TTL or rotating `JWT_SECRET` platform-wide, which kills every session, not just the compromised one.
- **Elevated risk on privileged roles.** `admin` and `risk_manager` tokens carry `READ_ALL_ROLES`-level access, so a leaked admin token stays fully exploitable for its entire remaining lifetime even after the admin notices the compromise and logs out.

Full technical write-up and PoC output: [`ZombieSession_Vulnerability.md`](./ZombieSession_Vulnerability.md).

## Requirements

```
python >= 3.8
pwntools
requests
pyotp
python-dotenv
```

## Installation

```bash
git clone https://github.com/foxploit/gtx-trading-api-security-review.git
pip install -r requirements.txt
cd ZombieSession
cp .env.example .env   # fill in IP, ADMIN_MAIL, ADMIN_PASS
```

## Usage

```bash
python3 ZombieSession/poc.py
```

The script logs in as the configured administrator, captures the `gtx_session`/`gtx_csrf` cookies, calls `/api/logout`, builds a brand-new `requests.Session` with no relationship to the original one, sets the pre-logout cookies on it, and calls `GET /api/me` to show the "logged out" session is still fully authenticated.

## Sample output

<p align="center">
  <img src="static/PoC.png" alt="ZombieSession PoC output" width="100%">
</p>

```
Token still valid after logout! {"id": ..., "email": "...", "role": "admin", ...}
```

The replayed, supposedly "logged out" token is accepted by the server and returns the full identity and role of the administrator account, confirming the session was never actually revoked.

## Remediation

1. Make logout a server-side event: add a `jti` claim at token issuance, record it in a `sessions` table at login, mark it revoked on `/api/logout`, and reject any token whose `jti` is no longer active in `current_user()`.
2. Shorten `JWT_TTL` for sensitive roles (`admin`, `risk_manager`) and/or require step-up re-authentication for high-impact actions, to bound the exposure window even if revocation is delayed.
3. Add a "log out everywhere" / session-management endpoint so a user or admin can revoke all outstanding sessions for an account immediately, independent of `JWT_SECRET` rotation.
4. Audit the rest of the API for the same pattern: any place where "ending access" is implemented only by deleting a client-side artifact (cookie, local storage token) rather than by a server-side state change.

Detailed analysis in [`ZombieSession_Vulnerability.md`](./ZombieSession_Vulnerability.md).

## Disclaimer

This is an educational proof of concept, developed as part of an authorized academic assessment (Unit 23 — Risk Analysis & System Testing) against a controlled training environment. It must not be run against production systems or any infrastructure without explicit authorization.

---

<p align="center">
  <sub>Finding documented within the GTX Trading API academic project.</sub>
</p>
