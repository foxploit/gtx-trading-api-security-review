<p align="center">
  <img src="static/banner.png" alt="Banner de LedgerBleed" width="100%">
</p>

<h1 align="center">LedgerBleed</h1>

<p align="center">
  <b>Autorización defectuosa a nivel de objeto (OWASP API1:2023) en la API de trading GTX</b><br>
  Una cuenta <code>trader</code> normal puede conocer el estado del ledger de toda la plataforma, perteneciente a cualquier otro cliente.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/OWASP-API1%3A2023-red?style=for-the-badge" alt="OWASP API1:2023">
  <img src="https://img.shields.io/badge/severity-medium-orange?style=for-the-badge" alt="Severidad: Media">
  <img src="https://img.shields.io/badge/status-reported-yellow?style=for-the-badge" alt="Estado: Reportado">
  <img src="https://img.shields.io/badge/python-3.11%2B-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/license-educational--use--only-lightgrey?style=for-the-badge" alt="Licencia: solo uso educativo">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/target-GTX%20Trading%20API-black?style=flat-square" alt="Objetivo: API de trading GTX">
  <img src="https://img.shields.io/badge/endpoint-GET%20%2Fapi%2Forder--ledger%2Fverify-black?style=flat-square" alt="Endpoint">
  <img src="https://img.shields.io/badge/role%20abused-trader-black?style=flat-square" alt="Rol abusado: trader">
</p>

<p align="center"> <sub>Este README está en español. <a href="./README.md">English version available here</a>.</sub> </p>

---

## Descripción general

`LedgerBleed` es una prueba de concepto que demuestra que `GET /api/order-ledger/verify` en la API de trading GTX ignora el aislamiento por cliente aplicado en el resto del sistema. Su endpoint hermano, `GET /api/order-ledger`, acota correctamente a un rol no privilegiado a las filas de su propia cuenta (`AND o.owner_id=%s`); el endpoint de verificación no aplica ningún filtro de este tipo a nadie.

El script crea dos cuentas `trader` totalmente independientes y demuestra que una de ellas, con solo invocar este endpoint, conoce el `event_count` y el `last_hash` del ledger de **toda la plataforma** —valores que cambian únicamente por operaciones enviadas por el otro cliente, completamente ajeno.

## Vulnerabilidad

| Campo | Detalle |
|---|---|
| Clasificación | OWASP API1:2023 — Broken Object Level Authorization |
| Endpoint afectado | `GET /api/order-ledger/verify` |
| Control ausente | Acotación por propiedad (`o.owner_id=%s`), presente en el endpoint hermano `GET /api/order-ledger` pero ausente aquí |
| Rol usado en la PoC | `trader` (estrictamente aislado a su propio cliente en el resto del sistema) |
| Efecto subyacente | `SELECT ... FROM order_ledger` completo y sin acotar, expuesto como un oráculo de contador/hash entre clientes |
| Estado | Reportado, pendiente de confirmación por el responsable del proyecto |

Todos los demás endpoints de lectura de la API (`GET /api/order-ledger`, `GET /api/positions`, `GET /api/accounts`, `GET /api/risk/events`) restringen correctamente a un `trader` a sus propios datos mediante `account_query_scope` / `visible_order_filter`. `verify_order_ledger` es el único que devuelve estado global de toda la plataforma sin importar el rol del llamante.

## Impacto

- **Rompe el aislamiento por cliente.** Un `trader` —el rol base del sistema, confinado en el resto de la API a su propia cuenta— puede observar estado global del ledger entre clientes.
- **Canal encubierto / oráculo de actividad.** Consultando el endpoint antes y después de una acción, un trader puede detectar en tiempo real que un cliente ajeno acaba de operar, sin haber tenido nunca privilegios `admin`, `risk_manager` ni `auditor`.
- **Posible fuga de IDs.** Ante una comprobación de integridad fallida, el endpoint devuelve `first_invalid_event_id`, un ID interno en bruto que puede pertenecer a la orden de otro cliente.

Informe técnico completo y salida de la PoC: [`LedgerBleed_Vulnerability.es.md`](./LedgerBleed_Vulnerability.es.md).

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
cd LedgerBleed
cp .env.example .env   # fill in IP, ADMIN_MAIL, ADMIN_PASS
```

## Uso

```bash
python3 LedgerBleed/poc.py
```

Si es necesario, el script creará un usuario auditor `LedgerBleed@LedgerBleed.com` y dos usuarios trader independientes (`PoC-1`, `PoC-2`) con sus propios clientes y cuentas, y demostrará que PoC-1 puede observar el estado del ledger generado por la operación ajena de PoC-2.

## Salida de ejemplo

<p align="center">
  <img src="static/PoC.png" alt="Salida de la PoC de LedgerBleed" width="100%">
</p>

`event_count` y `last_hash` cambian para PoC-1 únicamente por la operación ajena de PoC-2, confirmando la fuga entre clientes.

## Remediación

1. Aplicar `require_roles(user, "admin", "risk_manager", "auditor")` en `verify_order_ledger`, o acotarlo por `o.owner_id=%s` igual que hace `list_order_ledger`.
2. Dejar de devolver IDs internos en bruto (`first_invalid_event_id`) a roles no privilegiados.
3. Auditar el resto de la API en busca del mismo patrón: un endpoint de agregación sobre toda la tabla protegido únicamente por `current_user(request)` sin filtro de propiedad.

Análisis detallado en [`LedgerBleed_Vulnerability.es.md`](./LedgerBleed_Vulnerability.es.md).

## Aviso legal

Esta es una prueba de concepto educativa, desarrollada como parte de una evaluación académica autorizada (Unit 23 — Risk Analysis & System Testing) contra un entorno de entrenamiento controlado. No debe ejecutarse contra sistemas de producción ni contra ninguna infraestructura sin autorización explícita.

---

<p align="center">
  <sub>Hallazgo documentado dentro del proyecto académico de la API de trading GTX.</sub>
</p>
