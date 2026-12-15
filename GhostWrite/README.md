<p align="center">
  <img src="static/banner.png" alt="GhostWrite banner" width="100%">
</p>

<h1 align="center">GhostWrite</h1>

<p align="center">
  <b>Broken Function Level Authorization (OWASP API5:2023) in the GTX Trading API</b><br>
  A read-only <code>auditor</code> role silently rewrites the market price used to execute other users' orders.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/OWASP-API5%3A2023-red?style=for-the-badge" alt="OWASP API5:2023">
  <img src="https://img.shields.io/badge/severity-high-critical?style=for-the-badge" alt="Severity: High">
  <img src="https://img.shields.io/badge/status-confirmed-success?style=for-the-badge" alt="Status: Confirmed">
  <img src="https://img.shields.io/badge/python-3.11%2B-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/license-educational--use--only-lightgrey?style=for-the-badge" alt="License: Educational use only">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/target-GTX%20Trading%20API-black?style=flat-square" alt="Target: GTX Trading API">
  <img src="https://img.shields.io/badge/endpoint-GET%20%2Fapi%2Fmarket%2F%7Bsymbol%7D-black?style=flat-square" alt="Endpoint">
  <img src="https://img.shields.io/badge/role%20abused-auditor-black?style=flat-square" alt="Role abused: auditor">
</p>

<p align="center"> <sub>This README is in English. <a href="./README.es.md">Versión en español disponible aquí</a>.</sub> </p>

---

## Overview

`GhostWrite` is a proof of concept demonstrating that `GET /api/market/{symbol}` in the GTX Trading API is not a read-only endpoint, despite its HTTP verb and despite carrying no role check (`require_roles`). Internally, the route performs an `INSERT ... ON CONFLICT DO UPDATE` against the `market_data` and `market_history` tables, overwriting the reference price of the requested instrument.

The script authenticates as an `auditor` — the least privileged role defined in the system — and shows that this role can trigger a write operation that, by design, it should not be able to perform.

## Vulnerability

| Field | Detail |
|---|---|
| Classification | OWASP API5:2023 — Broken Function Level Authorization |
| Affected endpoint | `GET /api/market/{symbol}` |
| Missing control | `require_roles(user, ...)` |
| Role used in the PoC | `auditor` (read-only by design) |
| Underlying effect | `INSERT ... ON CONFLICT DO UPDATE` on `market_data` and `market_history` |
| Confirmation | Acknowledged by the project maintainers as an unintended defect, not designed behavior |

Every other write endpoint in the API enforces a role check explicitly (`POST /api/orders`, `POST /api/accounts`, `POST /api/instruments`, `POST /api/payments`, etc.). `refresh_market` is the only one that only verifies that a session exists, without checking which role it belongs to.

## Impact

- **Breaks segregation of duties.** A role intended for read-only oversight can indirectly alter the price used to execute trades submitted by other users.
- **Affects the order matching engine.** `POST /api/orders` reads the same `market_data` value to compute the execution price, the order notional, and pre-trade risk checks (`max_order_notional`, `max_position_notional`, `max_daily_loss`).
- **No audit trail.** Unlike order-related operations, which are recorded in a signed, hash-chained `order_ledger`, this price update leaves no record of which user triggered it or when.

Full technical write-up, PoC output, and remediation steps: [`GhostWrite_Vulnerability.md`](./GhostWrite_Vulnerability.md).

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
cd GhostWrite
cp .env.example .env   # fill in IP, ADMIN_MAIL, ADMIN_PASS
```

## Usage

```bash
python3 GhostWrite/poc.py
```

The script will, if necessary, provision a `GhostWrite@GhostWrite.com` user with the `auditor` role, authenticate with it, and run the PoC against every symbol returned by `/api/market-data`.

## Sample output

<p align="center">
  <img src="static/PoC.png" alt="GhostWrite banner" width="100%">
</p>

Prices and timestamps (`captured_at`) change at the exact moment the auditor session issues the request, confirming the unauthorized write.

## Remediation

1. Enforce `require_roles(user, "admin", "risk_manager")` in `refresh_market`.
2. Separate the read path (`GET`, side-effect free) from the forced price refresh, exposing the latter as an explicit `POST`/`PUT` operation.
3. Record every reference price change in an auditable, tamper-evident log.
4. Audit the remaining `GET` routes in the API for the same pattern of a read endpoint hiding a write.

Detailed analysis in [`GhostWrite_Vulnerability.md`](./GhostWrite_Vulnerability.md).

## Disclaimer

This is an educational proof of concept, developed as part of an authorized academic assessment (Unit 23 — Risk Analysis & System Testing) against a controlled training environment. It must not be run against production systems or any infrastructure without explicit authorization.

---

<p align="center">
  <sub>Finding documented and confirmed within the GTX Trading API academic project.</sub>
</p>
