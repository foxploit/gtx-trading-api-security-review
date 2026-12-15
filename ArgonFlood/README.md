<p align="center">
  <img src="static/banner.png" alt="ArgonFlood banner" width="100%">
</p>

<h1 align="center">ArgonFlood</h1>

<p align="center">
  <b>Unrestricted resource consumption via expensive Argon2 hashing in the GTX Trading API login endpoint</b><br>
  Per-email rate limiting is trivially evaded by rotating the email on every request, letting an attacker saturate the shared threadpool with costly hash computations and degrade the whole API.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/OWASP-API4%3A2023-red?style=for-the-badge" alt="OWASP API4:2023">
  <img src="https://img.shields.io/badge/severity-high-orange?style=for-the-badge" alt="Severity: High">
  <img src="https://img.shields.io/badge/status-confirmed-success?style=for-the-badge" alt="Status: Confirmed">
  <img src="https://img.shields.io/badge/python-3.11%2B-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/license-educational--use--only-lightgrey?style=for-the-badge" alt="License: Educational use only">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/target-GTX%20Trading%20API-black?style=flat-square" alt="Target: GTX Trading API">
  <img src="https://img.shields.io/badge/scope-POST%20%2Fapi%2Flogin-black?style=flat-square" alt="Scope: POST /api/login">
  <img src="https://img.shields.io/badge/root%20cause-per--email%20rate%20limit-black?style=flat-square" alt="Root cause: per-email rate limit">
</p>

<p align="center"> <sub>This README is in English. <a href="./README.es.md">Versión en español disponible aquí</a>.</sub> </p>

---

## Overview

`ArgonFlood` is a proof of concept demonstrating that `POST /api/login` in the GTX Trading API can be driven into resource exhaustion by an attacker who sends many concurrent login attempts with **unique, nonexistent email addresses**. Each attempt forces the server to perform an expensive Argon2id computation (`time_cost=3`, `memory_cost=65536`, `parallelism=2`) — either to verify a real password hash or, for nonexistent users, to run a dummy hash as a timing-attack countermeasure. Because the rate limiter is keyed per email, rotating the email on every request is enough to bypass it entirely.

Since FastAPI executes synchronous endpoints like `login()` in a shared threadpool used by the whole application, saturating it with concurrent Argon2 computations doesn't just slow down `/api/login` — it degrades **every other endpoint**, including authenticated ones like `/api/me`. The PoC demonstrates this collateral impact directly.

## Vulnerability

| Field | Detail |
|---|---|
| Classification | OWASP API4:2023 — Unrestricted Resource Consumption |
| Affected component | `login()` endpoint and its per-email rate limiter (`login_attempts`) |
| Scope | `POST /api/login` directly; the shared FastAPI/Starlette threadpool indirectly affects every endpoint |
| Root cause | Rate limiting keyed by `body.email` (`login_attempts[body.email]`), with no limit independent of the email value |
| Confirmation | Reliably reproduced against the training environment |

```python
now_epoch = time.time()
attempts = login_attempts[body.email]
while attempts and now_epoch - attempts[0] > 60:
    attempts.popleft()
if len(attempts) >= 8:
    raise HTTPException(429, "Demasiados intentos; inténtelo más tarde")
attempts.append(now_epoch)
```

The limiter only ever looks at `login_attempts[body.email]` — a fresh deque for every distinct email string. An attacker who sends `ArgonFlood-0@...`, `ArgonFlood-1@...`, `ArgonFlood-2@...`, etc. never reuses a key, so no single bucket ever reaches the limit of 8, no matter how many requests are sent concurrently. Each one still reaches the expensive Argon2 step:

```python
try:
    valid_password = hasher.verify(user["password_hash"], body.password) if user else False
    if not user:
        hasher.hash("dummy-password-value")
except VerifyMismatchError:
    valid_password = False
```

## Impact

- **Full bypass of the only throttle on `/api/login`.** The rate limiter's design assumption — that abuse comes from repeated attempts against the same email — doesn't hold once the attacker controls the email value itself.
- **Shared threadpool exhaustion degrades the whole API, not just login.** In the PoC, 200 concurrent login attempts took ~15s to complete end to end, with individual requests taking 4–5s each. During the same window, a legitimate authenticated request to `/api/me` — normally ~0.02–0.2s — spiked to **11.28s**.
- **No distinct authentication or authorization required.** The flood uses only fabricated, nonexistent credentials; it needs no valid account, token, or prior access.

Full technical write-up, PoC output, and remediation steps: [`ArgonFlood_Vulnerability.md`](./ArgonFlood_Vulnerability.md).

## Requirements

```
python >= 3.8
pwntools
httpx
requests
python-dotenv
pyotp
```

## Installation

```bash
git clone https://github.com/foxploit/gtx-trading-api-security-review.git
pip install -r requirements.txt
cd ArgonFlood
cp .env.example .env   # fill in IP, ADMIN_MAIL, ADMIN_PASS
```

## Usage

```bash
python3 ArgonFlood/poc.py
```

The script logs in as an admin, provisions a low-privilege `auditor` account to use as an observation point, launches 200 concurrent login attempts against `/api/login` with unique nonexistent emails, and simultaneously polls `/api/me` as the auditor to measure the real-time latency impact on a legitimate authenticated client.

## Sample output

<p align="center">
  <img src="static/PoC.png" alt="ArgonFlood PoC output" width="100%">
</p>

All 200 flood requests return `401` after 4–5s each; the concurrent watcher shows a legitimate `/api/me` call spiking from its normal ~0.02–0.2s baseline to 11.28s during the flood.

## Remediation

1. Add a rate limit independent of the email value — per source IP, per connection, or a global token bucket — so rotating the email can't bypass throttling entirely.
2. Move expensive hashing off the request-handling threadpool, or bound the number of concurrent Argon2 computations with a semaphore, so a burst of login attempts can't starve other endpoints of threadpool capacity.
3. Consider a lightweight pre-check (e.g. a proof-of-work challenge or CAPTCHA after N failed attempts from the same source) before the expensive hash step runs at all.
4. Add monitoring/alerting on threadpool saturation and `/api/login` request volume, independent of per-email counters.

Detailed analysis in [`ArgonFlood_Vulnerability.md`](./ArgonFlood_Vulnerability.md).

## Disclaimer

This is an educational proof of concept, developed as part of an authorized academic assessment (Unit 23 — Risk Analysis & System Testing) against a controlled training environment. It must not be run against production systems or any infrastructure without explicit authorization.

---

<p align="center">
  <sub>Finding documented and confirmed within the GTX Trading API academic project.</sub>
</p>
