# Reporte GTX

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

<p align="center"> <sub>Este README está en español. <a href="./README.md">English version available here</a>.</sub> </p>

---

## Descripción general

Este repositorio recopila hallazgos de seguridad y pruebas de concepto (PoC) sobre **GTX Trading API**, un proyecto educativo de la universidad desarrollado con FastAPI y PostgreSQL. Cada hallazgo se documenta en su propia carpeta, con el informe técnico, el código de la PoC y las recomendaciones de remediación.

## Hallazgos

| Hallazgo | Clasificación | Severidad | Archivo | Parche |
|---|---|---|---|---|
| Consumo de recursos sin restricción por hashing Argon2 costoso en `/api/login` | OWASP API4:2023 | Alta | [ArgonFlood](ArgonFlood/) | Pendiente |
| Autorización defectuosa a nivel de función en `GET /api/market/{symbol}` | OWASP API5:2023 | Alta | [GhostWrite](GhostWrite/) | Pendiente |
| Autorización defectuosa a nivel de objeto en `GET /api/order-ledger/verify` | OWASP API1:2023 | Media | [LedgerBleed](LedgerBleed/) | Pendiente |
| Expiración de sesión insuficiente al cerrar sesión | OWASP API2:2023 | Media | [ZombieSession](ZombieSession/) | Pendiente |
| Bypass de validación de Origin en el middleware de seguridad global | OWASP API8:2023 | Media | [GhostOrigin](GhostOrigin/) | Pendiente |

## Metodología

1. **Reconocimiento:** análisis del código y de la superficie expuesta de la API.
2. **Explotación:** identificación y validación del fallo en un entorno de entrenamiento controlado.
3. **PoC con evidencia:** script reproducible, capturas y peticiones que demuestran el impacto.
4. **Remediación:** impacto documentado y mitigación propuesta para cada hallazgo.

## Aviso legal

Este repositorio documenta hallazgos de seguridad encontrados durante una auditoría autorizada sobre GTX Trading API, un proyecto educativo de la Universidad UCS (anteriormente MSMK), sin fines maliciosos ni producción real. Todo el contenido se publica con fines de aprendizaje y portfolio. No debe ejecutarse contra sistemas de producción ni contra ninguna infraestructura sin autorización explícita.

---

<p align="center">
  <sub>Hallazgos documentados dentro del proyecto académico de la API de trading GTX.</sub>
</p>
