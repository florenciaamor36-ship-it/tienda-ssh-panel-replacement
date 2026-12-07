# TIENDA SSH Panel Replacement (en desarrollo)

Proyecto independiente para evaluar y desarrollar un posible reemplazo funcional de TIENDA SSH. Parte del código de [Rahban SSH](https://github.com/rahbanssh/rahbanssh), con licencia MIT; se conservan sus avisos de licencia en `LICENSE`.

> **Estado: etapa de evaluación. No es todavía un reemplazo, no está listo para producción y no se probó en una VPS.** No conectar clientes reales ni usar cuentas, contraseñas o tokens reales.

## Qué incluye la base examinada

- Cuentas SSH con vencimiento, límites de conexión y cuota de tráfico.
- Revendedores y subrevendedores con asignación de recursos.
- Planes de servicio, portal de cliente y bot de ventas por Telegram.
- Auditoría y backups/restauración.
- Despliegue Docker y aislamiento de cuentas SSH del sistema anfitrión.

## Pendiente para la paridad requerida

El alcance de TIENDA SSH incluye, además, cuentas y pruebas, protocolos requeridos, revendedores, servidores/categorías, pagos y ventas, cupones, métricas, enlaces de renovación y recuperación, correo/SMTP, API, CheckUser, administración, mensajes, seguridad, backups y una interfaz en español. La lista detallada y el estado están en [`GAP_ANALYSIS_ES.md`](GAP_ANALYSIS_ES.md).

## Seguridad

**No ejecutes `install.sh` en una VPS existente.** El instalador reorganiza los puertos SSH del host. Para probarlo, primero hace falta una VPS nueva y aislada con acceso de recuperación, y una revisión de seguridad de la configuración. Esta copia no cambia ni se conecta al panel TIENDA SSH original ni a sus servidores.

## Licencia

El código base conserva la licencia MIT y los avisos originales. Antes de integrar dependencias o redistribuir compilaciones, hay que revisar también las licencias de cada componente.
