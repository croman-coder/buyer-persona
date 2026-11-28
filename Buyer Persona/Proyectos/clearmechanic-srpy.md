---
estado: activo
firma: f1c896e8e7df401bb2da2d593cae04160be34eac24e3fc52ed8ae072a9e3ad33
git_rama: plan2-integraciones
git_remoto: git@github-croman:croman-coder/taller-srpy.git
git_sin_subir: 0
git_ultimo_commit: '2026-11-13 ffb43a0 docs(plan2): el plan 2 está en producción desde
  el 13/11/2026, todo apagado'
hijos: []
nombre: CLEARMECHANIC SRPY
resumen: Inspección digital de vehículos para la posventa (equivalente propio de ClearMechanic)
resumen_pendiente: true
ruta: /home/croman/Escritorio/CLEARMECHANIC SRPY
slug: clearmechanic-srpy
stack:
- git
- node
tipo: proyecto
ultima_actividad: '2026-11-13'
---

<!-- hermes:inicio -->
## Estado

| Campo | Valor |
| --- | --- |
| Estado | activo |
| Última actividad | 2026-11-13 |
| Stack | git, node |
| Rama | plan2-integraciones |
| Último commit | 2026-11-13 ffb43a0 docs(plan2): el plan 2 está en producción desde el 13/11/2026, todo apagado |
| Sin subir | 0 |
| Ruta | `/home/croman/Escritorio/CLEARMECHANIC SRPY` |
<!-- hermes:fin -->

## Qué es

**Taller Santa Rosa**: app propia de posventa con las funciones de inspección digital de ClearMechanic. El técnico inspecciona el vehículo desde el celular (semáforo, mediciones con color sugerido, fotos y video), el asesor presupuesta cada punto amarillo o rojo, y el cliente recibe un link por WhatsApp para aprobar o rechazar ítem por ítem. Lo pidió Choco el 21/10/2026; en las pantallas del cliente la marca es Santa Rosa, no ClearMechanic.

> **Uso interno:** en los casos de éxito de ClearMechanic figura un grupo multimarca de Asunción (competencia) que ya lo usa. Detalle en `docs/investigacion-clearmechanic.md` del proyecto. No va en material público.

**Estado al 21/10/2026: EN PRODUCCIÓN en https://taller.santarosa.lat** (commit `5717f9e`, repo privado `croman-coder/taller-srpy`, rama `main`).
- Coolify: app `taller-srpy` (uuid `jxc7nfckjh1kf4ubxwakqbwv`), Nixpacks, **sin autodeploy** (redeploy a mano por la API). Base `taller` en `srpy-postgres` con las migraciones `0000` y `0001_paridad` (aplicadas a mano, con respaldo y ensayo). Túnel `compras-srpy186`. Detalle: `docs/deploy-coolify.md`.
- Administrador `marketing@santarosa.com.py` (Choco ya cambió la clave inicial). Respaldo diario 02:30 + alerta ntfy; restauración de ensayo hecha.
- **Paridad con ClearMechanic, plan 1, en producción:** agenda de citas (con atrasadas y «Llegó» → orden), planeador en vivo, cronómetro por trabajo, paquetes de precio fijo, opinión del cliente (NPS) y próxima visita con recordatorios. Revisión final hecha (0 críticos; los 3 importantes arreglados).
- **Pruebas:** 472 de lógica; humo 74/74 en producción; e2e en Chrome (local 23/23 los módulos nuevos; producción: la orden completa con video de 11 MB); seguridad dinámica (113 comprobaciones, sin críticos ni altos; el hallazgo medio, byte NUL → 500, arreglado); estrés (15 usuarios p95 111 ms; arreglados: dos pools → uno, topes de intentos atómicos, Seguimiento con tope). Resultados en `docs/qa-*-resultados.md`.
- **Datos de demostración en producción** (cliente Carlos Román, 0993 347 658): 6 órdenes en cada etapa marcadas `DEMO`, 3 citas «DEMO ·» y 3 paquetes. Se sacan con `npx tsx scripts/demo-taller.ts --borrar` dentro del contenedor. Queda también la orden de prueba OT-000001 «PRUEBA E2E».
- **Falta:** e2e de los módulos nuevos contra producción (lo corre Choco con su clave: `docs/deploy-coolify.md`), cargar talleres y usuarios reales, copia externa del respaldo, y la paridad plan 2 (YCloud, Pagopar, Bitrix, auto prospección, API y factura electrónica: necesitan credenciales) y plan 3 (escáner de chapa, sin conexión).
- Decidido: el asesor ve las órdenes de todos los talleres.

## Mejoras v2: EN PRODUCCIÓN desde el 22/10/2026 (`80c81f6`)

Ya en `main` y desplegadas (migración `0002` aplicada a mano con respaldo `pre-0002.dump`; humo 75/75). **La IA y el aviso por ntfy están apagados** hasta cargar `ANTHROPIC_API_KEY` y `NTFY_TOPIC` en Coolify; faltan también los planes base y el enlace de reseñas de cada taller (Configuración). Elegidas de la investigación `docs/investigacion-funciones-2026-10-22.md` (puntos 3, 4, 5, 6, 7, 8 y 10). Detalle en `docs/producto.md` y `docs/deploy-coolify.md` de la rama.

| Mejora | Qué hace |
| --- | --- |
| Evidencia más clara | Foto marcada (círculo, flecha, trazo), nota de voz interna, sello de fecha y fotos del «después» que el cliente ve como «Así quedó» |
| Link como «taller en línea» | 6 etapas, «Tengo una duda» por WhatsApp, contador de vistas y alerta «no abrió» a los 45 min |
| Opinión → reseña | 9-10 ve «Dejá tu reseña en Google» (solo enlaces de Google, uno por taller); 0-6 avisa por ntfy y alerta «llamalo» 48 h |
| Reportes | Calidad por técnico, por marca, dónde se demora una orden y resumen de hoy para WhatsApp |
| Mejorar con IA | Claude (Haiku 5.5) reescribe la nota y la recomendación para el cliente; el asesor revisa y guarda; sin datos del cliente; 20 usos por hora y persona |
| Recepción y entrega formales | Inventario, firma del cliente, control de calidad obligatorio para «lista» y hoja imprimible/PDF |
| Plan de mantenimiento por marca | Qué toca por km o meses (±1.000 km de un múltiplo), se suma al presupuesto con el paquete; «La vez anterior» en las mediciones |

- **Verificación:** 609 pruebas, recorrido en Chrome real 62/62 (repetible, con micrófono falso y un Claude de mentira), semilla y demo probadas en una base nueva, y **dos revisores independientes** (correctitud/migración y seguridad): sin críticos; 1 alto, 5 medios y varios bajos, todos arreglados.
- **Cómo se desplegó (referencia):** migración `0002_mejoras.sql` a mano (respaldo `pre-0002.dump`, ensayo con ROLLBACK, COMMIT; solo agrega); variables opcionales `ANTHROPIC_API_KEY` (mejor una clave propia con límite de gasto) y `NTFY_TOPIC` (topic propio de 24+ caracteres); después, «Cargar los planes base» y el enlace de reseñas de cada taller en Configuración. Los planes base son genéricos: ajustarlos con el manual de cada marca.
- **Para tener en cuenta:** el control de calidad pasa a ser obligatorio (las órdenes que ya estén «en trabajo» tendrán que registrarlo); no volver a `main` una vez cargadas notas de voz; Google desaconseja pedir reseñas solo a quien puntúa alto (lo que se eligió: riesgo a vigilar). La versión de producción de hoy tiene un defecto que esta rama arregla (el planeador «en vivo» no se actualiza y la foto de recepción no aparece hasta recargar).

## Planificación y aspecto del panel: EN PRODUCCIÓN desde el 02/11/2026 (`799c810`)

La brecha grande contra ClearMechanic (su planeador es de bloques por técnico y puesto) y un pedido de Choco del mismo día (adaptar el selector de aspecto que cargó en la Agencia IA). Migraciones `0005` y `0006` aplicadas a mano, juntas y antes del código: respaldo `pre-0005.dump`, ensayo con `ROLLBACK`, `COMMIT` con `lock_timeout` de 3 s (24 tablas; los 3 usuarios quedaron en Clásico).

- **Planificación** (`/planeador/planificacion`, pestaña nueva junto a «En vivo»): un carril por técnico o por puesto con las horas del día; bloques de una orden o libres, que se crean desde «Planificar» o el «+» de la columna, se mueven y estiran arrastrando (pasos de 15 min, también entre columnas) y se editan en una hoja. Reglas del servidor: sin superposición de técnico ni de puesto, dentro del horario del taller, sin técnicos ausentes, desde hoy hasta 120 días, y todo serializado con un bloqueo de Postgres. Configuración (admin y jefe de taller): **Puestos**, **Horario del taller** y **Ausencias**. Panel «Sin planificar» (con la duración sugerida del paquete), panel **«Fuera del tablero»** para lo que no se puede dibujar (técnico o puesto inactivo, día cerrado, fuera de horario), **«Tu día»** para el técnico en el celular. Una orden cerrada libera su tiempo. La enfermedad no se nombra fuera de Configuración («Sin detalle»).
- **Aspecto Clásico/Limpio** por usuario (menú de la cuenta, `usuarios.aspecto`): Limpio es blanco plano con borde fino sobre gris neutro, menú lateral como tarjeta, violeta en lo elegido y el primer resumen en negro. Todo cuelga de `[data-aspecto='limpio']`; todos arrancan en Clásico y nadie ve un cambio hasta que lo elige. «Cristal» de la Agencia IA no se trajo.
- **Pruebas:** 775, Chrome 50/50 (planificación) y 38/38 (aspectos), seguridad 174 sin fallas (sección 13 nueva) y humo 83/83 en producción; dos revisiones independientes (seguridad y correctitud) sin críticos, con arreglos. Quedó sin verificar en producción lo que pide sesión: lo abre Choco con su cuenta.
- **Menores conocidos:** dos arrastres seguidos pueden parpadear un instante; un bloque de 15 minutos se dibuja 6 px más alto; si dos personas cambian el mismo dato a la vez gana la última.
- Docs del repo: `docs/producto.md` (secciones «Planificación» y «Aspecto del panel»), `docs/deploy-coolify.md`, `docs/diseno.md` y el diseño `docs/superpowers/specs/2026-11-02-planificacion-design.md`.

## Menú con «Administración»: EN PRODUCCIÓN desde el 02/11/2026 (`ec8d0e6`)

Pedido de Choco: la Bitácora a la vista no le gustaba. **Usuarios y Bitácora** (solo admin) salen de la cápsula y de la barra lateral y van al grupo **«Administración»** del menú de la cuenta (avatar), con ícono, en escritorio y en celular; el enlace de la pantalla actual queda marcado. La cápsula queda con Órdenes, Agenda, Planeador, Seguimiento, Reportes y Configuración (igual para admin y jefe de taller). Solo código, sin migración; 780 pruebas, Chrome 18/18. **Aclaración de paridad:** la Bitácora no es un menú de ClearMechanic (la investigación con REA solo vio registros de actividad chicos por vehículo y por nota de cita, y solo desde la página pública de ingreso: su menú real, tras iniciar sesión, no se vio); viene de la base de Selección SRPY y sirve para auditar quién hizo qué. Decisión que quedó abierta: si Configuración también va a «Administración» (hoy queda a la vista porque el jefe de taller la usa).

## Segunda pasada de diseño: EN PRODUCCIÓN desde el 04/11/2026 (`82c7e22`)

Configuración pasó de una página de más de 6.000 px a **cinco secciones** (Talleres, Planificación, Paquetes, Mantenimiento, Plantillas; `?seccion=`, con la fila de pastillas del Planeador; cada sección consulta solo lo suyo). La **ficha de la orden** quedó más corta: «Entrega y llave» es un resumen con «Editar entrega y llave», «Notas del vehículo» muestra las notas y un botón «Agregar nota», y la Recepción no repite el tipo, la llave y la entrega. En el Planeador, «Atención» pasó de cuatro barras rosadas a una lista con el ícono rojo. Sin migración; 784 pruebas, Chrome 60/60, 50/50, 40/40 y 20/20. **Falta:** cargar los datos de los técnicos de prueba (siguen sin crearse en producción). **`DESIGN.md` y `DESIGN.json` ya existen** (04/11/2026, `a812ca9`): contrato visual en formato Stitch con el norte «El mostrador de confianza»; una prueba ata sus colores al código.

## Velocidad de navegación y primer repaso de diseño: EN PRODUCCIÓN desde el 02/11/2026 (`95bd245`)

Choco: «está lento al pasar a cada cosa» y «afiná cada detalle de diseño». **Causa de la lentitud (medida):** cada clic de menú tardaba ~310 ms con el servidor respondiendo en 20 ms; eran los esqueletos de carga (`loading.tsx`): React retiene 300 ms el contenido que llega mientras hay un esqueleto a la vista. Se quitaron: ahora 50-117 ms. El feedback de un toque es `EnlacePendiente` (`useLinkStatus`): una barrita bajo el enlace que aparece solo si la navegación pasa de 150 ms. **Diseño** (Impeccable, registro producto; `PRODUCT.md` nuevo con personalidad ágil, seria, cálida y ordenada, referencia las apps de taller, evitar ERP viejo y recargado): el técnico sin barra flotante (un solo destino), «Tu día» en dos columnas, datos de la orden que no se parten, el «en vivo» del Planeador junto a las pestañas, tarjetas de Órdenes blancas con color solo en el ícono, cifras destacadas de Reportes en un solo tono, un cero no pinta en el informe del cliente. **Falta la segunda pasada:** ficha de la orden (muy densa), Agenda, Configuración, Usuarios, el panel «Atención» (cuatro barras rojas iguales) y generar `DESIGN.md` (`/impeccable document`).

## Demo completa cargada en producción (02/11/2026)

Pedido de Choco: un ejemplo de cada cosa para recorrer el flujo completo. `scripts/demo-taller.ts --completo` (idempotente; respaldo `pre-demo2.dump`) cargó encima de la demo básica: 11 órdenes (garantía «Torre 3», aseguradora «Torre 5», interna «Llavero 2», una con hora prometida atrasada, un cambio de dueño con historial —Kardian DEM105 a «Marta Duarte (demo)», teléfono ficticio—, una venta recuperada —Oroch DEM209— y los 4 motivos de **Seguimiento → Para llamar hoy**: opinión baja, informe sin respuesta, rechazado de hace 20 días, service de la semana), una nota del vehículo con foto (Duster DEM102), 3 puestos, horario lunes a sábado 7:00–18:00, duración de los 3 paquetes y 5 bloques planificados (03 y 04/11). Se prueba antes en una copia restaurada del respaldo; se saca con `--borrar`. **Falta lo que necesita técnicos:** columnas por técnico en el tablero, ausencias y «Tu día»: Choco crea 1 o 2 técnicos desde Usuarios y se vuelve a correr `--completo`. Tampoco hay ejemplo de reseña de Google (falta el enlace real del taller), nota de voz ni «mejorar con IA» (sin clave).

## Tanda corta: EN PRODUCCIÓN desde el 02/11/2026 (`66e4ca8`)

Cinco brechas chicas que el mapa contra ClearMechanic (hecho con REA) marcó como independientes de todo. Migración `0004` (solo agrega) aplicada a mano: respaldo `pre-0004.dump`, ensayo con `ROLLBACK`, `COMMIT` (20 tablas; las 7 órdenes existentes quedaron como «cliente»).

| Qué | Resultado |
| --- | --- |
| Hora de entrega prometida | Se carga al abrir la orden (día y hora de Asunción) y se corrige desde la ficha. Pasada la hora sin entregar: alerta en el planeador y «Entrega atrasada» en la ficha y la lista |
| Llave o torre | Dónde quedó el vehículo o su llave: en la ficha, la lista, el planeador, «Mis órdenes» del técnico y la hoja de imprimir; se busca desde Órdenes |
| Tipo de orden | Cliente, garantía, aseguradora o interna: filtro en Órdenes y Reportes (todas las cifras lo respetan), tabla «Por tipo de orden» y columnas nuevas **al final** del Excel. La interna (un vehículo de la empresa) no entra en los llamados de Seguimiento |
| Descargar todo (.zip) | Informe HTML, fotos y videos con nombre descriptivo y firmas; solo gestión; sin las notas de voz del técnico (internas). Escritor de ZIP propio, en streaming, con tope de 3 descargas a la vez |
| Notas del vehículo | Con fotos o PDF de adjunto (validados por sus bytes); quedan con el vehículo aunque cambie de dueño; al buscar la chapa en «Nueva orden» un aviso dice cuántas hay |

- **Verificación:** 724 pruebas (71 nuevas, entre ellas la migración sobre una base con órdenes); Chrome 59/59; seguridad 157 sin fallas (sección 12 nueva); humo 83/83 en producción, contenedor sano y 0 errores en el log. Dos revisiones independientes (seguridad y correctitud), sin críticos; se corrigió todo (cupo del zip que se perdía con un HEAD o un corte, nota duplicada por reintento, internas que seguían en Seguimiento, saltos de línea, tope de 90 días, columnas del Excel, entre otros).
- **Sin verificar en producción:** abrir una orden con una cuenta de gestión (ver «Entrega y llave» y «Notas del vehículo») y bajar su zip. Lo hace Choco con su cuenta.
- **Queda como mejora aparte:** validar el origen del pedido (`Sec-Fetch-Site`) también en la subida de fotos de las órdenes.

## Retención: EN PRODUCCIÓN desde el 02/11/2026 (`0e76ac1`)

Lo que faltaba aparte de YCloud y no depende de nadie. Migración `0003` (solo agrega la tabla `contactos`) aplicada a mano: respaldo `pre-0003.dump`, ensayo con `ROLLBACK`, `COMMIT`.

| Qué | Resultado |
| --- | --- |
| Cambio de dueño | La casilla «Cambió de dueño» al abrir una orden o agendar: el vehículo pasa al cliente nuevo con todo su historial; las órdenes anteriores quedan con el dueño anterior y la bitácora lo dice |
| Bandeja «Para llamar hoy» | Arriba de Seguimiento, por prioridad: opiniones bajas, informes sin respuesta, services vencidos, trabajos rechazados de 15 a 45 días y services de la semana. Llamar, WhatsApp con la firma Santa Rosa, Agendar y «Anotar llamado» (agendó, no atendió, volver a llamar, no le interesa, resuelto). «No atendió» vuelve al día siguiente y «volver a llamar», a los 3 días. Hasta 50 casos por motivo |
| Venta recuperada | En Reportes: lo rechazado que el mismo vehículo aprobó después, los llamados y cuántos terminaron en cita |

- **Verificación:** 653 pruebas; Chrome 30/30 (tres veces), paridad 23, mejoras 68, e2e 26, seguridad 127 sin fallas; humo 75/75 en producción, contenedor sano y 0 errores en el log. Una revisión independiente encontró 2 errores reales y 5 menores: corregidos, cada uno con su prueba (se descartó uno que era del revisor).
- **Sin verificar en producción:** abrir Seguimiento y Reportes con una cuenta de gestión (no se usan claves de producción desde las sesiones). Lo hace Choco con su cuenta.
- **ClearMechanic visto con REA (02/11/2026):** análisis estático de la página pública de ingreso de su tablero (sin sesión ni llamadas a su API). Su planeador es de planificación por bloques por técnico y puesto; faltaban en el nuestro hora prometida de entrega, llave/torre, tipo de orden y zip de la orden (hechos en la tanda corta) y siguen faltando la firma del técnico, varios contactos por vehículo y campañas por archivo de VIN. Detalle y lista de rutas: `docs/investigacion-rea-clearmechanic-2026-11-02.md` del repo. Falta mirar su app móvil (haría falta un APK) y el tablero, que quedó para después.

## Solidez: EN PRODUCCIÓN desde el 22/10/2026 (`44d4f36`)

Pedido de Choco: «que sea sólida y que funcione realmente bien». Sin migración.

| Qué | Resultado |
| --- | --- |
| Esperas en la base | Topes por conexión (bloqueo 5 s, consulta 20 s) y «probá de nuevo» en vez de un 500. Con una orden bloqueada 8 s y 30 subidas: 30/30 bien (antes 1/30) |
| Subidas | Tope de 240 MB en vuelo; el celular reintenta solo ante «ocupado» o corte de señal, sin duplicar la foto. El estrés G4 (10 videos de 50 MB a una orden), abierto desde la paridad, ahora pasa |
| Datos | Una chapa = un vehículo (no se parte el historial). Puntos manuales sin posición repetida |
| Velocidad | Fotos y videos en caché del navegador (304 verificado en producción) |
| Agenda y galerías | Se actualizan siempre después de guardar (se encontró y sacó un `router.refresh()` que a veces dejaba la cita sin mostrar) |
| Vigilancia | Aviso de caída por ntfy cada 5 min (`~/bin/taller-salud-alerta.sh`) y health check de Coolify en `/api/salud` (`healthy`) |

- **Verificación:** 630 pruebas; recorridos en Chrome 52/52 (2 en paralelo), 23/23 y 68/68 (con la subida resistente); seguridad 127 sin fallas; estrés sin ✗.
- **Pendiente (de Choco):** la copia externa del respaldo (`respaldo-externo.sh` del servidor espera las credenciales del bucket R2/B2).

## Fase 1 (hecha)

| Pieza | Qué hace |
| --- | --- |
| Órdenes | Tarjetas por estado y búsqueda por chapa, teléfono, cliente u `OT-000123` |
| Recepción | La chapa trae el vehículo y el cliente si ya vinieron; km, combustible, motivo y fotos de ingreso |
| Inspección | Plantilla multipunto de 7 secciones y 37 puntos, con umbrales (cubierta 3 y 1,6 mm; pastillas 4 y 2 mm; batería 12,4 y 12,0 V; humedad del líquido de frenos 2 y 3%) y comentarios precargados. No se termina con puntos sin revisar ni con amarillos o rojos sin foto |
| Presupuesto | Repuestos y mano de obra en guaraníes, IVA incluido. Un amarillo sin precio queda «a observar» |
| Link del cliente | Link corto `taller.santarosa.lat/i/<12 letras y números>` (desde el 22/10/2026; los largos de antes siguen valiendo hasta que vencen) con vista previa de Santa Rosa en WhatsApp; vence a los 30 días. Se manda por `wa.me` desde el WhatsApp del asesor, sin API. La apertura se registra desde el navegador, así la vista previa de WhatsApp no cuenta |
| Seguimiento | Links sin respuesta y trabajos rechazados, con WhatsApp para volver a ofrecer |
| Reportes | Presupuestado contra aprobado, tasa de aprobación, venta adicional por orden y mediana de respuesta, por asesor, técnico y taller; exportación a Excel |
| Roles | admin, jefe de taller, asesor y técnico (el técnico solo toca sus órdenes) |

## Reunión con Valentina (04/11/2026)

Reunión de 56 minutos sobre el Taller (audio transcrito en local). Lista completa de pedidos y su estado: `docs/reunion-valentina-2026-11-04.md` del repo. En producción desde el 04/11/2026 (`9008abb`, solo textos): «Pronto» pasó a «Recomendado» (con la frase de qué hacer en el informe del cliente), «Marcar» a «Señalar», «Ofrecido» a «Presupuestado» y las firmas a «al dejar su vehículo en el taller» y «al retirar su vehículo». Ese mismo día salieron también el tipo de orden **Cortesía** (cliente sin cobro; migración `0007`) y la **lista de puestos** al agregar uno (`99b0a12`). También en producción ese día (`7fa4df5`): el buscador de Órdenes por VIN, marca y modelo, las hojas con formulario que no se cierran con un toque afuera y el manual corto (`docs/manual-corto-taller.md` del repo). Pendientes de esa reunión: reportes con más filtros y con el costo de la cortesía, historial con la conversación de WhatsApp, importar precios, vencimiento de fotos y video, y la escala del NPS (confirmar con Calidad). Demo con Valentina el 05/11/2026.

## Interfaz y seguridad (05/11/2026)

En producción (`6d2259c` y `c405daf`, sin migración). Revisión de diseño independiente: 26/40, «genérico» porque el vehículo y la chapa no tenían identidad. Salió el componente **Placa** (Órdenes, ficha, inspección y Mis órdenes), el «qué sigue» en todos los estados de la ficha, «Cancelar orden» aparte, marcar «Bien» de un toque en el celular del técnico y el link del cliente más claro. Revisión de seguridad con la herramienta de Seguridad SRPY: queda **en verde**: 0 fallas, un aviso de CSP y las dependencias (zod y postcss) con riesgo aceptado por Croman hasta el 31/12/2026, fecha en que hay que haber subido Zod a la 4 y Next a la 16; la redirección de http a https y el `.gitignore` quedaron corregidos. Segundo lote de interfaz (Reportes con tres cifras y cuatro grupos, alertas del Planeador por urgencia con «Ver N más») en producción (`872cc72`). Detalle: `docs/seguridad-revision-2026-11-05.md` del repo y el informe del 05/11 en `Seguridad/Revisiones/`.

## Aspecto «Vidrio» y manual en PDF (05/11/2026)

En producción (`9d0567b`, migración `0008`). Pedido de Croman: el estilo de vidrio de la Agencia IA en todo el panel, con buen contraste. Se agregó como **tercer aspecto** (junto a Clásico y Limpio) que cada persona elige en el menú de su cuenta («Aspecto» → «Vidrio»): malla de color de fondo, tarjetas de vidrio al 70 %, cabecera pegajosa y menú lateral con desenfoque, menús casi opacos, y salidas sin transparencia para quien las pide. El contraste se mide contra cada mancha de la malla (`tests/app/aspecto-vidrio.test.ts`). También: el Planeador sin técnicos reparte las órdenes a lo ancho, y el manual corto salió en PDF con capturas señaladas (`docs/manual-corto-taller.pdf` del repo).

## Después (fase 2 y siguientes)

1. Envío por la API de YCloud y aviso al asesor cuando el cliente responde.
2. ~~Citas y planeador del taller~~ (citas y planeador en vivo en el plan 1; planificación por bloques el 02/11/2026).
3. Cronómetro por trabajo.
4. Encuesta al entregar (conectar con [[Calidad NPS]]) y recordatorio automático de lo rechazado.
5. Integración con Bitrix (cliente y oportunidad de posventa).
6. Trabajo sin conexión en la inspección.

## Técnico

Stack y base de Selección SRPY: Next.js 16 (15 hasta el 06/11/2026), Drizzle, PostgreSQL y el diseño de la Agencia IA. Las fotos y los videos van en la base (bytea), comprimidos en el celular y servidos con Range. Para desarrollo: base local en el puerto 5435 (`taller_dev` / `taller_test`), dev server en el 3020 y `npm run muestra` para cargar 12 órdenes de muestra. Guías: `README.md`, `docs/producto.md` y `docs/deploy-coolify.md`.

## CSP con nonce y segunda parte de la reunión con Valentina (05/11/2026)

**CSP:** en producción (`7d6c75e`, sin migración). La CSP la arma el middleware con un nonce por petición; `script-src` ya no lleva `'unsafe-inline'`. Verificado en producción (nonce distinto en cada petición, `/login` y el link del cliente sin violaciones, humo 83/83) y la herramienta de seguridad da 0 fallas y 0 avisos. Reversión: `git revert 7d6c75e` y redeploy.

**Reunión 05/11 (audio de 13 min):** `docs/reunion-valentina-2026-11-05.md` del repo. Pedidos sin aplicar: la lista del técnico se queda fija al subir foto o video, link también por SMS y correo, «Cortesía» pasa a «Servicio sin cobro», responsable de aprobación para órdenes internas, sacar «lo que todavía se puede vender» de Seguimiento, y decidir si llave o torre aplica. Pendiente de Croman: crear 2 técnicos en producción.

**Aplicado el mismo día (`b5f8432`, sin migración):** «Cortesía» pasó a «Servicio sin cobro» (solo la etiqueta), Seguimiento ya no habla de vender, el manual explica la Bitácora y la inspección del técnico recuerda el punto abierto si el celular recarga la página al volver de la cámara (en un Chrome emulado la subida no mueve la lista; falta verlo en un celular real). Siguen pendientes: link por SMS y correo, responsable de aprobación de órdenes internas y llave o torre.

**Después (`a145bb4`, sin migración):** aprobación interna para las órdenes de tipo Interna (sin «Enviar al cliente»; «Aprobar» / «Rechazar» punto por punto, con constancia en la bitácora, y «Pasar a trabajo» con confirmación) y el Planeador ya no avisa «nadie arrancó el cronómetro». Siguen abiertos: SMS y correo para el link, un responsable de aprobación fijo y llave o torre.

**Nombre (05/11/2026):** la aplicación se llama **SR360**, definido por Croman. La dirección sigue siendo `taller.santarosa.lat` y el informe del cliente sigue diciendo «Santa Rosa».

**En producción (`fd90228`, migración `0009`):** nombre SR360, ingreso con movimiento, «Resumen de hoy» con cifras y link para elegir la contraseña (72 h, un uso, se anula con reseteo, cambio de rol o desactivación). Falta elegir la casilla y cargar `SMTP_*` en Coolify para mandarlo por correo; hasta entonces, «Generar link» para WhatsApp.

**Correo activo (`5aa1dc8`):** «Enviar por correo» sale de `bitrix@santarosa.com.py` por `smtp.gmail.com` (misma clave de aplicación que PDI). Correo nuevo de acceso (logo, botón, pasos, modo oscuro) y `scripts/enviar-invitacion.ts`. Vista previa enviada a croman@santarosa.com.py; falta el alta de rflorentin@santarosa.com.py (administrador) y mandarle el link.

## Reunión de revisión con Posventa (05/11/2026)

Documento: `docs/reunion-revision-posventa-2026-11-05.md` del repo (13 puntos). En producción (`d33b7b7`): cada tipo de orden dice si se cobra o no, y la pantalla **Ayuda** (menú de la cuenta) con el manual en PDF. Resumen de seguridad para la reunión con TI de Uruguay: `docs/seguridad-para-ti-uruguay.md`. Pendiente: chat asesor-cliente con registro, Uruguay (moneda, IVA, hora, teléfonos), avisos automáticos con «lo mínimo por defecto», quién aprueba los autos de la empresa, y si «Cliente» pasa a llamarse «Público». Próxima reunión: viernes 13/11/2026 (a confirmar). Accesos: Roberto Florentín (administrador) y Sebastián Bica, a cargo de Choco.

**Chat entre el cliente y el asesor (`56fcf26`, migración `0010`):** en producción el 05/11/2026. El cliente escribe desde su link, el asesor contesta desde la ficha y avisa por WhatsApp; Seguimiento lista lo que falta contestar; el técnico no lo ve. Revisión independiente previa (3 fallas corregidas: regex cuadrática, mensaje perdido de Seguimiento, fecha de la app). Falta el aviso automático al cliente (YCloud). Quedan: Uruguay (dos países), avisos con «lo mínimo por defecto», quién aprueba los autos de la empresa, y si «Cliente» pasa a «Público».

**Conversación en vivo (`cf4dcb9`, 06/11/2026, sin migración):** salió de la prueba de Croman en producción (el cliente no veía la respuesta ni en el celular). El link del cliente y la ficha se actualizan solos cada 5 s a la vista; «Responder y avisar por WhatsApp» guarda y abre WhatsApp con el link. Sin empujón (push): con el link cerrado depende de ese botón hasta los avisos de YCloud. Script `scripts/verificar-todo.sh` para verificar antes de publicar.

**Reportes con filtro por marca (`92c787e`, 06/11/2026):** pedido de Valentina del 04/11. Pendiente el filtro por «tipo de servicio» (no existe como dato). **Uruguay:** `docs/uruguay-alcance.md` con el alcance (moneda, IVA 22 %, hora, prefijo 598), dos formas de hacerlo y la recomendación (una instalación por país); hay que decidirlo con Sebastián Ricci y TI de Uruguay antes de construir nada.

**Next 16 y Zod 4 (`1974825`, 06/11/2026, sin migración):** sale el riesgo R05 que Croman había aceptado hasta el 31/12/2026. `npm audit` pasó de 5 vulnerabilidades (2 altas) a 2 moderadas de `uuid` dentro de `exceljs` (no alcanzables: solo usa `uuidv4()` sin búfer). `middleware.ts` pasó a `proxy.ts`; Zod 4 cambió `errorMap` por `{ error }`; ESLint usa la configuración plana de `eslint-config-next` 16 (las reglas nuevas del compilador de React quedan como aviso). **Una diferencia que se nota:** Next 16.4.5 descarta el `Content-Length` de las respuestas de ruta (`sendResponse`, `FORBIDDEN_HEADERS`), así que el zip de la orden sale chunked; llega entero, solo falta el total en la barra de descarga (los recorridos ahora comprueban que cierre con su fin de directorio). Verificado: 882 pruebas, 11 recorridos en Chrome, `qa-seguridad` 159 correctas y 0 fallas; en producción humo 83/83, sano y 0 errores. Herramienta de seguridad en 0 fallas y 0 avisos. **Pendiente de Croman:** decidir qué hacer con la excepción R05 de `excepciones.json` (ya no corresponde a zod/postcss). Reversión: `git revert 1974825` y redeploy.

**Link de la inspección por correo (`e490134`, 06/11/2026, sin migración):** pedido de Valentina del 05/11 (cliente sin WhatsApp). «Enviar por correo» en la ficha junto al de WhatsApp: valida un solo correo, deja la orden enviada, manda `mensajeInformeCliente` de «Santa Rosa Posventa» con el asesor como Reply-To y los días reales que le quedan al link; el correo escrito se guarda en la ficha solo si salió; si el correo falla el link queda a la vista; tope 5 por hora por orden y 40 por persona sin migración (reusa el tipo de intento `respuesta_cliente` con claves `correo-orden:` y `correo-usuario:`). Revisión independiente previa (4 fallas de comportamiento, corregidas). `enviarAlCliente` ahora rechaza las internas en el servidor. Pendiente: el SMS (sin proveedor), regenerar el manual en PDF (el markdown ya está), y **probarlo con un correo real**: no se mandó ninguno en producción. `scripts/verificar-todo.sh` corre ahora también los recorridos con SMTP de mentira. En desarrollo, `next.config.ts` permite `127.0.0.1` (Next 16 no hidrata sin eso) y apaga el `AGENTS.md` que genera.

**Ficha del cliente (`b0c115f`, 06/11/2026, sin migración):** pedido de Valentina del 04/11 («historial del cliente completo»). `/clientes/<id>`, solo gestión, desde el nombre del cliente en la ficha de una orden: contacto, vehículos y todas sus órdenes (estado, tipo, ofrecido y aprobado, opinión con comentario, mensajes sin leer) y un resumen (visitas, última visita, aprobado, opinión promedio). Tabla en escritorio y tarjetas en el celular; tope de 200 órdenes en la lista (el resumen cuenta todas); un vehículo que cambió de dueño conserva su historial con el dueño de entonces. `src/lib/historial-cliente.ts`, pruebas y `scripts/qa-e2e-cliente.mjs` (en `verificar-todo.sh`). Falta: buscador de clientes y edición de sus datos desde la ficha (`editarCliente` existe en el dominio).

**Clientes: lista, buscador y «Editar datos» + `uuid` 11.1.1 (`9403b35`, 06/11/2026, sin migración):** `/clientes` (solo gestión; nombre, teléfono, documento, correo o chapa; 40 clientes con la visita más reciente; en la cápsula entre Seguimiento y Reportes) y corrección del contacto desde la ficha con la bitácora de lo que cambió. El override de `uuid` a la 11.1.1 (`bf64896`) deja `npm audit --omit=dev` en 0: **R05 sin excepción** (la de `excepciones.json` ya no se usa; la saca Croman). Verificado: 937 pruebas, cliente 52/52 y los otros 11 recorridos, seguridad 159 sin fallas, producción sana, humo 83/83, herramienta de seguridad 0/0/15. **Correo probado con un correo real** el 06/11/2026 (a croman@, orden demo 28). Pendientes que no son míos: crear a Roberto Florentín y Sebastián Bica en Usuarios, probar el chat en el celular, «Cliente» o «Público», quién aprueba las internas, Uruguay, proveedor de SMS.

**Hojas fijas (`b5b72c7`, 06/11/2026) y pantalla Correos (`b39bea2`, migraciones `0011` y `0012`):** las hojas de administración no se cierran con Escape ni tocando afuera. `/correos`, solo administradores: a quién fue cada correo, qué contestó el servidor y qué pasó después (abrió el link, eligió contraseña, rebotó). Copia de control a croman@ por cada envío y rebote, sin el link. Rebotes leídos por IMAP de `bitrix@santarosa.com.py` en solo lectura, cron cada 10 minutos, ntfy si falla una hora; probado con un rebote real (lo detectó en 30 segundos). Los 4 envíos del 06/11 confirmados en Enviados. Bica ya entró; Roberto y Ricci tienen el link sin abrir. Pendiente de Croman: cuánto tiempo se guarda el registro. PDI manda correos a una dirección de prueba desde producción (`e2e-logistica@prueba.local`): revisar.

**Labores con sus tiempos, menú del celular y campos (`7957093`, 09/11/2026, migración `0013`):** pedido de Croman tras ver la agenda de operarios de PDI (solo lectura): catálogo de labores con minutos en Configuración → Planificación (13 de partida con los números de PDI; se corrigen ahí), al planificar un bloque elegir una labor pone los minutos y calcula el fin, el bloque lleva su nombre, se archivan y no se borran. Menú de la cuenta del celular como hoja (lo tapaba la barra azul, no se desplazaba, no tenía fondo atenuado). Campo «Nota para el cliente» del presupuesto cortado (48 px y 0 de relleno): ahora todo textarea usa el estilo multilínea (un test lo exige), crece con el texto, y el foco ya no queda tapado por la barra del celular; enlaces sueltos a 44 px. Pendiente de decidir: «Qué se recomienda» se corta cuando es largo (pasarlo a varias líneas cambia que Enter ya no lo guarda). Falta de la agenda de PDI: tiempo real contra planificado por labor y marcar excedidas.

**Cómo va cada bloque contra su plan (`0fee0f3`, 09/11/2026, sin migración):** lo que faltaba de la agenda de PDI. En Planeador → Planificación, un bloque de una orden con técnico dice **En curso** (cronómetro andando dentro de su hora), **Pasó su hora** (sigue andando pasado el fin, o es de un día anterior) o **Sin empezar** (15 min del inicio sin tiempo registrado), con palabra, ícono y color, y «Real N min» (lo que ese técnico trabajó ese día en esa orden según `tiempos_trabajo`); en bloques de 60 min o más el estado va en su propia línea para no comerle el título; la hoja del bloque compara lo trabajado con lo planificado. Sin estado: bloque libre, sin técnico, orden cerrada, lo que va bien o un día anterior sin cronómetro andando. Pruebas: 1040 (`ejecucionDelBloque` pura + `tests/lib/ejecucion-bloques.test.ts` contra la base), `scripts/qa-e2e-ejecucion.mjs` 22/22 con el reloj del navegador fijo a las 11:00 y toda la verificación en verde (14 recorridos, seguridad 174: 159 ✓ 0 ✗); en producción: humo 83/83, contenedor sano, 0 errores en logs y revisión de seguridad en verde (0 fallas, 0 avisos). Sin verificar en producción lo que pide sesión (lo ve quien entre con su cuenta). (Corrección del 09/11/2026: el «ranking de cuellos de botella» que figuraba como pendiente no existe en PDI; su spec lo deja como etapa futura.)

**Encabezados de pantalla (`1b210cd`, 09/11/2026, sin migración):** pedido de Croman tras ver Usuarios («7 usuarios» y la descripción eran dos líneas grises iguales). `PageHeader` rehecho para las 18 pantallas: tres voces distintas (antetítulo en versalitas, dato en tinta y descripción en 16 px), conteo en píldora junto al título (Usuarios muestra «Usuarios 7» y «N inactivos»), antetítulo «Administración» en Usuarios, Bitácora, Correos y Configuración (la cápsula no las marca), y `Panel` con `descripcion` alineada con su título (siete líneas de Configuración, dos de Ayuda y la fecha del Resumen de hoy). Regla nueva «La regla de las tres voces» en `DESIGN.md`/`DESIGN.json`. Revisión con las Web Interface Guidelines: sin `transition: all`, `outline-none` sin reemplazo, `onPaste`, `autoFocus` ni `<div onClick>` (salvo el telón del menú de la cuenta); anotadas sin tocar cinco `<img>` sin `width`/`height`. Pruebas: 1049, `scripts/qa-e2e-encabezados.mjs` 96/96 (tres aspectos, escritorio y 360 px) y toda la verificación en verde; en producción: humo 83/83, contenedor sano, 0 errores en logs y revisión de seguridad en verde (0 fallas, 0 avisos). Sin ver en producción lo que pide sesión.

**Reportes por labor (`1b781bb`, 09/11/2026, sin migración):** el reporte «por actividad» de la agenda de PDI llevado a Reportes: panel «Labores: planificado contra trabajado» (`src/lib/reporte-labores.ts`). Compara los minutos con que se planifica cada labor contra lo que el técnico tuvo el cronómetro andando en esa orden ese día (si el mismo día hay dos labores en la misma orden, se reparte en proporción a lo planificado); cuenta solo bloques con labor, orden y técnico que empezaron en el período y ya terminaron, sin órdenes canceladas y con los filtros de taller, tipo y marca; un bloque sin tiempo registrado cuenta como bloque pero no entra en los promedios. La conclusión va con palabra («Tarda más (+50 %)», «Tarda menos», «Como lo planificado»; ±10 %) en la segunda columna para que se vea en el celular. Pruebas: 1065, `scripts/qa-e2e-reporte-labores.mjs` 14/14 y toda la verificación en verde; en producción: humo 83/83, un solo contenedor sano, 0 errores en logs y revisión de seguridad en verde (0 fallas, 0 avisos). Sin ver en producción lo que pide sesión; hoy no hay bloques con labor terminados, así que el panel sale vacío hasta que se planifique con labores. El comparador de dos períodos (A contra B) se llevó después (`3fbb80d`). **Excel del reporte (`1b479c8`, 09/11/2026, sin migración):** botón «Exportar a Excel» en el panel (solo con filas), `/api/reportes/labores/excel` con el mismo período y filtros, hoja «Labores» con las mismas palabras que la tabla, solo gestión y con línea en la bitácora; además las miniaturas de la galería y de los adjuntos declaran `width`/`height`. 1072 pruebas, recorrido 22/22, seguridad 161 correctas y 0 fallas; en producción: humo 85/85, un solo contenedor sano, 0 errores en logs, revisión de seguridad en verde y registrada. **Comparador de dos períodos y descripciones de una línea (`3fbb80d`, 09/11/2026, sin migración):** panel «Labores: un período contra otro» debajo del reporte por labor: A es el período de la pantalla y B se elige con dos fechas (arranca con el período anterior del mismo largo); por labor dice «Tarda más (+N %)», «Tarda menos», «Parecido» (±10 %) o «Sin tiempo en A/B» según los minutos trabajados por bloque, con Trabajado y Bloques de cada período; B viaja con los filtros y los atajos, se quita con «Quitar la comparación» y tiene su Excel (hoja «Comparación», los dos períodos en los títulos, línea en la bitácora). Con eso, de la agenda de PDI ya está todo lo que PDI tiene. Además, las once descripciones de pantalla que pasaban de 65 caracteres (regla de DESIGN.md) quedaron en una línea y un test lo exige. 1085 pruebas, recorrido 34/34, toda la verificación en verde; en producción: humo 85/85, un solo contenedor sano, 0 errores en logs, revisión de seguridad en verde (0 fallas, 0 avisos) y registrada.

**Menú del celular en «Vidrio» (`1d1e71e`, 10/11/2026, sin migración):** en el iPhone, con el aspecto Vidrio, la hoja del menú de la cuenta salía transparente y debajo de las tarjetas (captura de Croman). Causa: el `backdrop-filter` de la cabecera la volvía la caja de referencia de lo `fixed` de adentro (la hoja y su fondo quedaban encerrados en la franja de la cabecera). Arreglo de raíz: `CapaFlotante` (portal al marco del aspecto) para la hoja del menú del celular y para «Señalar en la foto», que tenía el mismo problema dentro de la tarjeta del punto. 1089 pruebas, menú 47/47 en los tres aspectos (arriba y desplazado), mejoras 76/76; en producción: humo 85/85, un solo contenedor sano, 0 errores en logs, revisión de seguridad en verde y registrada. No probado en un iPhone real (Chrome aplica la misma regla).

**Fotos, videos y notas de voz en la conversación (`e15ddf3`, 10/11/2026, migración `0014`):** pedido de Croman del 09/11. El cliente (link, sin cuenta) y el asesor (ficha) mandan un adjunto por mensaje: «Foto o video» y «Nota de voz» (hasta 2 min). Tabla `mensajes_adjuntos` (bytea, aparte de los medios de la inspección); reconocido por bytes (JPG/PNG/WebP/MP4/MOV/WebM/OGG/MP3/M4A; 10 MB foto y audio, 60 MB video); topes del link público (12/h por IP compartido con textos, 20 adjuntos del cliente por día, 200 MB por lado); las subidas no pasan por el middleware (corta en 10 MB) y las del taller rechazan pedidos de otro origen; micrófono permitido en el link. Seguimiento resume «Foto adjunta» / «Nota de voz». Revisión independiente previa: un mensaje que se podía perder (video lento contra respuesta de texto), el permiso del micrófono sin commitear, burbuja duplicada, reintentos que gastaban el tope por IP, tope de bytes compartido y control de origen: todo corregido. Producción: humo 87/87, un solo contenedor sano, 0 errores, revisión de seguridad en verde y una subida real de foto + video de 12 MB a través de Cloudflare (orden demo 28, borrada).

**Barrido del celular en «Vidrio» (`2603d8d`, 10/11/2026):** recorrido nuevo `qa-e2e-vidrio-movil.mjs` (25 pantallas a 390 y 320 px: desplazamiento horizontal, fijos encerrados por un desenfoque, botones tapados) en la verificación de cada publicación; sin fallas nuevas.

**Firma del técnico y contactos del vehículo (`5812b83`, 10/11/2026, migración `0015`):** al terminar la inspección se firma (obligatoria, la exige el servidor; reabrir la saca) y la firma aparece en la ficha, la hoja imprimible, el zip y el informe del cliente (primer nombre + firma). Contactos del vehículo (conductor, encargado de flota, familiar u otro) en la ficha, solo para gestión; el informe por WhatsApp puede ir a uno de ellos; un cambio de dueño los saca. Revisión independiente previa (encontró que las baterías de seguridad y estrés terminaban sin firma y la 7.5 quedaba omitida, contactos que sobrevivían al cambio de dueño, firma que sobrevivía a reabrir, y más: corregido). 1134 pruebas; producción: humo 87/87, 0 errores, revisión de seguridad en verde. Pendiente de Croman: firma manuscrita visible en el link público o solo el nombre; firma del representante legal (texto legal).

**Importar precios desde Excel o CSV (`f14d238`, 10/11/2026, sin migración):** punto 10 de Valentina. Configuración → Paquetes → «Bajar la lista (Excel)» y «Importar desde Excel o CSV». Primero muestra qué va a pasar: qué se crea, qué cambia y de cuánto a cuánto, y las filas con error. Recién al confirmar se aplica, todo junto. Una celda de precio vacía no cambia el precio; los decimales y los errores de Excel son error de la fila. El CSV puede venir con «;» o «,», en UTF-8 o Windows-1252. Validar los precios con posventa sigue pendiente.

**Aviso de mensajes nuevos, firma solo con nombre y Almacenamiento (`3f415bf`, 10/11/2026, sin migración):**
- **Aviso** (pedido de Croman: «no hay un pop up que avise que tenemos nuevos mensajes»), para admin, jefe y asesores:
  - tarjeta abajo a la derecha (sobre la barra en el celular) con «Responder», que abre la ficha en la conversación;
  - número en la pestaña y en Seguimiento;
  - campanita suave, que se silencia;
  - en la computadora, aviso del sistema con SR360 en otra pestaña (en el celular no hay: SR360 no tiene service worker).
- **Firma:** el informe del cliente muestra solo el primer nombre de quien firmó la inspección (decisión de Croman). La firma dibujada sigue adentro.
- **Almacenamiento:** Configuración → Almacenamiento muestra cuánto ocupan los archivos por origen, antigüedad y mes, y las órdenes más pesadas. Sirve para decidir el punto 11 de Valentina, cuánto tiempo se guardan las fotos y videos.

Hubo una revisión independiente antes de publicar (10 hallazgos, corregidos); las pruebas: 1163 en verde y humo 91/91. **No probado en producción con una sesión.**

**Campañas de fábrica por VIN (`ee9a827`, 11/11/2026, migración `0016`):** cierra la brecha #7 contra ClearMechanic: los llamados a revisión de la marca por chasis.
- **Configuración → Campañas de fábrica:** se pegan o suben los VIN que pasa la marca. Antes de cargar se ve cuántos son válidos, cuáles están repetidos o mal escritos y cuántos vehículos ya vinieron al taller.
- **Ficha de la orden:** avisa la campaña pendiente con lo que hay que hacer. Quien gestiona la marca hecha en esa orden, o la deshace.
- **«Para llamar hoy»:** suma «Campaña de fábrica», al dueño de hoy. Cada llamado se cierra por campaña y por dueño, y «Resuelto» la marca hecha en otro taller.
- **VIN desde la ficha:** se carga o se corrige con «Cargar VIN».

No confundir con las campañas de WhatsApp del plan 2, que van aparte. Faltan las listas reales de VIN de cada marca. Hubo una revisión independiente antes de publicar y las pruebas dieron 1181 en verde y humo 91/91.

**Tipografía (`19c4baf`, 11/11/2026):** pedido de Croman, «las letras parecen líneas muy sencillas». La fuente pasó a la Inter completa, con tamaño óptico: los títulos se ven más firmes y el texto chico tiene más cuerpo. El texto va en peso 450 en todo SR360. En Ayuda, la letra es de 16 px y cada término va en su renglón con la explicación debajo; las etapas son una línea de tiempo. Pasaron los siete recorridos visuales y humo 91/91.

**Manual de noviembre y VIN en la Agenda (`f0387fe`, 11/11/2026):** el manual corto en PDF que se baja desde Ayuda suma una cuarta página, «Novedades de noviembre», con capturas reales del aviso de mensajes y de la campaña en la ficha, además de precios desde Excel, almacenamiento, contactos del vehículo y la firma del técnico. La Agenda pide el VIN, opcional, al cargar un vehículo nuevo.

**Lugar en la Agenda (`c71c35b`, 11/11/2026):** responde al punto 7 de Valentina: cómo saber dónde hay hueco. «Lugar en el día» muestra cada hora contra los técnicos presentes, o contra los puestos si no hay técnicos cargados, con los huecos y el total agendado. Al agendar en una hora llena aparece un aviso, pero no se bloquea. Falta que Posventa valide cuánto dura cada servicio.

**Barra lateral como la de Presupuesto (`0cff2b3`, 12/11/2026, sin migración):** pedido de Croman: «mejorar el sidebar y hacer como tenemos en presupuesto». Se van la cápsula de arriba y la barra azul curva.
- **Desde 1024 px:** barra lateral blanca, fija bajo la cabecera. Trae el buscador de órdenes, que se abre con Ctrl K o ⌘K, y todos los destinos del rol agrupados en Taller, Clientes, Gestión y Administración. El número de mensajes sin contestar aparece junto a Seguimiento.
- **Plegada:** se reduce a íconos y el nombre aparece al pasar el mouse. El navegador recuerda si quedó plegada.
- **Hasta 1023 px:** un botón en la cabecera abre el mismo menú.
- **En el celular:** sigue la cápsula azul de abajo.
- **Menú de la cuenta:** ya no repite los destinos.
- **Cómo se verificó:** revisión independiente previa; 1204 pruebas y los 26 recorridos en verde; humo en producción 91/91; seguridad en verde y registrada. No se probó en producción con una sesión.

**Repuestos por pieza y documento del cliente (`c027450`, 12/11/2026, migración `0022`):** pedidos de Croman: «desgloce de piezas en repuestos, por item» y el documento de recepción de ClearMechanic («le llega al cliente un detallado completo»).
- **En el presupuesto:** cada trabajo lleva sus piezas (descripción, código interno, cantidad y precio unitario). El precio de repuestos es la suma de las piezas.
- **El cliente:** ve el detalle en su link («Ver el detalle: N repuestos y mano de obra»). Además tiene un **documento completo** en `/i/<token>/documento`: hoja A4 con el número de página, cliente, vehículo (el VIN solo con los últimos 6), cotización por semáforo, totales, fotos y la inspección. Lo puede guardar en PDF.
- **Migración:** la `0022_item_piezas` se aplicó a mano, con respaldo `pre-0022b.dump`. Las de main saltan de la `0016` a la `0022` porque la `0017` a la `0021` son de plan 2. La próxima es la `0023`.
- **Cómo se verificó:** revisión independiente previa; 1224 pruebas y 29 recorridos en verde (piezas 27/27); humo en producción 91/91; 0 errores en el log; seguridad en verde y registrada. No se probó en producción con una sesión.

**Reunión con Posventa del 12/11/2026, en producción el mismo día (`e882b1e`, migración `0023`):** 22 pedidos en `docs/reunion-posventa-2026-11-12.md` del repo. Las fuentes fueron dos audios, los Excel del baremo de tiempos y capturas de WhatsApp.
- **Clientes:**
  - Búsqueda por CI y VIN; todos los buscadores lo dicen.
  - Alta de clientes y vehículos que no figuran (los de Rieder, DLS, etc.).
  - La opinión de la visita anterior aparece al agendar.
- **Órdenes:**
  - Señales en la lista y en el planeador: sin enviar, enviado, lo vio, aprobó, no aprobó.
  - Tanque de combustible y daños marcados en el dibujo del auto. Salen en la hoja y en el documento del cliente.
- **Cobro:**
  - Descuento en repuestos de hasta 15 %.
  - Trabajos de terceros con su factura (el cliente ve el trabajo y el monto).
- **Garantía:** el envío al cliente queda bloqueado hasta «Liberar envío». «Pedir opinión» tampoco muestra el informe.
- **Planificador:**
  - Colores: verde iniciado, amarillo en pausa, azul terminado, rojo sobre tiempo.
  - La capacidad del día.
  - El **recorrido**: recepción → servicio → control → lavado, con la hora de entrega.
- **Pantalla del taller** para la TV, en `/pantalla-taller`.
- **Baremo de tiempos:** cargado desde los Excel de Posventa (3128 tiempos, 11 dudosos sin cargar). Sugiere los minutos del service por marca, modelo y kilometraje, y ofrece los trabajos de reparación del modelo.
- **Cómo se verificó:**
  - Revisión independiente con 10 hallazgos. Uno era grave: el informe de una garantía se veía por el link de la opinión. Todos se corrigieron y el revisor confirmó los arreglos.
  - Humo 91/91, 0 errores en el log y seguridad en verde y registrada.
  - Se desplegó a pedido de Croman con la verificación completa todavía corriendo. No se probó en producción con una sesión.
- **Falta (a la espera de Posventa, SAP o plan 2):**
  - Los tiempos finales por proceso.
  - Las plantillas de 25 puntos y la de control de calidad.
  - La clasificación de órdenes.
  - El cierre con SAP.
  - SIFEN.
  - Los recordatorios automáticos.
  - ~~Lo podemos hacer nosotros: la factura escaneada de terceros y la foto del técnico en la TV.~~ Hecho (`e82694b`, ver abajo).

**Factura de terceros, fotos y TV rehecha, en producción el 12/11/2026 (`e82694b`, migración `0024`):**
- **Factura de terceros:** se adjunta escaneada (PDF o foto, hasta 8 MB). Solo la ve gestión y va también en el zip de la orden.
- **Foto de cada persona:** cada uno la pone desde «Mi cuenta», o un administrador desde Usuarios. Sale en la TV.
- **Pantalla del taller:** rehecha para leerla a 4 m y repasada con impeccable.
  - Todo entra en la TV: hasta 4 columnas en una fila, de 5 a 8 en dos filas, y con más, páginas que pasan solas.
  - Un solo dato de tiempo, con el número adelante («10 min tarde · era 20:54»). Arriba, solo las excepciones o «Todo en hora».
  - Si deja de leer los datos por 90 s, avisa «Sin conexión» y apaga el tablero. Si no hay servidor, no recarga la página.
  - Quien falta hoy aparece en una línea al pie. En la vista por puesto se ve qué técnico está, con su foto.
  - El contrato visual quedó en `DESIGN.md`.
- **Cómo se verificó:** recorrido de la pantalla 31/31 (en dos corridas), humo 91/91 y seguridad en verde y registrada.
- **Lo que falta según la auditoría de las grabaciones** está en `~/Documentos/SR360-reuniones/2026-11-12/auditoria-faltantes.md`. Lo más grande:
  - Mandar la recepción al cliente.
  - Una inspección por rol (control de calidad con fotos y firma).
  - Tipos de técnico.
  - La agenda con los tiempos del baremo.
  - Datos de vehículos eléctricos.

**Plan 2 (integraciones), terminado el 13/11/2026, SIN desplegar:** rama `plan2-integraciones` (`eeec7bb`).
- **Qué trae:**
  - WhatsApp por YCloud: informe, cita, recordatorio, «listo», próximo service y opinión.
  - SMS con el link.
  - Cobro en línea con Bancard.
  - Campañas por WhatsApp, con aprobación.
  - API con claves.
  - Configuración → Integraciones, con un interruptor por aviso.
- **Cómo se verificó:** 2388 pruebas, 40 recorridos y seguridad en verde.
- **Para salir a producción:**
  - Cargar las credenciales de YCloud y Bancard en Coolify.
  - Que Meta apruebe las diez plantillas.
  - Aplicar a mano las migraciones 0017–0020, 0030 y 0031.
  - Sacar la demo antes de prender el cobro en línea.
- **Decisiones de Croman:**
  - Si se le contesta a mano, dentro de las 24 h, a quien escribe sin tener ficha.
  - La casilla de WhatsApp en el alta de clientes.
  - El texto legal del consentimiento.
  - Cuánto tiempo se guardan los eventos.
  - Cómo se descuenta del link un pago hecho en caja.

**Pedidos de la reunión que faltaban, en producción el 13/11/2026 (`e94514a`, migración `0025`):**
- **Reportes:** todas las opiniones del período.
- **Agenda:** la duración de la cita sale del baremo.
- **Puestos:** se sugieren «Puesto 1, 2…».
- **Ficha de la orden:**
  - «Llamados y promesas».
  - «Abrir orden de garantía», vinculada a la orden original.
- **Recepción:**
  - Batería en % para los eléctricos.
  - Fotos por toma.
  - «Mandar la recepción por WhatsApp»: el cliente ve cómo dejó el auto y, hasta que se manda el informe, nada de la inspección.
- **Técnicos:** tipo de técnico (servicio rápido, reparación, control final).
- **Cómo se verificó:**
  - Revisión independiente con 8 hallazgos (uno crítico, en el link del cliente), todos corregidos y confirmados.
  - Verificación completa: 2413 pruebas y 40 recorridos.
  - Humo 97/97 y seguridad en verde.
- **Queda:**
  - La inspección por rol: espera las plantillas.
  - Que SR360 se pueda instalar en el celular, con avisos.
  - Traer la opinión de Calidad NPS.

## Imputaciones y precios de mantenimiento de Posventa (13/11/2026)

- **Imputaciones** (`7cef9e9`, migración `0026`): la lista que mandó Jesús por WhatsApp (3 con factura legal y 18 internas a cargo de Santa Rosa).
  - Se elige al abrir la orden y en «Entrega y llave», y pone sola el tipo de orden.
  - Se ve en la ficha, la hoja imprimible y el zip, y es filtro en Órdenes y en Reportes («Por imputación»).
  - **A confirmar con Posventa:** qué tipo lleva cada imputación interna. Lo decidió SR360 (`src/lib/imputaciones.ts`).
  - El buscador de Órdenes encuentra también por la CI o el RUC del cliente.
- **Precios de mantenimiento** (`b9f5141`, migración `0028`): las planillas «Precios de Mantenimiento <MARCA> 2026», 9 marcas, del mail de Roberto Florentín.
  - Cada service de cada modelo es un paquete con sus piezas y el tiempo del baremo.
  - En el presupuesto va primero el service que le toca por el kilometraje.
  - Cargadas en producción: 1241 services y 5935 piezas.
  - Se vuelven a cargar desde Configuración → Paquetes → «Precios de mantenimiento (Posventa)».
  - Lo dudoso de las planillas (columnas con #REF!, celdas que no son cantidad × precio) está para Posventa en `~/Documentos/SR360-reuniones/2026-11-13/precios-mantenimiento-para-revisar.xlsx`.
- **Baremo nuevo** cargado el mismo día: las PL-TR-03 sin «RI» del mismo mail, con 1063 tiempos de service y 1958 de reparación.
- **Queda:**
  - Que Posventa confirme los tipos de las imputaciones.
  - Que Posventa corrija los 99 puntos de las planillas y las vuelva a cargar.
  - ~~La app instalable con avisos~~: en producción el mismo día, ver abajo.

## Avisos al celular y SR360 instalable (13/11/2026)

Pedido de la reunión con Posventa del 12/11/2026: «el mensaje del cliente le llega a su celular». En producción desde el 13/11/2026 (`944ace8`, migración `0027_avisos_celular`, respaldo `~/backup-taller/pre-0027b.dump`).

- **Qué hace:** cuando el cliente escribe o manda un adjunto desde su link, al asesor de la orden le llega un aviso al celular aunque SR360 esté cerrado: «Mensaje nuevo de <cliente>», «OT-… · CHAPA: <mensaje>». Al tocarlo abre la conversación de la orden.
  - Si al asesor no le llega a ningún equipo, va a todos los de gestión que activaron los avisos.
  - Cuando se prenda WhatsApp (plan 2), lo que entra por WhatsApp también avisa.
- **Cómo se activa:** Mi cuenta → «Avisos en el celular» → «Activar avisos en este equipo» → «Permitir» → «Probar aviso».
  - **iPhone:** primero Safari → Compartir → «Agregar a inicio», abrir SR360 desde el ícono (iOS 16.4 o más nuevo).
  - **Android:** Chrome; «Instalar SR360» desde el mismo panel o el menú ⋮.
- **Privacidad:** el texto se ve con el celular bloqueado. Un equipo deja de recibir cuando vence la sesión, se cambia la clave o se desactiva a la persona; cerrar sesión los apaga (vuelven solos si entra la misma persona); «Quitar» por equipo en Mi cuenta.
- **Técnico:** Web Push con `web-push`, claves VAPID generadas por la app (tabla `push_claves`, nada en Coolify), equipos en `push_suscripciones`. Guía completa en `docs/avisos-celular.md` del repo.
- **Verificación:** revisión independiente (11 hallazgos, uno alto de SSRF, todos corregidos), 2479 pruebas, 42 recorridos (`push` 35/35 contra un servicio de avisos falso que descifra el aviso), humo 99/99, seguridad en verde y registrada.
- **Queda:** probarlo con un celular de verdad (cada asesor lo activa desde Mi cuenta).

## Costos, margen y reloj de combustible (13/11/2026, tarde)

- **Costos de repuestos** (`c6b610a`, migración `0029`): salen de la hoja oculta de repuestos de las planillas de precios («Analítico de Precios»).
  - Cargados en 3718 de 5935 piezas.
  - Reportes suma «Repuestos: costo y margen», solo para administración y jefe de taller.
  - El costo nunca sale al cliente ni al asesor.
- **Reloj de combustible** como el del tablero, con aguja.
  - Desde `a9bc4b7`, la aguja se mueve en la misma ficha mientras la orden está en el taller.
  - Si el cliente ya firmó, se avisa y el cambio queda en la bitácora.
- **Tiempos del baremo** en 872 de 1241 services. Los modelos que no están en el baremo figuran en la hoja «Sin tiempo en el baremo» del Excel para Posventa.
- **Opiniones de Calidad NPS** en producción (`0db257a`, migración `0032`). Falta que Calidad pase su planilla bajada como Excel.
  - Se carga la planilla de 48 hs y la opinión anterior se muestra al agendar o recibir.
  - Solo si es del mismo vehículo y del mismo dueño, por la huella del celular; el número no se guarda.
- **Logo de SR360 («Firma»)** en producción el 16/11/2026 (`00bda2a`).
  - El monograma SR de Santa Rosa es el «SR» de SR360; «360» va con la letra de «SANTA ROSA». Elegido entre tres propuestas (Firma, Vuelta completa, Insignia de taller).
  - Va en ingreso, barra lateral, cabecera, TV, íconos de la app y manual. Lo que ve el cliente sigue con el logo de Santa Rosa.
  - SVG, reglas y generador en `docs/marca/` del repo; tablero de propuestas en `~/Documentos/SR360-marca/2026-11-14/`.
- **Escáner de chapa (plan 3)** en producción el 16/11/2026 (`8252853`).
  - «Escanear chapa» en Nueva orden, Agenda y el buscador de Órdenes. La foto la lee el Ollama de SRPY186 (gemma4 con visión); no sale de la empresa ni se guarda.
  - La chapa vuelve al campo para revisarla. Probado con chapas sintéticas: 12 de 12, unos 3 s.
  - Falta del plan 3: trabajo sin conexión en la inspección.
- **Pedidos de Posventa del 17/11/2026 (Cynthia)** en producción (`be8a71d`, migraciones 0033 y 0034).
  - La orden desde la cita trae el vehículo; los daños se marcan en el dibujo ya en Nueva orden.
  - Lo agendado queda en la Planificación (con técnico opcional).
  - La ficha en apartados: «Presupuesto y cobro» (asesor) e «Inspección y trabajo» (técnico).
  - Rol «Repuestos (mostrador)»: carga las piezas en `/repuestos`. Búsqueda en el inventario del Cotizador lista y apagada hasta hablar con Bernardo.
- ⚠️ **Seguridad, otro proyecto:** `CALIDAD NPS/apps-script/nps-48hs.gs` tiene una clave de Resend escrita en el código. Hay que sacarla y rotarla.

## 18/11/2026 — Trabajo sin conexión y citas de la web en la Planificación (`c4c49e7`)
- Sin señal, el técnico sigue con la inspección: lo marcado y las fotos quedan en el teléfono («Sin enviar») y se mandan solos al volver. La pantalla abre aunque se recargue sin señal (service worker, 12 h).
- Las citas pedidas por la web o el bot crean su bloque «Sin asignar» en la Planificación.
- Arquitectura documentada: `docs/arquitectura.md` del repo. Detalle: `docs/sin-conexion.md`.
- Verificación: 47 recorridos, 2603 pruebas, seguridad 0 fallas (registrada). Plan 3 completo.

## 19/11/2026 — Seguridad y capacidad

- Contenedor sin root (uid 1000) y tope de memoria de 2,5 GB (`3ace7e3`, `3ea50ea`).
- Respaldo diario copiado a la DGX Spark y restauración probada (mismos conteos que producción).
- Prueba de estrés: 100 usuarios a la vez sin errores; techo ~44 páginas/s (un proceso de Node).
- Revisión de seguridad: 0 fallas, 0 avisos, registrada. Detalle: `docs/seguridad-y-capacidad-2026-11-19.md`.
- Falta: copia fuera del edificio, segundo factor para admins, cerrar puertos del servidor abiertos a la sede.

## 19/11/2026 — Conversaciones

- Bandeja `/conversaciones`, respuestas rápidas, respuesta automática con el taller cerrado y reparto a los 15 min (`2f14bd8`, migración 0035).
- 2647 pruebas, 48 recorridos en verde, humo 99/99, seguridad en verde. Detalle: `docs/conversaciones.md` del repo.
- Falta: aviso al cliente cuando le contestan, borrador con IA, tiempos de respuesta en Reportes, feriados.

- **19/11/2026 · Feriados y tiempos de respuesta** (`dcf0f7b`, migración `0036_feriados`, respaldo `pre-0036.dump`): Configuración → Planificación → Feriados (cargados los 11 de fecha fija hasta dic. 2027; Héroes, Paz del Chaco y Boquerón por decreto). Un feriado cierra el día para planificación, Agenda y conversaciones. Reportes → «Conversaciones: cuánto tarda la respuesta» en minutos con el taller abierto. 2664 pruebas, 48 recorridos, humo 99/99, seguridad en verde.

- **23/11/2026 · Aviso al cliente, Historial de cambios y Órdenes «Mostrador»** (`5c6bf9d`, migración `0037_avisos_cliente`, respaldo `pre-0037.dump`): «Avisame cuando me contesten» en el link del cliente (Web Push sin el texto); «Bitácora» → «Historial de cambios» en el menú de la cuenta; Órdenes con la propuesta A del boceto (pestañas de etapa, avance, presupuesto, «qué sigue»). 2680 pruebas, 48 recorridos, humo 99/99, seguridad en verde.

- **25/11/2026 · Centro de Ayuda y asistente flotante** (`2293e01`, sin migración): `/ayuda` con buscador, 5 videos tutoriales, 19 guías, manuales por rol y el asistente (Ollama del servidor, solo con las guías). 2693 pruebas, 48 recorridos, humo 99/99, seguridad en verde. Detalle: `docs/ayuda-y-asistente.md`.

## Rendimiento con la base llena (27/11/2026)

`baa60b9` y `70e55ac`, en producción. Con 3 años de datos (30.000 órdenes) todas las pantallas responden en 8–135 ms; Reportes del año pasó de 4,3 s a 0,47 s (formateadores de fecha creados por llamada). 50 usuarios a la vez sin errores. Guía: `docs/rendimiento-con-volumen.md` del repo.

## Demo borrada (27/11/2026)

Producción quedó solo con los datos reales: la orden #63 de Cynthia (con su cita y 2 citas agendadas) y la #64 de Fátima Salinas (Luis Paredes). Se borraron 43 órdenes de demostración y de prueba, 116 citas, 41 vehículos, 5 técnicos demo y sus clientes; se apagó el cron que rearmaba el día en vivo. Respaldo previo: `~/backup-taller/pre-borrar-demo.dump` en el servidor. Configuración intacta (precios, paquetes, baremo, feriados, puestos, plantillas).

## Clientes de Cars y borrador con IA (27/11/2026)

- **Clientes de Cars**: 4.491 clientes y 7.557 vehículos traídos de las facturas de Cars (desde 08/2022) para buscar por nombre o VIN; cron diario 05:15 (`~/bin/taller-cars.sh`). Solo agrega, no toca lo cargado por el taller. Guía `docs/cars.md`.
- **«Sugerir respuesta»**: borrador de respuesta al cliente con la IA del servidor (Ollama, los mensajes no salen del edificio); nunca se manda solo.

## Verificación en dos pasos (27/11/2026)

En producción (`deae6b7`, migración `0038_dos_pasos` aplicada a mano, respaldo `~/backup-taller/pre-0038.dump`). Código de 6 cifras de una app de autenticación (Google/Microsoft Authenticator, 1Password, Bitwarden) además de la contraseña, para cualquier rol: Mi cuenta → «Verificación en dos pasos» (pide la contraseña, QR, 10 códigos de respaldo de un uso). Al activarla se cierran las otras sesiones. Un administrador con la suya puede quitársela a otro con su propio código.

- **Decisión de Croman pendiente:** Usuarios → «Exigirla a los administradores» está **apagada**. Prenderla obliga a cada admin sin la verificación a activarla al entrar (activar la propia primero).
- Si se rota `SESSION_SECRET`, los secretos quedan ilegibles y hay que volver a activarla.
- Quedan: el contador de intentos `cambio-password:<id>` comparte tipo con el login (previo), el tope de intentos es fijo, y resetear la clave o generar el link de otro admin todavía no pide código.
- Dos revisiones independientes (todo corregido), 2726 pruebas, 50 recorridos (dos-pasos 34/34), seguridad en verde y registrada. Detalle: `docs/dos-pasos.md`.
