---
estado: activo
firma: 09a0a4db2406c09d8c12e563ea0c580369d80bab2c1278d4d46d5af2647c19ed
git_rama: feat/panel-carpetas
git_remoto: git@github.com:croman-coder/agencia-ia.git
git_sin_subir: 3
git_ultimo_commit: '2026-11-24 69d1f41 feat(ia): respaldo con el LLM local de la DGX
  cuando Claude no tiene saldo (tareas cortas de solo texto) y el pedido muestra lo
  que se pidió, también si no se pudo armar'
hijos: []
nombre: AGENCIA IA
resumen: Espacio para producción y aprobación de material de marketing mediante IA
  bajo criterio humano para Santa Rosa Automotores. El proyecto está en fase activa
  con el panel de trabajo en desarrollo, pero aún requiere la implementación de los
  diseños finales y la entrada pública.
resumen_pendiente: true
ruta: /home/croman/Escritorio/AGENCIA IA
slug: agencia-ia
stack:
- docker
- git
- node
tipo: proyecto
ultima_actividad: '2026-11-24'
---

<!-- hermes:inicio -->
## Estado

| Campo | Valor |
| --- | --- |
| Estado | activo |
| Última actividad | 2026-11-24 |
| Stack | docker, git, node |
| Rama | feat/panel-carpetas |
| Último commit | 2026-11-24 69d1f41 feat(ia): respaldo con el LLM local de la DGX cuando Claude no tiene saldo (tareas cortas de solo texto) y el pedido muestra lo que se pidió, también si no se pudo armar |
| Sin subir | 3 |
| Ruta | `/home/croman/Escritorio/AGENCIA IA` |
<!-- hermes:fin -->

## Novedades del 13/11/2026

- **Mesa de revisión** (dirección A elegida por Croman para todo el panel): tanda 1 en producción (inicio «N piezas te esperan», pieza grande con su vía «Te toca», revisión en el celular con hoja de decisión abajo, paso entre piezas deslizando y la imagen que crece de la tarjeta). Tanda 2 en curso (Pedidos, Lote, GSAP Flip). Diseño: `docs/superpowers/specs/2026-11-13-mesa-de-revision-design.md`.
- **Aviso «Hay una versión nueva del panel · Actualizar»** para pestañas abiertas antes de un despliegue (`/api/version`); nunca recarga sola.
- **Lo fijo vuelve a flotar** en todas las pantallas (la pantalla quedaba con una transformación al entrar).
- **Video local con MiniMax H3**: el panel ahora le da a H3 primer y último cuadro (opción «Cámara»: se acerca, se aleja o de costado); con solo el primero se escapaba a otra toma.
- **Spots cinematográficos de prueba** (Soueast S07 y Jetour X50, 26 s, 1920x1080 formato cine), dirigidos por Muse Glimmer y filmados con H3 en la DGX. Solo pruebas internas por la licencia de H3. Guiones en `scripts/dgx-video/` del repo; videos en `data/videos-h3/`.

### 13/11/2026 (noche): prueba de Soueast, láminas y tanda 4

- **Prueba real de Soueast** (campaña 360, táctica Black Friday, plan de posteos de diciembre, flyer y flyer de evento): 5/5 bien, USD 0,65. Cargada en producción como «PRUEBA ·» para la demo (pedidos 44-48, respaldo previo en `/data/respaldos/pre-prueba-soueast-…`). 14 piezas rehechas como versión 2 con el diseño nuevo.
- **Láminas** (`5f0e01b`…`7dc9957`): titular y bajada medidos contra la foto (4,5:1), historias 9:16 con el auto grande (recorte BiRefNet), flyer de evento con el auto entero y la tarjeta debajo, «Resumir pedido» lee los datos del evento. **La bajada ya no lleva píldora blanca** (pedido de Croman): texto sin fondo como en los posteos reales.
- **Mesa de revisión, tanda 4** (`5cd8ff0`…`fe250b0`): barrido automático del celular (228 combinaciones en el humo), Nuevo pedido con titular, modelos del Brand Center en una fila, Reportes con una franja y «Filtros», Lote sin casillas tapadas.
- Para confirmar con el brand de Soueast: el dato de pantalla del S07 (12,3" o 15,6"; cámara 540° o 3D), el «control crucero adaptativo en su única versión» y el posteo de Caacupé. Diseño tiene que marcar fotos del S06, S08 y S09.
- **Fichas por modelo** (`dc84844`, en producción): la IA recibía las fichas de toda la marca juntas y el flyer de evento del S07 salió con la pantalla de 15,6" y la cámara 540° del S06. Ahora cada pedido recibe solo la ficha de sus modelos, entera y rotulada. Los datos de los posteos y campañas de la prueba se verificaron contra la ficha del S07: coinciden.
- **Spot de TV (TVC)** (`944906c`…`4fd6ef0`, en producción, esquema 27 con respaldo previo): pedido «Spot de TV (TVC)» en Contenidos; la IA (Sonnet) arma el guion completo y la descripción de cada escena, que se bajan en dos Word para la productora; camino contenido (Ana) → líder (Andrea) → brand. Prueba real del S07 de 30 s: 21 s y USD 0,08, con datos verificados contra la ficha (12,3", CarPlay, 8 parlantes SONY).

### 14/11/2026: pedido de Croman («app increíble», ya con Fable 5.2 en Claude Code)

- **Propuesta de campaña como presentación** (`dc66838`…`a36bb11`, en producción): portada con el nombre y la idea, la foto real de la imagen madre, públicos en fila, mapa de canales, calendario en línea de tiempo, piezas; «Presentar» a pantalla completa y «Bajar propuesta (Word)». Aprobar, comentar y editar no cambiaron. 5589 pruebas, humo y barrido del celular en verde, seguridad en verde.
- **Prueba de Wan 2.2 para el video completo del spot** (`63ebcf3`, `data/videos-wan/`): sirve como borrador, no para TV. El auto solo sale fiel (10 min por toma de 5 s); las escenas con personas casi siempre cambian el auto; un spot de 30 s lleva 75 a 90 min. Espera que Croman vea el corte y decida.
- **En curso:** Nuevo pedido en tres tramos con «Tu pedido» (qué vas a recibir, quién lo revisa, cuánto tarda) y ver cómo se arma después de enviar.
- **Para decidir:** botón naranja del flyer de evento, prueba de Fable 5.2 contra Opus 5.5 en campaña 360 (≈ USD 1), avisos al celular, y el borrador del spot.
- **Nuevo pedido guiado** (`cf55fbb`…`61bc85e`, publicado el 14/11/2026): tres pasos (qué necesitás, contalo, revisá y enviá) con los mismos campos y reglas; «Tu pedido» muestra qué se va a recibir, quién lo revisa y en qué orden y cuánto suele tardar la IA (mediana real); después de enviar, la pantalla del armado muestra los pasos de la IA en vivo y la pieza cuando está lista. 5696 pruebas, humo 44/44 con barrido del celular, seguridad en verde.

## 14/11/2026 (tarde) — auto entero y borrador en video (apagado)

- En producción `6af9aa1` (esquema 28; 39 pedidos, 109 piezas intactos; respaldo `/data/respaldos/pre-rearmar-auto-entero-2026-11-14.sqlite3`).
- «Mito o realidad», «Sorteo» y «¿Sabías que…?» muestran el auto entero, sin nada encima, en 1:1, 4:5 y 9:16. Un titular de dos palabras en dos renglones ya no pisa el auto en el evento.
- Piezas de prueba rearmadas con el mismo texto: 93 (sabías, v4) y 96 (mito, v3). La 115 (evento) salió igual.
- **Borrador en video del Spot de TV desplegado APAGADO.** Plan de tomas con fotos reales, fila de a un video, API interna con token (`/api/trabajador-video/*`, 404 desde internet), trabajador Python en la DGX (Wan 2.2 + Qwen3-TTS + ffmpeg). Prueba en la DGX: 31 s, 1920x1080, unos 23 min de máquina. Guía: `docs/tvc-video-borrador.md`.
- Antes de prenderlo: los arreglos de la revisión independiente (en curso), instalar el trabajador en la DGX, generar el token y que Croman escuche la voz.
- Seguridad: revisión en verde (0 fallas, 0 avisos) y registrada el 14/11.

## 16/11/2026 — demo lista

- En producción `67e758f`: ningún texto lleva fondo (píldoras, chips, cartas, botón, etiqueta del modelo, sello eléctrico) y ninguno va encima del auto. Si no se sabe dónde está el auto, se toma la foto entera como auto. Una lámina con texto sobre el auto no pasa la revisión.
- 65 láminas de muestra y de prueba rearmadas el 14/11; #49, #54 y #73 (primeros planos) rearmadas el 16/11. Respaldos: `pre-rearmar-sin-fondos-2026-11-14` y `pre-rearmar-primer-plano-2026-11-16`.
- Borrador en video: los 12 arreglos de la revisión, en producción y APAGADO. Para prenderlo: instalar el trabajador en la DGX, generar el token (pide la contraseña de Croman) y que Croman escuche la voz.
- Guion de la demo actualizado (artifact BuGg6nd6pntrUW9VLzreYZ, versión 3).
- Seguridad: verde (0/0) el 16/11, registrada.

## 17/11/2026 — demo con video

- En producción `61ca02a` (esquema 30; respaldo `pre-esquema30-2026-11-17`):
  - flyer animado (tabla `flyers_animados`, renderizador propio con Chromium y ffmpeg, 8 s);
  - efectos de sonido con Earshot en el borrador del spot (se instalan en la DGX después);
  - referencias de video de 10 marcas (`docs/referencias-video/`), conectadas al guion del spot y al plan de tomas;
  - evaluación de huashu-motion (`docs/evaluacion-huashu-motion.md`).
- Primer animado real: pieza 11 (DEMO S07), cuadrado y 9:16, armado en 34 s en la DGX.
- Página para la demo: «Video en la Agencia IA» (artifact JmBM4EG7h1Guipq6qMRT8U). Guion de la demo en su versión 4.
- Pruebas: 6256, humo, trabajador 27/27; seguridad en verde y registrada el 17/11.
