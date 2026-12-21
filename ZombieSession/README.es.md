<p align="center">
  <img src="static/banner.png" alt="Banner de ZombieSession" width="100%">
</p>

<h1 align="center">ZombieSession</h1>

<p align="center">
  <b>Expiración de sesión insuficiente al cerrar sesión (OWASP API2:2023 / CWE-613) en la GTX Trading API</b><br>
  Cerrar sesión borra las cookies del navegador — nunca revoca el JWT que realmente concede el acceso.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/OWASP-API2%3A2023-red?style=for-the-badge" alt="OWASP API2:2023">
  <img src="https://img.shields.io/badge/CWE-613-red?style=for-the-badge" alt="CWE-613">
  <img src="https://img.shields.io/badge/severidad-media--alta-orange?style=for-the-badge" alt="Severidad: Media-Alta">
  <img src="https://img.shields.io/badge/estado-reportado-yellow?style=for-the-badge" alt="Estado: Reportado">
  <img src="https://img.shields.io/badge/python-3.11%2B-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/licencia-solo--uso--educativo-lightgrey?style=for-the-badge" alt="Licencia: Solo uso educativo">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/objetivo-GTX%20Trading%20API-black?style=flat-square" alt="Objetivo: GTX Trading API">
  <img src="https://img.shields.io/badge/endpoint-POST%20%2Fapi%2Flogout-black?style=flat-square" alt="Endpoint">
  <img src="https://img.shields.io/badge/rol%20abusado-cualquier%20rol%20autenticado-black?style=flat-square" alt="Rol abusado: cualquier rol autenticado">
</p>

<p align="center"> <sub>Este README está en español. <a href="./README.md">English version available here</a>.</sub> </p>

---

## Resumen

`ZombieSession` es una prueba de concepto que demuestra que `POST /api/logout` en la GTX Trading API no cierra realmente la sesión: únicamente borra las cookies `gtx_session` y `gtx_csrf` del navegador del **cliente**. El servidor nunca revoca, invalida ni añade a una lista negra el JWT subyacente, por lo que una copia de las cookies capturada *antes* del logout sigue siendo totalmente válida y reutilizable durante el resto de la vida original del token, como si el usuario nunca hubiera cerrado sesión.

El script inicia sesión como administrador, captura sus cookies de sesión, llama a `/api/logout` y después reutiliza esas cookies previas al logout desde una `requests.Session` completamente nueva y sin relación con la original, contra `GET /api/me`. La petición reutilizada tiene éxito y devuelve la identidad completa del administrador, demostrando que la credencial que realmente concede el acceso nunca fue revocada.

## Vulnerabilidad

| Campo | Detalle |
|---|---|
| Clasificación | OWASP API2:2023 — Broken Authentication (Insufficient Session Expiration) / CWE-613 |
| Endpoint afectado | `POST /api/logout` |
| Control ausente | Revocación de sesión/token en el servidor (lista negra de `jti` o equivalente) al cerrar sesión |
| Rol usado en la PoC | `admin` (el impacto escala con el privilegio del rol) |
| Efecto subyacente | `current_user()` acepta cualquier token sintáctica y criptográficamente válido y no caducado, sin importar si se llamó a `/api/logout` para él |
| Estado | Reportado, pendiente de confirmación por el responsable del proyecto |

`logout()` solo llama a `response.delete_cookie(...)` para `gtx_session` y `gtx_csrf`; nunca toca la base de datos, nunca comprueba una lista de revocación y nunca rota `JWT_SECRET`. `current_user()` tampoco tiene ninguna comprobación equivalente: acepta cualquier token cuya firma y claim `exp` sigan siendo válidas y cuyo `sub` siga mapeando a un usuario activo. No existe ningún concepto de "esta sesión ha terminado" en el servidor que sea independiente de la propia caducidad del token (`JWT_TTL`, 15 minutos por defecto).

## Impacto

- **El logout no termina la sesión.** Cualquiera que haya obtenido una copia de la cookie `gtx_session` de un usuario —mediante XSS, una extensión comprometida, una máquina compartida o pública, una captura de proxy/logs, o un archivo HAR filtrado— mantiene acceso completo como ese usuario durante hasta `JWT_TTL` minutos, **independientemente de si el usuario legítimo ha cerrado sesión**. El botón "Cerrar sesión" da una falsa sensación de seguridad.
- **Sin palanca de respuesta a incidentes.** No hay forma de invalidar de inmediato una sesión sospechosa de estar comprometida (no hay lista de revocación, ni versionado de tokens, ni "cerrar sesión en todas partes"). La única mitigación disponible hoy es esperar a que expire el TTL o rotar `JWT_SECRET` a nivel de plataforma, lo que invalida *todas* las sesiones, no solo la comprometida.
- **Riesgo elevado en roles privilegiados.** Los tokens de `admin` y `risk_manager` llevan acceso de nivel `READ_ALL_ROLES`, por lo que un token de admin filtrado sigue siendo totalmente explotable durante toda su vida restante incluso después de que el admin detecte el compromiso y cierre sesión.

Análisis técnico completo y salida de la PoC: [`ZombieSession_Vulnerability.md`](./ZombieSession_Vulnerability.md).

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
cd ZombieSession
cp .env.example .env   # rellenar IP, ADMIN_MAIL, ADMIN_PASS
```

## Uso

```bash
python3 ZombieSession/poc.py
```

El script inicia sesión como el administrador configurado, captura las cookies `gtx_session`/`gtx_csrf`, llama a `/api/logout`, crea una `requests.Session` completamente nueva sin ninguna relación con la original, le asigna las cookies previas al logout y llama a `GET /api/me` para demostrar que la sesión supuestamente "cerrada" sigue totalmente autenticada.

## Ejemplo de salida

<p align="center">
  <img src="static/PoC.png" alt="Salida de la PoC de ZombieSession" width="100%">
</p>

```
Token still valid after logout! {"id": ..., "email": "...", "role": "admin", ...}
```

El token reutilizado, supuestamente "cerrado", es aceptado por el servidor y devuelve la identidad y el rol completos de la cuenta de administrador, confirmando que la sesión nunca fue realmente revocada.

## Remediación

1. Convertir el logout en un evento del lado del servidor: añadir un claim `jti` al emitir el token, registrarlo en una tabla `sessions` al iniciar sesión, marcarlo como revocado en `/api/logout`, y rechazar en `current_user()` cualquier token cuyo `jti` ya no esté activo.
2. Acortar el `JWT_TTL` para roles sensibles (`admin`, `risk_manager`) y/o exigir reautenticación reforzada (step-up) para acciones de alto impacto, para acotar la ventana de exposición aunque la revocación se retrase.
3. Añadir un endpoint de "cerrar sesión en todas partes" / gestión de sesiones, para que un usuario o un administrador en su nombre pueda revocar de inmediato todas las sesiones activas de una cuenta, de forma independiente a la rotación de `JWT_SECRET`.
4. Auditar el resto de la API en busca del mismo patrón: cualquier lugar donde "terminar el acceso" se implemente solo borrando un artefacto del lado del cliente (cookie, token en local storage) en lugar de mediante un cambio de estado en el servidor.

Análisis detallado en [`ZombieSession_Vulnerability.md`](./ZombieSession_Vulnerability.md).

## Aviso legal

Esta es una prueba de concepto educativa, desarrollada como parte de una evaluación académica autorizada (Unit 23 — Risk Analysis & System Testing) contra un entorno de entrenamiento controlado. No debe ejecutarse contra sistemas en producción ni contra ninguna infraestructura sin autorización explícita.

---

<p align="center">
  <sub>Hallazgo documentado dentro del proyecto académico de la GTX Trading API.</sub>
</p>
