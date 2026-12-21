# GTX Report

<p align="center">
  <img src="static/banner.png" alt="Banner de GTX Trading API Security Review" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-8A2BE2?style=for-the-badge&logo=python&logoColor=white&labelColor=1a0b2e" />
  <img src="https://img.shields.io/badge/FastAPI-8A2BE2?style=for-the-badge&logo=fastapi&logoColor=white&labelColor=1a0b2e" />
  <img src="https://img.shields.io/badge/PostgreSQL-8A2BE2?style=for-the-badge&logo=postgresql&logoColor=white&labelColor=1a0b2e" />
  <img src="https://img.shields.io/badge/Argon2-8A2BE2?style=for-the-badge&logo=lock&logoColor=white&labelColor=1a0b2e" />
  <img src="https://img.shields.io/badge/httpx%2Fasyncio-8A2BE2?style=for-the-badge&logo=python&logoColor=white&labelColor=1a0b2e" />
  <img src="https://img.shields.io/badge/DoS-8A2BE2?style=for-the-badge&logo=target&logoColor=white&labelColor=1a0b2e" />
</p>

<p align="center"> <sub>This README is in English. <a href="./README.es.md">Versión en español disponible aquí</a>.</sub> </p>

---

## Overview

This repository collects security findings and proofs of concept (PoC) on **GTX Trading API**, an educational university project built with FastAPI and PostgreSQL. Each finding is documented in its own folder, with the technical write-up, the PoC code, and remediation recommendations.

## Findings

| Finding | Classification | Severity | File | Patch |
|---|---|---|---|---|
| Unrestricted resource consumption via expensive Argon2 hashing in `/api/login` | OWASP API4:2023 | High | [ArgonFlood](ArgonFlood/) | Pending |
| Broken Function Level Authorization in `GET /api/market/{symbol}` | OWASP API5:2023 | High | [GhostWrite](GhostWrite/) | Pending |
| Broken Object Level Authorization in `GET /api/order-ledger/verify` | OWASP API1:2023 | Medium | [LedgerBleed](LedgerBleed/) | Pending |
| Insufficient Session Expiration on logout | OWASP API2:2023 | Medium | [ZombieSession](ZombieSession/) | Pending |
| Origin validation bypass in global security middleware | OWASP API8:2023 | Medium | [GhostOrigin](GhostOrigin/) | Pending |

## Methodology

1. **Reconnaissance:** analysis of the code and the exposed attack surface of the API.
2. **Exploitation:** identification and validation of the flaw in a controlled training environment.
3. **PoC with evidence:** reproducible script, screenshots, and requests demonstrating the impact.
4. **Remediation:** documented impact and proposed mitigation for each finding.

## Disclaimer

This repository documents security findings discovered during an authorized audit of GTX Trading API, an educational project at UCS University (formerly MSMK), with no malicious intent or production use. All content is published for learning and portfolio purposes. It must not be run against production systems or any infrastructure without explicit authorization.

---

<p align="center">
  <sub>Findings documented within the GTX Trading API academic project.</sub>
</p>
