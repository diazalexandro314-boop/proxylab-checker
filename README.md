# ProxyLab All-in-One

Aplicación web FastAPI para probar proxies autorizados, comprobar IP de salida y obtener latencia, país e ISP.

## Despliegue en Render
1. Crea una cuenta en https://render.com.
2. Sube esta carpeta a un repositorio privado de GitHub.
3. En Render, elige **New + → Blueprint** y conecta el repositorio.
4. Render leerá `render.yaml` y desplegará la app.
5. Abre la URL `https://...onrender.com` que Render te asigne.

## Scamalytics
Esta versión NO consulta ni extrae datos de Scamalytics sin autorización. La columna indica `API_KEY_REQUIRED`. Para habilitar el score real, consigue acceso/API oficial de Scamalytics y añade la integración conforme a su documentación y límites.

## Limitaciones
- Hasta 300 proxies por lote; concurrencia limitada a 15.
- En planes gratuitos, el servidor puede dormir y las comprobaciones pueden tardar.
- El navegador no puede probar SOCKS directamente; el backend realiza la conexión.
- Los endpoints externos de IP/ISP pueden aplicar límites.
- No uses proxies que no tengas autorización para probar.
- La aplicación bloquea direcciones de proxy privadas/locales para reducir riesgos SSRF.
