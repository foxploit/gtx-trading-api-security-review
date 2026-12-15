<p align="center">
  <img src="static/banner.png" alt="Banner de ArgonFlood" width="100%">
</p>

<h1 align="center">ArgonFlood</h1>

<p align="center">
  <b>Consumo de recursos sin restricción mediante hashing Argon2 costoso en el endpoint de login de la API de trading GTX</b><br>
  El rate limit por email se evade rotando el correo en cada petición, permitiendo saturar el threadpool compartido con cómputo de hash costoso y degradar toda la API.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/OWASP-API4%3A2023-red?style=for-the-badge" alt="OWASP API4:2023">
  <img src="https://img.shields.io/badge/severity-high-orange?style=for-the-badge" alt="Severidad: Alta">
  <img src="https://img.shields.io/badge/status-confirmed-success?style=for-the-badge" alt="Estado: Confirmado">
  <img src="https://img.shields.io/badge/python-3.11%2B-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/license-educational--use--only-lightgrey?style=for-the-badge" alt="Licencia: solo uso educativo">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/target-GTX%20Trading%20API-black?style=flat-square" alt="Objetivo: API de trading GTX">
  <img src="https://img.shields.io/badge/scope-POST%20%2Fapi%2Flogin-black?style=flat-square" alt="Alcance: POST /api/login">
  <img src="https://img.shields.io/badge/root%20cause-rate%20limit%20por%20email-black?style=flat-square" alt="Causa raíz: rate limit por email">
</p>

<p align="center"> <sub>Este README está en español. <a href="./README.md">English version available here</a>.</sub> </p>

---

## Descripción general

`ArgonFlood` es una prueba de concepto que demuestra que `POST /api/login` en la API de trading GTX puede llevarse al agotamiento de recursos por un atacante que envía muchos intentos de login concurrentes con **direcciones de correo únicas e inexistentes**. Cada intento obliga al servidor a ejecutar un cómputo Argon2id costoso (`time_cost=3`, `memory_cost=65536`, `parallelism=2`) —ya sea para verificar un hash de contraseña real, o, para usuarios inexistentes, para ejecutar un hash señuelo como contramedida frente a ataques de temporización. Como el limitador de tasa está indexado por email, rotar el correo en cada petición basta para saltárselo por completo.

Dado que FastAPI ejecuta endpoints síncronos como `login()` en un threadpool compartido usado por toda la aplicación, saturarlo con cómputos de Argon2 concurrentes no solo ralentiza `/api/login`: degrada **cualquier otro endpoint**, incluidos los autenticados como `/api/me`. La PoC demuestra este impacto colateral directamente.

## Vulnerabilidad

| Campo | Detalle |
|---|---|
| Clasificación | OWASP API4:2023 — Unrestricted Resource Consumption |
| Componente afectado | Endpoint `login()` y su limitador de tasa por email (`login_attempts`) |
| Alcance | `POST /api/login` de forma directa; el threadpool compartido de FastAPI/Starlette afecta indirectamente a cualquier endpoint |
| Causa raíz | Rate limiting indexado por `body.email` (`login_attempts[body.email]`), sin ningún límite independiente del valor del correo |
| Confirmación | Reproducido de forma consistente contra el entorno de entrenamiento |

```python
now_epoch = time.time()
attempts = login_attempts[body.email]
while attempts and now_epoch - attempts[0] > 60:
    attempts.popleft()
if len(attempts) >= 8:
    raise HTTPException(429, "Demasiados intentos; inténtelo más tarde")
attempts.append(now_epoch)
```

El limitador solo mira `login_attempts[body.email]` —un deque nuevo por cada cadena de email distinta. Un atacante que envíe `ArgonFlood-0@...`, `ArgonFlood-1@...`, `ArgonFlood-2@...`, etc. nunca reutiliza una clave, así que ningún bucket individual llega nunca al límite de 8, por muchas peticiones concurrentes que se envíen. Cada una igualmente llega al paso costoso de Argon2:

```python
try:
    valid_password = hasher.verify(user["password_hash"], body.password) if user else False
    if not user:
        hasher.hash("dummy-password-value")
except VerifyMismatchError:
    valid_password = False
```

## Impacto

- **Bypass total del único freno en `/api/login`.** El supuesto de diseño del limitador —que el abuso proviene de intentos repetidos contra el mismo email— deja de sostenerse en cuanto el atacante controla el propio valor del correo.
- **El agotamiento del threadpool compartido degrada toda la API, no solo el login.** En la PoC, 200 intentos de login concurrentes tardaron ~15s en completarse de principio a fin, con peticiones individuales de 4-5s cada una. Durante esa misma ventana, una petición autenticada legítima a `/api/me` —normalmente ~0.02-0.2s— se disparó a **11.28s**.
- **No requiere autenticación ni autorización previa.** El flood usa únicamente credenciales inventadas e inexistentes; no necesita ninguna cuenta válida, token ni acceso previo.

Informe técnico completo, salida de la PoC y pasos de remediación: [`ArgonFlood_Vulnerability.es.md`](./ArgonFlood_Vulnerability.es.md).

## Requisitos

```
python >= 3.8
pwntools
httpx
requests
python-dotenv
pyotp
```

## Instalación

```bash
git clone https://github.com/foxploit/gtx-trading-api-security-review.git
pip install -r requirements.txt
cd ArgonFlood
cp .env.example .env   # fill in IP, ADMIN_MAIL, ADMIN_PASS
```

## Uso

```bash
python3 ArgonFlood/poc.py
```

El script inicia sesión como admin, provisiona una cuenta de bajo privilegio `auditor` como punto de observación, lanza 200 intentos de login concurrentes contra `/api/login` con correos únicos e inexistentes, y simultáneamente hace polling de `/api/me` como ese auditor para medir en tiempo real el impacto en la latencia de un cliente autenticado legítimo.

## Salida de ejemplo

<p align="center">
  <img src="static/PoC.png" alt="Salida de la PoC de ArgonFlood" width="100%">
</p>

Las 200 peticiones del flood devuelven `401` tras 4-5s cada una; el watcher concurrente muestra una llamada legítima a `/api/me` dispararse desde su línea base normal de ~0.02-0.2s hasta 11.28s durante el flood.

## Remediación

1. Añadir un límite de tasa independiente del valor del correo —por IP de origen, por conexión, o un token bucket global— para que rotar el email no permita evadir el throttling por completo.
2. Sacar el hashing costoso del threadpool de atención de peticiones, o acotar el número de cómputos Argon2 concurrentes con un semáforo, para que una ráfaga de intentos de login no pueda dejar sin capacidad de threadpool al resto de endpoints.
3. Considerar una comprobación previa ligera (p. ej. un desafío de proof-of-work o CAPTCHA tras N intentos fallidos desde el mismo origen) antes de que se ejecute siquiera el paso de hash costoso.
4. Añadir monitorización/alertas sobre la saturación del threadpool y el volumen de peticiones a `/api/login`, independientes de los contadores por email.

Análisis detallado en [`ArgonFlood_Vulnerability.es.md`](./ArgonFlood_Vulnerability.es.md).

## Aviso legal

Esta es una prueba de concepto educativa, desarrollada como parte de una evaluación académica autorizada (Unit 23 — Risk Analysis & System Testing) contra un entorno de entrenamiento controlado. No debe ejecutarse contra sistemas de producción ni contra ninguna infraestructura sin autorización explícita.

---

<p align="center">
  <sub>Hallazgo documentado y confirmado dentro del proyecto académico de la API de trading GTX.</sub>
</p>
