<p align="center">
  <img src="static/banner.png" alt="Banner de GhostWrite" width="100%">
</p>

<h1 align="center">GhostWrite</h1>

<p align="center">
  <b>Autorización defectuosa a nivel de función (OWASP API5:2023) en la API de trading GTX</b><br>
  Un rol <code>auditor</code> de solo lectura reescribe en silencio el precio de mercado usado para ejecutar las órdenes de otros usuarios.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/OWASP-API5%3A2023-red?style=for-the-badge" alt="OWASP API5:2023">
  <img src="https://img.shields.io/badge/severity-high-critical?style=for-the-badge" alt="Severidad: Alta">
  <img src="https://img.shields.io/badge/status-confirmed-success?style=for-the-badge" alt="Estado: Confirmado">
  <img src="https://img.shields.io/badge/python-3.11%2B-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/license-educational--use--only-lightgrey?style=for-the-badge" alt="Licencia: solo uso educativo">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/target-GTX%20Trading%20API-black?style=flat-square" alt="Objetivo: API de trading GTX">
  <img src="https://img.shields.io/badge/endpoint-GET%20%2Fapi%2Fmarket%2F%7Bsymbol%7D-black?style=flat-square" alt="Endpoint">
  <img src="https://img.shields.io/badge/role%20abused-auditor-black?style=flat-square" alt="Rol abusado: auditor">
</p>

<p align="center"> <sub>This README is in English. <a href="./README.es.md">Versión en español disponible aquí</a>.</sub> </p>

---

## Descripción general

`GhostWrite` es una prueba de concepto que demuestra que `GET /api/market/{symbol}` en la API de trading GTX no es un endpoint de solo lectura, a pesar de su verbo HTTP y de no incluir ninguna comprobación de rol (`require_roles`). Internamente, la ruta ejecuta un `INSERT ... ON CONFLICT DO UPDATE` sobre las tablas `market_data` y `market_history`, sobrescribiendo el precio de referencia del instrumento solicitado.

El script se autentica como `auditor` —el rol con menos privilegios definido en el sistema— y demuestra que este rol puede desencadenar una operación de escritura que, por diseño, no debería poder realizar.

## Vulnerabilidad

| Campo | Detalle |
|---|---|
| Clasificación | OWASP API5:2023 — Broken Function Level Authorization |
| Endpoint afectado | `GET /api/market/{symbol}` |
| Control ausente | `require_roles(user, ...)` |
| Rol usado en la PoC | `auditor` (solo lectura por diseño) |
| Efecto subyacente | `INSERT ... ON CONFLICT DO UPDATE` sobre `market_data` y `market_history` |
| Confirmación | Reconocido por los responsables del proyecto como un defecto no intencionado, no como comportamiento diseñado |

Todos los demás endpoints de escritura de la API aplican explícitamente una comprobación de rol (`POST /api/orders`, `POST /api/accounts`, `POST /api/instruments`, `POST /api/payments`, etc.). `refresh_market` es el único que solo verifica que exista una sesión, sin comprobar a qué rol pertenece.

## Impacto

- **Rompe la segregación de funciones.** Un rol pensado para supervisión de solo lectura puede alterar de forma indirecta el precio usado para ejecutar las operaciones enviadas por otros usuarios.
- **Afecta al motor de casación de órdenes.** `POST /api/orders` lee el mismo valor de `market_data` para calcular el precio de ejecución, el nocional de la orden y los controles de riesgo pre-trade (`max_order_notional`, `max_position_notional`, `max_daily_loss`).
- **Sin pista de auditoría.** A diferencia de las operaciones relacionadas con órdenes, que se registran en un `order_ledger` firmado y encadenado por hash, esta actualización de precio no deja constancia de qué usuario la desencadenó ni cuándo.

Informe técnico completo, salida de la PoC y pasos de remediación: [`GhostWrite_Vulnerability.md`](./GhostWrite_Vulnerability.es.md).

## Requisitos

```
python >= 3.8
pwntools
requests
pyotp
python-dotenv
```

## Instalación

```bash
git clone https://github.com/foxploit/gtx-trading-api-security-review.git
pip install -r requirements.txt
cd GhostWrite
cp .env.example .env   # fill in IP, ADMIN_MAIL, ADMIN_PASS
```

## Uso

```bash
python3 GhostWrite/poc.py
```

Si es necesario, el script creará un usuario `GhostWrite@GhostWrite.com` con el rol `auditor`, se autenticará con él y ejecutará la PoC contra cada símbolo devuelto por `/api/market-data`.

## Salida de ejemplo

<p align="center">
  <img src="static/PoC.png" alt="Banner de GhostWrite" width="100%">
</p>

Los precios y las marcas de tiempo (`captured_at`) cambian en el instante exacto en que la sesión del auditor lanza la petición, lo que confirma la escritura no autorizada.

## Remediación

1. Aplicar `require_roles(user, "admin", "risk_manager")` en `refresh_market`.
2. Separar la ruta de lectura (`GET`, sin efectos secundarios) de la actualización forzada del precio, exponiendo esta última como una operación `POST`/`PUT` explícita.
3. Registrar cada cambio del precio de referencia en un log auditable y a prueba de manipulaciones.
4. Auditar el resto de rutas `GET` de la API en busca del mismo patrón de un endpoint de lectura que oculta una escritura.

Análisis detallado en [`GhostWrite_Vulnerability.md`](./GhostWrite_Vulnerability.md).

## Aviso legal

Esta es una prueba de concepto educativa, desarrollada como parte de una evaluación académica autorizada (Unit 23 — Risk Analysis & System Testing) contra un entorno de entrenamiento controlado. No debe ejecutarse contra sistemas de producción ni contra ninguna infraestructura sin autorización explícita.

---

<p align="center">
  <sub>Hallazgo documentado y confirmado dentro del proyecto académico de la API de trading GTX.</sub>
</p>
