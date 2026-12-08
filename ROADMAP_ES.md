# Alcance y etapas — reemplazo completo del panel TIENDA SSH

**Estado:** planificación + base técnica; en desarrollo. **No está listo para producción.**

## Regla de trabajo

Todo el panel se implementa, traduce y prueba primero en este repositorio y en entornos locales/de prueba aislados. **La instalación en una VPS se deja para la última etapa**, una vez completadas las funciones y pruebas, y con revisión del plan de despliegue. No se conecta ni modifica TIENDA SSH ni sus VPS durante el desarrollo.

## Criterio de “panel completo”

No se considera completo por tener una pantalla de demostración o porque compile. Debe cubrir los flujos funcionales que usa el panel actual, con controles de permisos, validaciones, persistencia, tratamiento de errores, pruebas automatizadas y documentación; los servicios externos (servidores SSH, pagos, correo y bots) deben poder probarse en sandbox sin tocar cuentas de clientes.

## Etapa 0 — inventario y arquitectura (en curso)

- [x] Crear repositorio público separado y conservar avisos/licencia de la base MIT.
- [x] Registrar los módulos disponibles en Rahban y las principales brechas conocidas.
- [x] Confirmar la suite existente del upstream: 3 pruebas pasan desde el directorio del proyecto.
- [ ] Mapear cada pantalla/acción y cada entidad de datos contra el panel TIENDA SSH.
- [ ] Definir modelos, roles/permisos, configuración y API antes de añadir módulos que dupliquen datos.
- [ ] Sustituir credenciales de ejemplo y documentar gestión segura de secretos; nunca versionar secretos reales.

## Etapa 1 — interfaz y administración en español

- [~] Añadir traducción inicial de navegación, dashboard, formularios de cuenta/revendedor/planes, ajustes, descargas, entrega de credenciales, solicitudes de venta, registro de actividad y errores habituales; establecer `lang=es` y dirección LTR.
- [ ] Completar traducción de pantallas, avisos dinámicos, correos y mensajes del bot de Telegram a español claro/rioplatense.
- [~] Reconstruir la referencia visual pública desde la hoja de estilos, marca y módulos compilados que entregó la usuaria; incluye navegación, dashboard, cuentas y pantallas de referencia con diseño adaptable. Es una preview estática, no sustituye la interfaz funcional del panel ni consulta servicios reales.
- [ ] Completar la interfaz funcional para escritorio y móvil, conservar accesibilidad y formatos locales de fecha/hora/moneda.
- [~] Modelo de acceso acordado: una sola cuenta administradora; vendedores con usuario/contraseña y panel aislado. Solo el administrador puede crear o dar de baja vendedores y acceder a su panel/datos; el servidor valida permisos aunque se invoquen rutas directamente. En desarrollo se aplicó migración para dejar todos los vendedores bajo el único administrador; validación integral de sesiones, panel móvil y aceptación aún pendiente.
- [ ] Completar administración de sesiones, cambios de contraseña, recuperación y auditoría de accesos.
- [ ] Ajustes de marca, nombre, logo, colores, tema y experiencia PWA.
- [ ] Plantillas editables por canal con vista previa y variables validadas.

## Etapa 2 — núcleo de cuentas y servidores

- [ ] Cuentas SSH: alta/edición, activación/desactivación, baja, renovación, expiración, reinicio de uso, regeneración de credenciales, desconexión y consulta de estado.
- [~] Formulario administrativo para pruebas SSH añadido a la copia funcional: duración 2/6/12/24 horas, conexiones, vencimiento automático con hora y Observaciones persistidas. La edición mantiene la hora exacta del vencimiento. Una prueba del manejador administrativo verifica envío, persistencia y respuesta con la provisión del usuario Unix simulada; el alta completa en servidor SSH aislado, expiración automática en servicio y permisos requieren pruebas adicionales.
- [~] Búsqueda por usuario/observaciones/grupo y filtros conectado, activo, vencido, desactivado, cuota agotada; añadido filtro persistente entre pruebas SSH y cuentas normales. Faltan UUID, tipos de protocolo/categoría del original y filtros completos de creador/vencimiento/conexiones.
- [~] Categorías locales por panel vendedor: alta, asignación al crear/editar cuenta, visualización y filtro; aislamiento entre vendedores y bloqueo al borrar si hay cuentas asociadas, cubiertos por prueba. No configuran servidores ni protocolos; falta paridad con categorías del panel original.
- [ ] Servidores y nodos: configuración, estado, sincronización/reintentos y manejo visible de fallas.
- [ ] Especificar cuáles protocolos adicionales serán obligatorios: V2Ray/Xray o cuenta combinada. Rahban verificado hasta ahora parte del túnel SSH; no prometer paridad de protocolos aún.
- [ ] Límites por dispositivo y compatibilidad CheckUser con DTunnel y Conecta4G/5G; fuentes externas en cascada si se confirma la necesidad.

## Etapa 3 — clientes y revendedores

- [~] Paneles de vendedores independientes por credencial y datos de clientes filtrados por propietario. Se cerró creación/eliminación y baja/reactivación al administrador, se fuerza jerarquía plana bajo el único administrador, y el administrador puede abrir la vista filtrada y operar las cuentas; al crear cuenta/prueba desde ella, el vendedor queda preseleccionado. Dar de baja deshabilita el panel y bloquea el acceso de sus cuentas; reactivar recupera solo las cuentas aún vigentes. Aislamiento, filtros y flujo probados en local; faltan más entidades e interfaz desplegada.
- [~] Crédito y asignación con controles de saldo/vencimiento presentes; faltan suscripciones, liquidación de recursos, planes y descuentos por tramo.
- [~] Vista de vendedores ampliada con conteo de cuentas, vigentes, tráfico contabilizado y última acción de auditoría por vendedor. Es resumen local del registro disponible, no consumo/estado SSH en vivo; faltan búsqueda, filtros, renovaciones y revisión de permisos/interfaz completa.
- [ ] Avisos/notificaciones para cambios importantes, pedidos y vencimientos.

## Etapa 4 — operación comercial

- [ ] Completar ventas y renovaciones según el flujo de cuentas/planes, sin gestionar cobros.
- [x] Integración de pasarela de pago y estados de pago fuera del alcance por decisión de Daniel; no implementar cobros, conciliación ni webhooks de pago.
- [x] Retirar el estado/botón/bloqueo de pago añadido durante el prototipo: los pedidos pendientes vuelven a permitir la creación/renovación administrativa.
- [x] Excluir del historial y los informes cualquier dato de cobro, pasarela o estado pagado/no pagado.
- [~] El seguimiento de pagado/no pagado queda fuera del panel. La copia funcional persiste Observaciones libres en cuentas, pruebas y revendedores; se añadieron ahora notas persistentes para solicitudes de compra y solicitudes de alta de revendedor, con autorización por dueño/asignación y prueba de permisos. Faltan revisión entidad por entidad para otros objetos, UX y validación en navegador. No se derivan estados de pago. La preview pública sigue siendo estática y sus notas son solo de muestra.
- [ ] Cupones y reglas de validación; precios por moneda y registro de moneda/tipo de cambio sin alterar el histórico.
- [ ] Historial de solicitudes/altas/renovaciones filtrable por fecha, plan, cliente y revendedor; excluir ingresos, pasarelas y estados de pago.
- [ ] Enlaces públicos de venta/renovación/prueba y comportamiento de cooldown configurable.
- [ ] Entrega segura de credenciales al crear/renovar una cuenta por decisión del operador; el panel no verifica ni bloquea por pago.

## Etapa 5 — integraciones del panel (sin API de comunicación con VPS)

- La API/conector que sincroniza o administra las VPS queda **diferida para después de completar, probar y aceptar el panel al 100%**, por decisión de Daniel. No empezar integración ni despliegue hacia VPS antes de esa aprobación.
- La documentación de API que trae el ZIP es evidencia del frontend original; no se copia como backend ni como integración operativa.
- [ ] Completar integraciones de correo y bots requeridas con credenciales cifradas, permisos mínimos y sandbox.
- [ ] Backups automáticos/manuales con cifrado, retención y restauración probada.
- [ ] Logs de auditoría consultables y protegidos frente a cambios/eliminación accidental.

## Etapa posterior al panel completo — API de VPS (bloqueada hasta aceptación)

- [ ] Solo tras aceptación explícita de paridad funcional del panel: diseñar API autenticada y versionada para comunicación con VPS, permisos mínimos, rotación/revocación de credenciales, límites, registros y modo de prueba.
- [ ] Documentar contrato OpenAPI/colección Postman y probar primero contra servidores desechables; no conectar VPS existentes sin autorización específica.
- [ ] Sin endpoints, estados, pasarelas ni conciliación de pagos.

## Etapa 6 — calidad, seguridad y entrega

- [ ] Pruebas unitarias, integración, permisos/aislamiento y flujos completos; no depender solo de las 3 pruebas del upstream.
- [ ] Pruebas de interfaz y API en entorno local con datos sintéticos.
- [ ] Prueba de instalación/restauración en una máquina desechable, sin importar una VPS de trabajo.
- [ ] Revisión de dependencias y licencias, análisis de secretos, backups, límites, CSRF, sesiones, cifrado y errores.
- [ ] Manual en español para alta, renovación, demo, soporte, backup, restauración y recuperación ante fallos.
- [ ] Criterios de aceptación firmados con pruebas de cada módulo y una demo completa verificable.
- [ ] Recién al terminar las etapas anteriores: plan de instalación y migración con backup, rollback, ventana de mantenimiento y aprobación previa. La instalación real es una etapa separada y final.

## Estado comprobado a la fecha

- Repositorio separado creado; código base Rahban y documentación de upstream conservados.
- Traducción inicial de navegación, dashboard, formularios, descargas, entrega de credenciales, solicitudes de venta y registro de actividad; aún quedan pantallas, avisos dinámicos y mensajes del bot.
- Se quitaron los planes de muestra en toman del alta nueva para no mostrar precios/moneda ajenos como si fueran configurados para Argentina; las configuraciones explícitas se conservan.
- Se corrigió el cierre de conexiones SQLite en sus bloques de contexto, evitando acumular handles abiertos.
- Hay funcionalidades SSH, revendedores, planes, bot de Telegram, auditoría y backup en la base.
- Veintidós pruebas pasan con `ResourceWarning` tratado como error: incluyen renderizado/filtros, aislamiento, administrador único/migración, alta/baja/reactivación de paneles, Observaciones, edición de cuentas, resumen local de vendedores y CRUD/aislamiento/uso de categorías locales. La creación del usuario Unix se simula: no se ejecutó `useradd`, no hubo servidor SSH real, integración ni despliegue.
- Formulario funcional de cuenta/prueba y edición traducido al español; se añadió prueba de guardar, reabrir y escapar Observaciones ante HTML.
- [x] Recuperar/generar el instalador autónomo desde el estado actual: `python3 build_installer.py` empaqueta `panel.py`, Dockerfile, sshd_config y Compose, compara los bytes incluidos y valida sintaxis Bash. Generado y comprobado localmente; no equivale a revisión de seguridad completa ni a instalar.
- [x] Workflow efímero de smoke con Docker Compose ejecutado con éxito en GitHub Actions: validó salud, login admin, alta temporal, autenticación SSH/password, SOCKS5 y TCP-forwarding roundtrip; runner retiró contenedores/redes y directorio efímero. Run: https://github.com/florenciaamor36-ship-it/tienda-ssh-panel-replacement/actions/runs/48162203280.
- [x] Workflow ampliado completado con éxito en runner efímero: tests locales + Compose + cuenta SSH temporal + password auth + SOCKS5/TCP roundtrip + instalador standalone + rollback, usando puerto de clientes 22222. Run: https://github.com/florenciaamor36-ship-it/tienda-ssh-panel-replacement/actions/runs/48177819824. El SSH del runner no se movió; probar el escenario puerto 22 requiere VM desechable y consola de recuperación.
- [ ] Revisión de seguridad y validación de instalador con VPS nueva desechable, firewall y consola de recuperación confirmados; no usar servidores activos.
- No hay pasarela de pagos integrada y no se debe incluir un estado, botón ni bloqueo por pagado/no pagado. El control queda en manos de la usuaria, fuera del panel, con anotaciones libres en Observaciones. Los pedidos pendientes permiten el flujo normal de creación/renovación; pruebas verifican que no hay confirmación de pago requerida.
- No se implementaron todavía los módulos que faltan, no se desplegó y no hay cuentas reales migradas.
