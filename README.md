# TIENDA SSH Panel Replacement (en desarrollo)

Proyecto independiente para evaluar y desarrollar un posible reemplazo funcional de TIENDA SSH. Parte del código de [Rahban SSH](https://github.com/rahbanssh/rahbanssh), con licencia MIT; se conservan sus avisos de licencia en `LICENSE`.

> **Estado: etapa de evaluación. No es todavía un reemplazo, no está listo para producción y no se probó en una VPS.** No conectar clientes reales ni usar cuentas, contraseñas o tokens reales.

## Qué incluye la base examinada

- Cuentas SSH con vencimiento, límites de conexión y cuota de tráfico.
- Revendedores y subrevendedores con asignación de recursos.
- Planes de servicio, portal de cliente y bot de ventas por Telegram.
- Auditoría y backups/restauración.
- Despliegue Docker y aislamiento de cuentas SSH del sistema anfitrión.

## Avance de la copia funcional

- Acceso acordado: existe una sola cuenta administradora; los vendedores ingresan con su propio usuario/contraseña y ven solamente sus cuentas. Solo el administrador crea, elimina, suspende y reactiva vendedores; puede abrir la vista filtrada de cada vendedor y operar sus cuentas. Al crear una cuenta o prueba desde esa vista, el vendedor queda preseleccionado. Suspender el panel bloquea las cuentas vigentes del vendedor; al reactivarlo solo regresan las no vencidas. Una migración fuerza vendedores a depender directamente del administrador y desactiva el permiso heredado de crear otros vendedores.
- La gestión SSH del upstream se conserva en esta copia aislada; no se ha conectado a una VPS ni se ejecutó su instalador.
- Añadido un flujo administrativo para crear pruebas SSH de 2, 6, 12 o 24 horas, con conexiones máximas y Observaciones almacenadas en SQLite. El vencimiento por hora se conserva al editar.
- Añadidos filtro de tipo «cuentas / pruebas» y marca visible para cuentas de prueba.
- Observaciones libres y persistentes disponibles también en solicitudes de compra y de alta de revendedor, con autorización según propietario/asignación; no se interpretan como estado de pago.
- Veintidós pruebas automatizadas pasan con `ResourceWarning` tratado como error. Incluyen administrador único, migración de vendedores a paneles directos, aislamiento, permisos, persistencia/escape de Observaciones, edición de cuentas, resumen local por vendedor y categorías aisladas/asignables/filtrables. La creación del usuario Unix está simulada; no prueba provisión en un sshd real, interfaz móvil en dispositivo ni integración VPS.
- No entregar como instalador de producción: aquí no se pudo ejecutar Docker ni probar instalación/rollback en un host aislado. El script puede cambiar SSH de la máquina cuando se configura el puerto de clientes como 22; requiere revisión y VPS desechable con consola de recuperación.
- Workflow `Prueba integral desechable del panel y SSH`: una corrida anterior en runner efímero validó construcción Compose, salud, login admin, alta temporal, autenticación SSH/password y forwarding SOCKS5 con ida/vuelta: https://github.com/florenciaamor36-ship-it/tienda-ssh-panel-replacement/actions/runs/48162203280. Se amplió ahora para probar el instalador standalone y rollback en el runner, usando un puerto SSH de clientes distinto de 22 para no mover el SSH del host. Esa nueva prueba está pendiente de ejecución/resultado; no equivale a probar traslado/rollback del SSH del host.
- La entrega sigue incompleta: módulos de paridad con TIENDA SSH y revisión de seguridad/operación pendientes. No instalar en VPS de cliente hasta concluir esas pruebas.
- La lista administrativa de vendedores resume cuentas totales/vigentes, tráfico contabilizado y última acción auditada por vendedor; no se presenta como consumo ni actividad SSH en vivo.
- Categorías locales por panel: alta, asignación y filtro de cuentas; no se pueden borrar mientras estén en uso y los vendedores no pueden leer las categorías de otro panel. No administra servidores ni protocolos.
- El formulario funcional de cuenta/prueba y edición está traducido al español; Observaciones reaparece al editar y se escapa al renderizar para evitar inyección HTML.
- `python3 build_installer.py` genera el instalador autónomo con el estado actual del panel, Dockerfile, configuración SSH y Compose; verifica byte a byte el contenido empaquetado y ejecuta `bash -n`. Esta comprobación local no instala ni despliega.
- La instalación real sigue pendiente de revisión adicional y una VPS nueva desechable con acceso de recuperación; no ejecutar en servidores activos.
- La URL de GitHub Pages es una **referencia visual estática**, no despliega esta aplicación. No usarla como panel operativo ni como demo funcional.
- La API que se comunicará con las VPS queda expresamente pospuesta hasta que el panel esté completado y aceptado al 100%.

## Pendiente para la paridad requerida

El alcance de TIENDA SSH incluye, además, cuentas y pruebas, protocolos requeridos, revendedores, servidores/categorías, pagos y ventas, cupones, métricas, enlaces de renovación y recuperación, correo/SMTP, API, CheckUser, administración, mensajes, seguridad, backups y una interfaz en español. La lista detallada y el estado están en [`GAP_ANALYSIS_ES.md`](GAP_ANALYSIS_ES.md).

## Seguridad

**No ejecutes `install.sh` en una VPS existente.** El instalador reorganiza los puertos SSH del host. Para probarlo, primero hace falta una VPS nueva y aislada con acceso de recuperación, y una revisión de seguridad de la configuración. Esta copia no cambia ni se conecta al panel TIENDA SSH original ni a sus servidores.

## Licencia

El código base conserva la licencia MIT y los avisos originales. Antes de integrar dependencias o redistribuir compilaciones, hay que revisar también las licencias de cada componente.
