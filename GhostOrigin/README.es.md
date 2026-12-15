<p align="center">
  <img src="static/banner.png" alt="Banner de GhostOrigin" width="100%">
</p>

<h1 align="center">GhostOrigin</h1>

<p align="center">
  <b>Bypass de validación de Origin en el middleware de seguridad de la API de trading GTX</b><br>
  Omitir la cabecera <code>Origin</code> deja pasar cualquier petición de escritura que debería bloquearse, filtrando credenciales de la cuenta admin.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/OWASP-API8%3A2023-red?style=for-the-badge" alt="OWASP API8:2023">
  <img src="https://img.shields.io/badge/severity-critical-critical?style=for-the-badge" alt="Severidad: Crítica">
  <img src="https://img.shields.io/badge/status-confirmed-success?style=for-the-badge" alt="Estado: Confirmado">
  <img src="https://img.shields.io/badge/python-3.11%2B-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/license-educational--use--only-lightgrey?style=for-the-badge" alt="Licencia: solo uso educativo">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/target-GTX%20Trading%20API-black?style=flat-square" alt="Objetivo: API de trading GTX">
  <img src="https://img.shields.io/badge/scope-all%20state--changing%20endpoints-black?style=flat-square" alt="Alcance: todos los endpoints de escritura">
  <img src="https://img.shields.io/badge/root%20cause-missing%20Origin%20header-black?style=flat-square" alt="Causa raíz: cabecera Origin ausente">
</p>

<p align="center"> <sub>This README is in English. <a href="./README.es.md">Versión en español disponible aquí</a>.</sub> </p>

---

## Descripción general

`GhostOrigin` es una prueba de concepto que demuestra que el middleware de seguridad de la API de trading GTX, encargado de validar la cabecera `Origin` en las peticiones de escritura (`POST`/`PUT`/`PATCH`/`DELETE`), **solo aplica la comprobación cuando la cabecera está presente**. Si el cliente simplemente omite `Origin`, el middleware la trata como si fuera válida y deja pasar la petición sin más control.

El fallo está en el middleware global, por lo que **afecta a todos los endpoints de escritura de la API**, no a uno en particular. La PoC lo demuestra contra `POST /api/login` únicamente porque es el primer endpoint con el que se topó durante las pruebas, no porque sea el único afectado.

El script envía dos peticiones de login idénticas: una con un `Origin` no permitido (que el servidor bloquea correctamente) y otra sin cabecera `Origin` en absoluto (que el servidor acepta), demostrando que basta con no enviar la cabecera para saltarse por completo esta capa de protección en cualquier ruta protegida por el mismo middleware.

## Vulnerabilidad

| Campo | Detalle |
|---|---|
| Clasificación | OWASP API8:2023 — Security Misconfiguration |
| Componente afectado | `security_middleware`, aplicado globalmente a toda la API |
| Alcance | Todos los endpoints `POST`/`PUT`/`PATCH`/`DELETE` del sistema |
| Endpoint usado en la PoC | `POST /api/login` (el primero encontrado, no el único vulnerable) |
| Causa raíz | `if origin and origin not in ALLOWED_ORIGINS:` — la ausencia de la cabecera hace que el `and` corte en corto y nunca se evalúe la comprobación |
| Confirmación | Reproducido de forma consistente contra el entorno de entrenamiento |

```python
if origin and origin not in ALLOWED_ORIGINS:
    return JSONResponse({"detail": "Origen no permitido"}, status_code=403)
```

Con un `Origin` presente pero no autorizado (p. ej. `http://evil.example`), la condición se cumple y la petición se bloquea con `403`. Sin cabecera `Origin`, `origin` es `None`, el `and` nunca llega a evaluar `not in ALLOWED_ORIGINS`, y la petición se procesa con normalidad. Como la comprobación vive en el middleware global, el mismo bypass aplica a cualquier ruta de escritura de la API, no solo a `/api/login`.

## Impacto

- **Bypass total del control de Origin en toda la API.** Cualquier cliente que no sea un navegador (scripts, `curl`, Burp Suite, herramientas de automatización) puede omitir la cabecera `Origin` y saltarse esta capa de protección en cualquier endpoint `POST`/`PUT`/`PATCH`/`DELETE`, sin esfuerzo adicional.
- **Filtración de datos sensibles en la respuesta.** En la PoC contra `/api/login`, la petición sin `Origin` no solo se acepta: devuelve en el cuerpo de la respuesta el `id`, `email`, `role`, `csrf_token`, estado de `mfa_enabled` y la `signing_public_key` de la cuenta `admin@gtx.local`, exponiendo datos que deberían estar protegidos por este mismo control.
- **Falsa sensación de seguridad.** El middleware da la impresión de aplicar una política estricta de Origin (y de hecho lo hace frente a un `Origin` explícito y no permitido), lo que puede llevar a confiar en esta protección como si cubriera todos los casos, cuando en realidad tiene un hueco trivial de explotar que afecta a cada ruta protegida por él.

Informe técnico completo, salida de la PoC y pasos de remediación: [`GhostOrigin_Vulnerability.es.md`](./GhostOrigin_Vulnerability.es.md).

## Requisitos

```
python >= 3.8
pwntools
requests
python-dotenv
```

## Instalación

```bash
git clone https://github.com/foxploit/gtx-trading-api-security-review.git
pip install -r requirements.txt
cd GhostOrigin
cp .env.example .env   # fill in IP, ADMIN_MAIL, ADMIN_PASS
```

## Uso

```bash
python3 GhostOrigin/poc.py
```

El script lanza dos peticiones a `/api/login`: una con un `Origin` no permitido y otra sin cabecera `Origin`, mostrando el `status code` y la respuesta del servidor en cada caso. El endpoint se usa solo como ejemplo representativo del bypass; el mismo comportamiento es reproducible contra cualquier otra ruta de escritura de la API.

## Salida de ejemplo

<p align="center">
  <img src="static/PoC.png" alt="Salida de la PoC de GhostOrigin" width="100%">
</p>

La petición con `Origin: http://evil.example` se bloquea con `403 Forbidden`. La petición sin cabecera `Origin` se acepta con `200 OK`, devolviendo los datos de la cuenta `admin@gtx.local`.

## Remediación

1. Cambiar la condición a `if origin not in ALLOWED_ORIGINS:`, de forma que la ausencia de la cabecera se trate como no autorizada, no como válida. Al estar en el middleware global, un único cambio corrige el fallo en toda la API.
2. Si existen clientes legítimos server-to-server que no envían `Origin`, exigirles siempre un token CSRF o un mecanismo de autenticación independiente, en vez de depender únicamente de la comprobación de Origin.
3. Auditar los demás controles del middleware (CSRF, cabeceras de seguridad) para confirmar que ninguno depende igualmente de que una cabecera esté presente para aplicarse.
4. Evitar devolver campos sensibles (`csrf_token`, `signing_public_key`) en el cuerpo de la respuesta de login salvo que sea estrictamente necesario para el cliente.

Análisis detallado en [`GhostOrigin_Vulnerability.es.md`](./GhostOrigin_Vulnerability.es.md).

## Aviso legal

Esta es una prueba de concepto educativa, desarrollada como parte de una evaluación académica autorizada (Unit 23 — Risk Analysis & System Testing) contra un entorno de entrenamiento controlado. No debe ejecutarse contra sistemas de producción ni contra ninguna infraestructura sin autorización explícita.

---

<p align="center">
  <sub>Hallazgo documentado y confirmado dentro del proyecto académico de la API de trading GTX.</sub>
</p>
