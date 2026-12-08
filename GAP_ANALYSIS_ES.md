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

## Regla de acceso multi-vendedor confirmada por la usuaria

- Debe existir una sola cuenta administradora.
- Cada vendedor entra a su propio panel con usuario y contraseña; los datos/usuarios de sus clientes no se mezclan ni se muestran a otros vendedores.
- Solo la administradora crea y da de baja paneles de vendedores. Los vendedores nunca pueden crear subrevendedores, ni siquiera enviando solicitudes HTTP directas o manipulando formularios.
- La administradora puede abrir la vista de cada vendedor y gestionar sus cuentas. La base se migra a vendedores como hijos directos de la administradora, no a una jerarquía creada por vendedores.

## Orden propuesto de trabajo
1. Inventario técnico completo del proyecto base, dependencias y modelo de datos (sin ejecutar instalador).
2. Especificación de equivalencia funcional y decisiones sobre protocolos, ventas, monedas e integraciones.
3. Diseño de módulos y migraciones de datos; conservar la copia original intacta.
4. Implementación por bloques: español/roles; clientes y cuentas; pruebas y renovaciones; revendedores; pagos/ventas; notificaciones/API/CheckUser; backups y auditoría.
5. Pruebas aisladas automatizadas y de aceptación; después, despliegue solo en VPS de prueba nueva con autorización expresa.

## Comparación detallada con el paquete de interfaz original

Revisión: 2026-12-07. Fuente: `tienda-ssh-codigo-interfaz.zip` que entregó la usuaria. Se leyeron `LEEME.txt`, `inventario.txt` y los bundles legibles ya reformateados; **no se ejecutaron** ni se conectaron al panel. El paquete tiene componentes compilados de frontend, pero no backend, base de datos ni fuentes originales. Por eso sirve para identificar módulos, controles y flujos del cliente web, no para recuperar la lógica del servidor ni asegurar todos sus comportamientos de producción.

| Área del original | Evidencia en el paquete original | Preview publicada | Reemplazo funcional aislado (Rahban/Python) | Brecha / corrección necesaria |
|---|---|---|---|---|
| Dashboard | Módulo propio con conteos, cuentas vencidas/online, crecimiento, revendedores y navegación a altas/pruebas | Números ficticios; botones y tarjetas de referencia; no consulta datos | Tiene panel resumido, pero no replica métricas ni módulos del original | Definir KPIs reales compatibles con el modelo nuevo; etiquetar datos de muestra; conectar cada acción a flujos reales |
| Cuentas | Componente dedicado; tipos SSH/V2Ray/combinada/prueba, jerarquía/creador, categoría, online/offline, estado y filtros de vencimiento; acciones de editar/renovar/borrar | Tres filas inventadas, búsqueda/estado básicos; edición de notas y alta de prueba solo en memoria del navegador | Operaciones SSH implementadas para alta/edición, renovación/extensión, cuota, conexiones, ver configuración, reiniciar consumo, regenerar clave, desconectar y borrar; búsqueda local por usuario/nota/grupo | No hay paridad de tipos, campos, filtros jerárquicos ni estado online; probar cada acción persistente, permisos y errores. La página demo no debe confundirse con el panel funcional |
| Pruebas | El original tiene flujo administrativo de creación de prueba desde dashboard y un flujo público separado | Modal de muestra; genera datos ficticios, no persiste y no habla con servidores | Hay opción de prueba pública vía Telegram/planes; no equivale todavía a un formulario administrativo de demo con campos y límites del panel original | Implementar demo administrativa con duración, conexiones, vencimiento, límites y Observaciones persistentes; verificar expiración y abuso |
| Observaciones | El ZIP no demuestra un campo equivalente en todos los objetos; se solicitó añadirlo como texto libre, sin estado de pago | Visible en filas de muestra y en la prueba creada localmente; la edición se pierde al recargar | Campo `note` en formularios de cuenta y revendedor; todavía no está cubierto de forma integral en pruebas, clientes, solicitudes y demás entidades acordadas | Especificar entidad por entidad y persistir en servidor/base de datos; texto libre, sanitizado, permisos y pruebas de recarga. No derivar estado de pago |
| Servidores y categorías | Módulos separados; alta/edición/baja, estado/API, acciones de instalación/sincronización/métricas y operaciones por tipo de cuenta; categorías con alta/edición/baja | Pantallas estáticas con datos de muestra | No se acreditó paridad con la gestión de nodos/API del original | Implementar modelo y operaciones seguras, estados/reintentos y categorías; errores visibles y pruebas aisladas |
| Revendedores | Módulo dedicado con búsqueda/filtros, jerarquía, estado, crédito, vencimiento, actividad, edición y acciones; módulo aparte para planes | Pantallas de referencia sin operaciones | Hay jerarquía y límites básicos implementados, con filtros y aislamiento que requieren más pruebas | Comparar campos/acciones uno por uno, añadir vistas de clientes/uso y validar permisos y límites |
| CheckUser | Componente original de configuración, fuentes externas, estados de fuente, prueba de fuente, dispositivos y limpieza | No pasa de referencia visual | No se verificó módulo equivalente funcional | No afirmar paridad; especificar integraciones y probar con mocks/sandbox antes de conectar servicios |
| Anuncios, ventas, planes, cupones, métricas, API, ajustes y administración | El inventario contiene componentes independientes para esos módulos, además de automatizaciones, perfil y logs | Menú/pantallas ilustrativos, no flujos funcionales | Algunas piezas de planes, solicitudes Telegram, ajustes y auditoría existen; no son equivalentes a todos esos módulos | Inventario de formularios, filtros, permisos y acciones por componente; excluir pagos/cobros/pasarelas aunque figuren en el original |
| Interfaz móvil | Aplicación original SPA con componentes reutilizables, paginación y controles responsivos | HTML/CSS escrito aparte. Se corrigió una falla de ancho; eso no comprueba todos los formularios ni tamaños | La interfaz del reemplazo es propia y sigue parcialmente traducida; la base no es el frontend original | Pruebas por pantalla en móvil real/simulador y escritorio; no inferir paridad por reutilizar el CSS |

### Fallas y diferencias comprobables de la entrega anterior

1. Se presentó la preview como una actualización que ya incorporaba las funciones pedidas, pero eran dos interacciones locales de una maqueta; no persistían. Esto no cumplía el pedido de un reemplazo funcional.
2. Se reutilizaron estilos/logo y referencias de módulos, pero se reconstruyó el tablero en una sola página estática; no se reprodujeron los componentes compilados ni sus flujos. El paquete original no trae código de servidor y copiar sus bundles no habría creado un reemplazo seguro.
3. La preview mezcla elementos del dashboard con módulos de referencia y datos inventados. Algunas acciones están deshabilitadas o solo simulan resultados; no representa el estado de cuentas reales.
4. El campo Observaciones estaba limitado a filas ficticias de cuentas y pruebas; no se guarda en la base del candidato ni aparece en todos los formularios/objetos requeridos.
5. La tabla de cuentas fallaba en móvil al recortarse horizontalmente. El ajuste posterior presenta las celdas en tarjetas, pero solo es una corrección visual y no demuestra comportamiento de panel real.
6. Se enviaron varios enlaces/versiones que no mostraron los cambios a la usuaria. En adelante, no anunciar actualización publicada sin verificar el commit servido y abrir la ruta concreta después de desplegar.

### Orden de corrección derivado de la comparación

1. Separar con claridad **preview visual**, **reemplazo funcional** y **panel original**; no usar la preview como evidencia de funciones realizadas.
2. Convertir la matriz anterior en inventario de aceptación por pantalla/entidad: campos, filtros, botones, permisos, validaciones, estados y resultado persistente. Pagos siguen excluidos.
3. Priorizar el núcleo operativo acordado: cuenta SSH, prueba administrativa, renovación y Observaciones persistentes. Validar altas/ediciones al recargar, aislamiento por usuario y errores; no tocar VPS existentes.
4. Continuar servidor/categorías, revendedores y compatibilidades CheckUser/protocolos según alcance confirmado; completar módulos restantes y traducción.
5. Antes de presentar cada avance, correr pruebas automatizadas y flujo de navegador en escritorio y móvil; reportar qué está real y qué sigue simulado. Instalación permanece como fase final con aprobación expresa.

## Estado real
La comparación confirma que la preview publicada **no es** una reproducción funcional del original y el candidato Rahban **no tiene todavía paridad completa**. El ZIP solo acredita componentes de interfaz compilados, no lógica backend. El panel TIENDA SSH original y sus VPS no se modificaron. No se ha instalado el reemplazo ni se probaron conexiones SSH reales.
