# Evaluación inicial: reemplazo de TIENDA SSH

Fecha de revisión: 2026-12-07
Base de evaluación: Rahban SSH, copia local del repositorio público `rahbanssh/rahbanssh` (licencia MIT). No se instaló ni ejecutó el instalador.

## Alcance confirmado en el proyecto base
- Gestión de cuentas SSH: creación, desactivación, extensión, desconexión y regeneración; expiración, cuota/tráfico y límites de conexiones.
- Gestión de revendedores y subrevendedores con límites de recursos y vencimientos.
- Planes de servicio, portal/configuración de clientes, uso y sesiones.
- Bot de ventas de Telegram y avisos de pedidos.
- Auditoría y backups/restauración.
- Docker; usuarios SSH aislados del sistema anfitrión.

## Brechas para sustituir las funciones vistas en TIENDA SSH
1. Tipos de cuenta/protocolo: confirmar soporte real de V2Ray/Xray y cuentas combinadas; el enfoque verificado de Rahban es túnel SSH.
2. Pruebas: ajustar duración, cantidad de conexiones, caducidad, controles antiabuso y flujos de demo equivalentes.
3. Gestión comercial: pasarelas de pago locales/internacionales, comprobación de pago, ventas automáticas y reventas; hoy no hay evidencia de paridad con el flujo de pagos de TIENDA SSH.
4. Cupones, precios por moneda, métricas financieras y filtros/historial de pagos.
5. Renovación pública y recuperación segura de credenciales por correo; SMTP y plantillas WhatsApp/Telegram/correo configurables.
6. API pública compatible/documentada, OpenAPI/Postman, webhooks, límites y guías de integración.
7. Integración/compatibilidad CheckUser para DTunnel y Conecta4G/5G, conteo/límite por dispositivo y fuentes externas en cascada.
8. Administración: roles/permisos detallados, avisos de sistema, configuración de marca/temas/PWA y controles centralizados de seguridad.
9. Migración/importación y exportación de datos con validación, sin tocar el panel actual.
10. Interfaz: traducir y adaptar completamente al español rioplatense; revisar accesibilidad y experiencia móvil.

## Reglas de seguridad y despliegue
- Esta es solo una copia de trabajo; no se modificó TIENDA SSH ni ninguna VPS.
- No ejecutar `install.sh` en servidores existentes. El instalador de Rahban cambia la separación de puertos SSH; requeriría una VPS limpia y aislada, con acceso de recuperación.
- No migrar clientes ni almacenar credenciales reales en esta copia.
- Antes de llamar al producto reemplazo: implementar brechas prioritarias, pruebas automatizadas y manuales, restauración de backup verificada y prueba completa de conexión/renovación en entorno aislado.
- Mantener notices/licencia MIT de la base y revisar licencias de cada dependencia e integración.

## Orden propuesto de trabajo
1. Inventario técnico completo del proyecto base, dependencias y modelo de datos (sin ejecutar instalador).
2. Especificación de equivalencia funcional y decisiones sobre protocolos, ventas, monedas e integraciones.
3. Diseño de módulos y migraciones de datos; conservar la copia original intacta.
4. Implementación por bloques: español/roles; clientes y cuentas; pruebas y renovaciones; revendedores; pagos/ventas; notificaciones/API/CheckUser; backups y auditoría.
5. Pruebas aisladas automatizadas y de aceptación; después, despliegue solo en VPS de prueba nueva con autorización expresa.

## Estado real
Evaluación preliminar y copia aislada creadas. No hay cambios funcionales todavía; no es aún un reemplazo, no está desplegado y no se probó conexión SSH real.
