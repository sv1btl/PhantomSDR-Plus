# Voz digital RADE v1 para PhantomSDR-Plus

> **Puerto 9012.** En una estación configurada con `install.sh` el sidecar escucha solo dentro del ordenador, en `PORT_RADE` (9012), y la página lo alcanza como `/rade` en el puerto público 9000 a través de `proxy.py`, así que no hay que abrir nada en el router.

**RADE** (Radio AutoencoDEr) es el modo estrella de voz digital en HF de FreeDV. Utiliza un híbrido de aprendizaje automático y DSP (el vocoder neuronal FARGAN) para ofrecer voz de alta calidad por HF con relaciones señal/ruido de hasta −2 dB, en apenas 1500 Hz de ancho de banda de RF: más estrecho que una señal de BLU.

Este documento cubre la integración completa de la recepción de RADE v1 en PhantomSDR-Plus, implementada como un proceso sidecar de Python (`rade_helper.py`) que conecta el navegador con la cadena de decodificación `radae_rxe.py` + `lpcnet_demo`.

También decodifica **RADE V2**, la nueva forma de onda de FreeDV 3.0, con el botón **RADE2** — consulte [RADE V2 — RADE2](#rade-v2--rade2).

## La instalación — la vía rápida

```bash
cd ~/PhantomSDR-Plus
./install_rade.sh
```

Esa es toda la instalación. El script instala los paquetes del sistema con el gestor de paquetes que tenga la máquina (apt, pacman, dnf o zypper), recurre a pip para lo que una distribución no incluya, actualiza `websockets` si la versión de la distribución es anterior a la 11.0 que necesita el sidecar, clona y compila radae, comprueba los pesos del modelo, recompila el frontend y arranca el sidecar. En Ubuntu 22.04 pasa el testigo a `install_rade_ubuntu22.sh`. `./install.sh` ofrece ejecutarlo como parte de la instalación normal de PhantomSDR-Plus, así que en una máquina nueva RADE ya está. También compila rade_c de FreeDV para RADE V2; si ese paso falla, RADE V1 se instala igualmente.

**Este documento explica cómo funciona RADE y cómo usarlo.** La instalación la hace siempre `./install_rade.sh` (o `./install.sh`, que la ofrece).

---

## Índice

1. [La instalación — la vía rápida](#la-instalación--la-vía-rápida)
2. [Cómo funciona](#cómo-funciona)
3. [Descripción de la arquitectura](#descripción-de-la-arquitectura)
4. [RADEL frente a RADEU](#radel-frente-a-radeu)
   - [RADE V2 — RADE2](#rade-v2--rade2)
5. [Requisitos previos](#requisitos-previos)
6. [Control del sidecar](#control-del-sidecar)
7. [El puerto 9012](#el-puerto-9012)
8. [Usar RADE en el navegador](#usar-rade-en-el-navegador)
   - [FreeDV Reporter, solo recepción](#freedv-reporter-solo-recepción)
   - [NORA V2](#nora-v2)
   - [Mondrian](#mondrian)
   - [PACE V1](#pace-v1)
   - [AUTO](#auto)
9. [Verificación y depuración](#verificación-y-depuración)
10. [Variables de entorno](#variables-de-entorno)
11. [Resolución de problemas](#resolución-de-problemas)
12. [Actualizar RADE v1](#actualizar-rade-v1)

---

## Cómo funciona

RADE v1 no puede ejecutarse en el navegador: necesita PyTorch y el vocoder neuronal FARGAN, demasiado grandes para WASM. La solución es un proceso sidecar de Python (`rade_helper.py`) que se ejecuta en el mismo servidor que PhantomSDR-Plus.

> **Importante:** `freedv_rx` del repositorio codec2 **no** admite RADEV1. La cadena de decodificación de RADE reside por completo en el repositorio independiente `radae` de David Rowe (VK5DGR). No intente usar `freedv_rx` de codec2 para RADE.

Cuando selecciona RADE en el navegador:

1. El frontend fija la demodulación subyacente en USB o LSB: el servidor en C++ demodula la señal BLU con normalidad.
2. El PCM demodulado sin procesar se toma en `audio.js` **antes** de cualquier silenciado o puerta de squelch: `radae_rxe.py` necesita una entrada continua para mantener el sincronismo de trama.
3. Cada bloque de PCM se rellena con ceros para pasar de f32 real a f32 complejo (real + 0.0 imaginario): eso es lo que `radae_rxe.py` espera en su entrada estándar.
4. El sidecar canaliza esas muestras hacia `radae_rxe.py`, que produce características de vocoder.
5. `lpcnet_demo -fargan-synthesis` convierte las características en voz s16 a 16000 Hz.
6. El sidecar convierte s16 → f32 y lo devuelve al navegador en tramas binarias de WebSocket.
7. El navegador reproduce la voz decodificada mediante la Web Audio API a 16000 Hz.

El servidor en C++ (`spectrumserver.cpp`) no se modifica en absoluto.

---

## Descripción de la arquitectura

```
┌────────────────────────────────────────────────────────────────────┐
│  Browser                                                           │
│                                                                    │
│  Decoder → "RADE v1 — RADEL (LSB)" / "RADEU (USB)"               │
│       │                                                            │
│  audio.js ── demod cmd (LSB/USB) ──────────► C++ spectrumserver   │
│       │                                              │             │
│       │  raw SSB PCM @ audioOutputSps ◄─────────────┘             │
│       │  (tapped before mute gate, zero-padded to complex f32)     │
│       │                                                            │
│       │  binary WebSocket ──► ws://host:9000/rade                       │
│       ▼                                                            │
├────────────────────────────────────────────────────────────────────┤
│  rade_helper.py  (port 9012)                                       │
│                                                                    │
│  resample to 8000 Hz if needed                                     │
│  zero-pad real f32 → complex f32 pairs                             │
│       │ stdin pipe                                                  │
│       ▼                                                            │
│  radae_rxe.py  --model_name model19_check3/.../checkpoint_100.pth  │
│       │ stdout pipe (vocoder features f32)                         │
│       ▼                                                            │
│  lpcnet_demo  -fargan-synthesis  -  -                              │
│       │ stdout (s16 PCM @ 16000 Hz)                                │
│       │ converted → f32 by sidecar                                 │
│       │ binary WebSocket frames ──► browser                        │
│       ▼                                                            │
├────────────────────────────────────────────────────────────────────┤
│  Browser                                                           │
│                                                                    │
│  _radePlayPCM() → AudioContext.createBuffer(16000 Hz) → speaker   │
└────────────────────────────────────────────────────────────────────┘
```

---

## RADEL frente a RADEU

RADE v1 siempre se transmite por BLU. FreeDV trabaja RADE **en USB en todas las bandas**, así que RADEU es también aquí la opción por defecto; RADEL se mantiene para las estaciones que aún transmiten en LSB. En USB el mismo canal queda 3 kHz más abajo en el dial que en LSB (7177 kHz LSB = 7174 kHz USB); los marcadores FreeDV de la cascada usan las frecuencias USB.

| Modo  | Banda lateral | Usar en las bandas                       |
|-------|---------------|------------------------------------------|
| RADEU | USB           | todas las bandas — por defecto          |
| RADEL | LSB           | solo para una estación que aún transmite en LSB |

---

## RADE V2 — RADE2

**RADE V2** es la nueva forma de onda de FreeDV 3.0: unos 800 Hz de ancho en lugar de 1500 Hz, sin símbolos piloto y unos 3 dB más sensible con SNR bajo. Es un modo estable de FreeDV. PhantomSDR-Plus la decodifica junto a RADE V1:

| Botón | Versión | Banda lateral | Filtro |
|---|---|---|---|
| **RADE2** | RADE V2 | USB en todas las bandas | 1040–1930 Hz |
| **RADE1** (RADEU / RADEL) | RADE V1 | USB / LSB | 700–2200 Hz |

V2 se decodifica en el servidor con el port en C de FreeDV, **rade_c** (`rade_rx_iq --v2` y su propio `lpcnet_demo`), compilado en su propia carpeta `~/rade_c`, de modo que la instalación de V1 en `~/radae` nunca se toca. `./install_rade.sh` lo descarga y lo compila (paso «rade_c (RADE V2)»); si ese paso falla, solo avisa, y RADE V1 se instala igualmente. `rade_helper.py` usa rade_c desde la siguiente conexión RADE2 —no hace falta reiniciar— y sin él RADE2 indica al oyente «RADE V2 is not installed on this station yet». Una decodificación V2 cuesta alrededor del 1 % de un núcleo de CPU por oyente (V1: alrededor del 70–80 %).

**En el aire**

- Sintonice a menos de unos **±30 Hz** de la frecuencia de la estación. A una portadora de distancia (unos 30–90 Hz) V2 no engancha; el panel indica *V2 signal ~62 Hz off — tune up* (o *down*) con un botón **▲ Tune up 62 Hz** / **▼ Tune down 62 Hz** que mueve el dial, y /mobile muestra lo mismo en su línea de estado de RADE. El aviso solo aparece cuando el decodificador lo informa de forma constante durante unos 2 segundos — nunca con RADE V1 ni con voz normal. Necesita rade_c del 17 de noviembre de 2026 o posterior.
- Cada pasada empieza con **2–3 s de retraso**: mientras V2 se engancha guarda la señal y luego reproduce el principio de la pasada.
- Por debajo de unos **−2 dB de SNR** el audio de V2 se silencia y el panel muestra «Searching for signal…», salvo que los últimos 2 segundos parezcan V2 real (el decodificador ve su señal la mayor parte del tiempo y su estimación de frecuencia se mantiene estable); entonces suena hasta unos **−6 dB**. En frecuencias de fonía LSB concurridas escuchadas en USB (40 m), V2 puede engancharse en voces normales y reproducir un sonido ininteligible; esas nunca parecen estables, así que siguen silenciadas. `RADE_V2_MIN_SNR` y `RADE_V2_WEAK_SNR` fijan los dos umbrales.
- Entre pasadas el panel vuelve a «Searching for signal…».

**Para poner al día el decodificador**, ejecute `./update_rade.sh` —o pulse **⬆ SOFTWARE UPDATE… → Update…** en el Dashboard del panel de administración—; las nuevas conexiones RADE2 usarán entonces la nueva versión. Descarga y compila el último rade_c de FreeDV, conserva el decodificador que funcionaba (y lo repone si el nuevo no compila) y recompila la página web; el servidor no se recompila y no se reinicia ningún receptor. `./update_rade.sh --revert` (o **⬆ SOFTWARE UPDATE… → Go Back…**) vuelve al decodificador que reemplazó la última actualización. La misma actualización trae antes las correcciones de rade_c: la actualización del 17 de noviembre de 2026 añadió el aviso de sintonía e impide que V2 enganche una estación a una portadora de distancia. `install_rade.sh` y `update_rade.sh` también incorporan al decodificador el propio código de indicativos de FreeDV (`rade_c-patches/rade-v2-text.patch`), para que el panel RADE y FreeDV Reporter muestren los indicativos de las estaciones V2. El parche se retira antes de actualizar el código de FreeDV y se vuelve a aplicar antes de compilar; si un rade_c más nuevo ya no encaja con él, el decodificador se compila sin él y V2 sigue decodificando, sin indicativos.

---

## Requisitos previos

| Requisito | Versión | Notas |
|---|---|---|
| PhantomSDR-Plus | cualquiera | con frontend Vite/Svelte |
| Linux | Ubuntu 24.04+ / Debian Bookworm+ | probado |
| Python | 3.8+ | para `rade_helper.py` y `radae_rxe.py` |
| repositorio radae | último master | aporta `radae_rxe.py` y `lpcnet_demo` |
| cmake | 3.10+ | para compilar `lpcnet_demo` desde radae |
| PyTorch | 2.0+ | lo requiere `radae_rxe.py` |
| Node.js | 16+ | para `npm run build` |
| websockets (Python) | 10–16+ | `pip3 install websockets` — todas las versiones admitidas |
| matplotlib | cualquiera | lo requiere `radae_rxe.py` al importarse |
| numpy | 1.23+ | obligatorio; también habilita el remuestreo |
| scipy | cualquiera | opcional, habilita un remuestreo preciso |

---

## Control del sidecar

**Normalmente no necesita un script de control aparte para RADE.** Los lanzadores del receptor (`start-rx888mk2.sh`, `start-airspyhf.sh`, `start-rtl.sh`, `start-rsp1a.sh`, `start-fobos-hf.sh`, `start-fobos.sh`, `start-hackrf.sh`) arrancan el sidecar por sí mismos en cuanto se confirma que el servidor está en marcha, lo reinician si termina e informan de su estado en el resumen final — `✔ RADE sidecar running`, o una nota `·` que explica por qué no se activó (no instalado, `RADE_ENABLED=0`, o sin `python3`). `./stop-websdr.sh` lo detiene junto con el servidor. Para ejecutar el servidor sin RADE, arránquelo con `RADE_ENABLED=0`.

`rade.sh` se mantiene para uso autónomo: ejecutar el sidecar sin el lanzador de PhantomSDR-Plus, o probarlo por separado:

```bash
chmod +x ~/PhantomSDR-Plus/rade.sh
cd ~/PhantomSDR-Plus
./rade.sh start      # start sidecar with self-restarting watchdog
./rade.sh stop       # stop sidecar + watchdog + all lpcnet_demo children
./rade.sh restart    # stop then start cleanly
./rade.sh status     # show running / stopped + process info
```

La actividad del sidecar se registra en `~/PhantomSDR-Plus/rade.log`:

```bash
tail -f ~/PhantomSDR-Plus/rade.log
```

> **No mezcle ambos con el servidor en marcha.** Si el vigilante de un lanzador está activo, devolverá el sidecar en unos cinco segundos, de modo que `./rade.sh stop` parecerá haber fallado. Para detener RADE con el servidor en marcha, arranque el servidor con `RADE_ENABLED=0` o detenga todo con `./stop-websdr.sh`.

> Si ejecuta `rade.sh` de forma autónoma, **use siempre `./rade.sh stop`**: un simple `pkill -f rade_helper.py` no vence a su propio vigilante, que reengendra el proceso en 3 segundos.

---

## El puerto 9012

El sidecar escucha en el puerto TCP **9012**, solo dentro del ordenador. El navegador lo alcanza a través de `proxy.py` como `/rade` en el puerto público 9000, así que no hay que abrir ningún otro puerto en el router ni en el cortafuegos.

```bash
# Is the sidecar listening?
ss -tlnp | grep 9012
```

---

## Usar RADE en el navegador

1. Abra su interfaz web de PhantomSDR-Plus
2. Busque estaciones activas en **[qso.freedv.org](https://qso.freedv.org)**
3. Sintonice la frecuencia de dial de la estación
4. En **Decoder Options**, seleccione:
   - **RADE v2 · RADE2** para RADE V2, USB en todas las bandas
   - **RADE v1 — RADEU (USB)** en todas las bandas (la opción habitual)
   - **RADE v1 — RADEL (LSB)** solo para una estación que aún transmite en LSB
5. Haga clic en **Decoder: ON**

### El botón RADE1 (una pulsación)

Los pasos 4 y 5 pueden sustituirse por una sola pulsación. El botón **RADE1** lo hace para ambas bandas laterales: la primera pulsación inicia RADE V1 en USB (el botón muestra *RADE1 U*), la segunda lo pasa a LSB (*RADE1 L*), la tercera lo apaga. Está en tres lugares:

- junto al encabezado **Mode** del panel principal;
- dentro de la ventana emergente **Modes**;
- dentro de la ventana emergente **Bands**.

Al pulsar uno de ellos se selecciona el decodificador, se pone el decodificador en ON, se cierra la ventana emergente desde la que se pulsó y el panel de RADE se desplaza hasta quedar visible. El botón se pone azul mientras RADE funciona. **Pulse el mismo botón otra vez para detener RADE**: el panel se cierra y el modo y el paso de banda vuelven a su valor tal como se describe más abajo. Los botones, el desplegable **Decoder Options** y el botón ON/OFF comparten el mismo estado.

Un botón **RADE2** está antes de RADE1 en los mismos tres lugares (y un botón RADE2 en `/mobile`); inicia RADE V2 en USB — consulte [RADE V2 — RADE2](#rade-v2--rade2).

Si elige otro modo mientras RADE funciona — un botón de modo (LSB, USB, AM, FM, CW …), la ventana Modes o las teclas **l**, **u**, **a**, **q** y **f** — RADE se apaga, como si volviera a pulsar su botón, y el receptor pasa al modo elegido. Otro botón RADE sigue cambiando entre los decodificadores RADE, y los cambios de modo que la página hace por sí sola (el plan de banda al sintonizar, un enlace) dejan RADE funcionando.

### FreeDV Reporter

**📡 FreeDV Reporter** en el panel RADE abre una lista en directo de las estaciones FreeDV de la banda en la que está sintonizado (desde qso.freedv.org): indicativo, locator, frecuencia, si transmiten, su modo — **RADEV1** o **RADEV2** — y a quién escucharon por última vez. Un pequeño **USB** o **LSB** tras la frecuencia es la banda lateral que informa el propio FreeDV de la estación; solo lo envían las versiones recientes de FreeDV con control del equipo.

Haga clic en la frecuencia de una estación para sintonizarla. Con RADE activo, el decodificador sigue a la estación: una estación **RADEV2** inicia **RADE2**; una estación **RADEV1** inicia **RADE1** en la banda lateral que informa o, si no informa ninguna, en USB. Una estación que aún no ha transmitido deja RADE2 activo si lo está.

### Indicativos oídos

FreeDV envía el indicativo del operador con cada pasada: RADE V1 al final de la pasada, RADE V2 cada pocos segundos durante ella. El decodificador lo lee y el panel RADE muestra los cinco últimos bajo su línea de estado como **Heard VK5KVA · 12 dB · 19:21 UTC**, el más reciente primero. Un indicativo solo aparece cuando se decodifica sin errores, así que con una señal débil o con desvanecimientos algunas pasadas no traen ninguno. Los indicativos de RADE V2 necesitan el decodificador V2 de la estación compilado con el código de indicativos de FreeDV (véase [RADE V2](#rade-v2--rade2)).

### Estados del indicador del panel

| Indicador | Significado |
|---|---|
| 🔴 Rojo — «Connecting to sidecar…» | Puerto 9012 inalcanzable o sidecar detenido |
| 🟡 Amarillo — «Searching for signal…» | Sidecar conectado, aún sin trama RADE detectada |
| 🟡 Amarillo — «V2 signal ~62 Hz off — tune up / down» | Solo RADE V2: una estación V2 a una portadora de distancia; el botón **▲ / ▼ 62 Hz** resintoniza |
| 🟢 Verde — «Synced · SNR x.x dB» | Decodificando: se está reproduciendo la voz |

### Cuando desactiva el decodificador

El modo y el paso de banda vuelven automáticamente al valor correcto por defecto para la frecuencia actual, según se define en `bands-config.js`, igual que con FAX, NAVTEX y FSK.

---

## FreeDV Reporter, solo recepción

La estación puede aparecer en [FreeDV Reporter](https://qso.freedv.org) como estación de **solo recepción**, para que los operadores de FreeDV vean que se les oye allí:

- **Una fila por frecuencia.** Cada frecuencia en la que los oyentes usan un decodificador RADE tiene su propia fila, con el indicativo y el locator de la estación; los oyentes a menos de 300 Hz entre sí comparten fila. Como máximo **4 filas**: si se usan más frecuencias, aparecen las que tienen más oyentes.
- Una fila aparece cuando un oyente lleva **10 segundos** en una frecuencia y desaparece **30 segundos** después de que su último oyente se vaya o sintonice otra cosa.
- Cada fila informa de lo que oyen sus decodificadores: el modo (**RADEV1** o **RADEV2**), la SNR y los indicativos leídos de las pasadas (véase [Indicativos oídos](#indicativos-oídos)). Su mensaje es *PhantomSDR-Plus WebSDR, receive only* y su software *PhantomSDR-Plus* con la versión.
- No se informa nada de los oyentes: ni direcciones, ni nombres, ni cantidades.
- En la lista **FreeDV Reporter** de la ventana RADE, las filas propias de esta estación se resaltan en azul claro con la etiqueta *this receiver* junto al indicativo (los lectores de pantalla también dicen *this receiver*) y van primero, por encima de las estaciones que transmiten. Una radio del sysop con el mismo indicativo no se marca.

**Cómo activarlo.** Viene **desactivado**. En el **Dashboard** del panel de administración, tarjeta **SYSTEM HEALTH**, marque **FreeDV Reporter, receive only** bajo las líneas de RADE; la línea de debajo dice entonces *on as SV1ABC KM17VX - listed while listeners decode RADE* o qué frecuencias aparecen. Al desmarcarlo, todas las filas desaparecen en pocos segundos. El ajuste se guarda en `admin_config.json` (`"freedv_reporter": true`).

**Qué necesita:**

- `siteCallsign` (o un indicativo en `siteSysop`) y `siteGridSquare` en `frontend/site_information.json`; el locator se envía con 6 caracteres.
- El sidecar de RADE (`rade_helper.py`, véase [Control del sidecar](#control-del-sidecar)): mantiene las conexiones con qso.freedv.org, así que la estación necesita acceso https saliente.
- Para los indicativos de RADE V2, el decodificador V2 compilado con el parche de indicativos: `./update_rade.sh` (o **⬆ SOFTWARE UPDATE… → Update…**) lo añade. Los indicativos de RADE V1 no necesitan nada más.

Cuando se abre una fila, `rade.log` dice `[FreeDV Reporter] listed as SV1ABC, receive only, on 14.2360 MHz`.

---

## NORA V2

**NORA V2** es una voz digital neuronal de Pieter Ibelings, N4IP ([github.com/ibelinp/nora-vocoder](https://github.com/ibelinp/nora-vocoder), licencia MIT). Transporta la voz en menos de 1 kHz en USB, entre unos 1,1 y 1,9 kHz por encima del dial, y sigue decodificando con señales débiles. A diferencia de RADE se decodifica **en el navegador del oyente**: la página carga el decodificador del autor, compilado para la web, con sus pesos (unos 7 MB, se cargan una vez y luego el navegador los guarda). La estación no necesita instalar nada para ella, y decodifica sin el sidecar de RADE.

- **Iniciarla.** Pulse **NORA**, el tercero de los seis botones junto al encabezado **Mode** (después de **PACE**, antes de **MOND**, **RADE2** y **RADE1**, también en la ventana emergente **Modes**), o elija **Nora v2** en la lista **Decoder**, después de DRM. En `/mobile` es el chip **NORA**. Otro de los cinco botones cambia directamente a ese decodificador; cualquier otro modo apaga NORA.
- **Sintonía.** Sintonice la frecuencia de la estación (en 40 m, 7,177 MHz). El decodificador encuentra una estación hasta unos 150 Hz desviada.
- **El panel** muestra *Decoder OK* cuando el decodificador está cargado y *Frame Sync* mientras oye una señal NORA, con la relación señal/ruido, el desvío de frecuencia y los indicativos oídos (los cinco últimos, con locator, SNR y hora UTC). Los lectores de pantalla dicen cuándo se encuentra o se pierde una señal y leen cada indicativo.
- **Sonido.** Mientras NORA funciona, el único sonido es la voz decodificada: el audio propio del receptor se silencia, como con RADE. De la antena al oído NORA añade unos 0,6 s.
- **Audio sin pérdidas.** Todos los decodificadores de voz digital (RADE V1, RADE V2, NORA V2, Mondrian y PACE V1) reciben FLAC sin pérdidas, nunca Opus. Mientras uno funciona, la página indica al servidor que no acepta Opus, y el servidor mantiene a ese oyente en FLAC, también en una estación cuyo `audio_compression` es `"opus"`; mientras tanto, C-QUAM no puede pasarlo a Opus. Cuando el decodificador se detiene, el oyente vuelve al ajuste de la estación. No hay nada que configurar.

### NORA Map

**NORA Map** en el panel NORA abre una lista en directo de las estaciones del [mapa NORA](https://hamdv.rfcake.com) (hamdv.rfcake.com, del autor de NORA) en la banda sintonizada: indicativo, locator, frecuencia, si transmiten, su modo y a quién oyeron por última vez. **RADE too**, marcada por defecto, añade las estaciones RADE que muestra el mapa. Haga clic en la frecuencia de una estación para sintonizarla: una estación NORA mantiene NORA, una estación RADE inicia su decodificador RADE. **open in tab** abre el propio mapa. El proxy de la estación obtiene la lista para todos los oyentes a la vez, cada 10 segundos (`/nora-map.json`).

### Mapa NORA, solo recepción

Como en FreeDV Reporter (consulte [FreeDV Reporter, solo recepción](#freedv-reporter-solo-recepción)), la estación puede aparecer en el mapa NORA como estación de **solo recepción**: una fila por cada frecuencia donde haya oyentes con NORA V2 (los oyentes a menos de 300 Hz comparten fila, como máximo 4 filas), con el modo **NORAV2**, la relación señal/ruido y los indicativos oídos. Una fila aparece cuando un oyente lleva 10 segundos en una frecuencia y desaparece 30 segundos después de que se vaya el último. No se informa nada sobre los oyentes. En la lista **NORA Map** las filas de la propia estación se resaltan con la etiqueta *this receiver* y van primero, y el panel NORA avisa al oyente de que lo que oye el decodificador se muestra en el mapa.

**Activarla.** Está **desactivada** por defecto y es independiente de FreeDV Reporter: NORA nunca se envía a FreeDV Reporter, y marcar FreeDV Reporter no pone la estación en el mapa NORA. En el **Dashboard** del panel de administración, en **SYSTEM HEALTH**, marque **NORA map (hamdv.rfcake.com), receive only**; la línea de debajo dice *on as SV1ABC KM17VX - listed while listeners decode NORA V2*, o qué frecuencias aparecen. El ajuste se guarda en `admin_config.json` (`"nora_reporter": true`).

**Qué necesita:** `siteCallsign` y `siteGridSquare`, como FreeDV Reporter, y el sidecar de RADE en marcha. El navegador dice al sidecar lo que oye su decodificador, y el sidecar solo informa de oyentes que la propia lista de oyentes de la estación muestra en NORA V2. Un oyente que ya tenía NORA en marcha cuando se activó pulsa **NORA** otra vez. Cuando se abre una fila, `rade.log` dice `[NORA map] listed as SV1ABC, receive only, on 7.1770 MHz`.

---

## Mondrian

**Mondrian** es el modo de voz digital neuronal más ancho del mismo autor, Pieter Ibelings, N4IP ([github.com/ibelinp/mondrian-vocoder](https://github.com/ibelinp/mondrian-vocoder), licencia MIT): una señal de 2,3 kHz en USB, entre 350 y 2650 Hz por encima del dial, que suena mejor que NORA cuando hay espacio y buena señal. Como NORA V2 se decodifica **en el navegador del oyente**, con los pesos **Mondrian Lite** del autor (3,2 MB, se cargan una vez y luego el navegador los guarda). Lite recibe la misma señal que Mondrian completo, de estaciones completas y Lite por igual, con una cuarta parte del cálculo, así que va al día en ordenadores y teléfonos corrientes; los pesos completos de 15 MB solo iban unas tres veces más rápido que el tiempo real en un PC rápido. La estación no necesita instalar nada para él.

- **Iniciarlo.** Pulse **MOND**, el cuarto de los seis botones junto al encabezado **Mode** (después de **PACE** y **NORA**, también en la ventana emergente **Modes**), o elija **Mondrian** en la lista **Decoder**, después de Nora v2. En `/mobile` es el chip **MOND**. El modo bajo la frecuencia dice **MOND** (USB, 150–2850 Hz).
- **Sintonía.** Sintonice la frecuencia de la estación; el decodificador encuentra una estación hasta unos 200 Hz desviada.
- **El panel** es la ventana de NORA, con el título *Mondrian*, con los mismos indicadores, SNR, desvío e indicativos oídos. Mondrian, NORA y RADE no se decodifican entre sí: ambos extremos deben usar el mismo modo.
- **NORA Map y aparición en el mapa.** La lista **NORA Map** muestra también las estaciones Mondrian, y un clic en una inicia Mondrian. Con **NORA map (hamdv.rfcake.com), receive only** activado, la estación aparece también para los oyentes que decodifican Mondrian, con el modo **MONDRIAN1**. Mondrian nunca se envía a FreeDV Reporter.
- **Portadoras y crujidos de estática (1 de enero de 2027).** El decodificador es la versión del autor del 1 de enero de 2027: encuentra portadoras constantes sobre la señal (una emisora de radiodifusión, alguien que sintoniza) y quita hasta cuatro a la vez, y limita los crujidos de estática. En una prueba con dos portadoras fuertes sobre una señal Mondrian, el decodificador antiguo se enganchaba solo entre una quinta y una tercera parte del tiempo y no leía ningún indicativo; el nuevo conservó toda la voz y el indicativo. La señal y los pesos no cambian, así que las estaciones antiguas y nuevas funcionan juntas.

---

## PACE V1

**PACE V1** es el modo de voz digital neuronal más nuevo del mismo autor, Pieter Ibelings, N4IP ([github.com/ibelinp/pace-vocoder](https://github.com/ibelinp/pace-vocoder), licencia MIT), hecho para señales débiles: una sola portadora de solo 600 Hz de ancho, de 1200 a 1800 Hz por encima del dial en USB. En las pruebas del autor pasan la mayoría de las palabras a −8 dB, donde NORA V2 y RADE V2 pierden muchas; con señales fuertes NORA V2 suena algo mejor y tiene menos retardo. Como NORA V2, se decodifica **en el navegador del oyente**, con los pesos del autor (6,9 MB, se cargan una vez y luego los guarda el navegador). La estación no necesita instalar nada para ello.

- **Iniciarlo.** Pulse **PACE**, el segundo de los seis botones junto al encabezado **Mode** (después de **AUTO**, antes de **NORA**, también en la ventana emergente **Modes**), o elija **PACE v1** en la lista **Decoder**, antes de Nora v2. En `/mobile` es el chip **PACE**. El modo bajo la frecuencia indica **PACE** (USB, 1100–1900 Hz).
- **Sintonía.** Sintonice la frecuencia de dial de la estación; el decodificador encuentra una estación hasta unos 50 Hz desviada, así que sintonice con más cuidado que para NORA.
- **El panel** es la ventana de NORA, con el título *PACE V1*, con las mismas luces, SNR, desviación e indicativos oídos (PACE envía el indicativo al principio y al final de cada pasada y en las pausas). El autor mide unos 0,84 s de la boca al oído. PACE, NORA, Mondrian y RADE no se decodifican entre sí: ambos extremos deben usar el mismo modo.
- **NORA Map y la aparición en el mapa.** La lista **NORA Map** muestra también las estaciones PACE, y un clic en una inicia PACE. Con **NORA map (hamdv.rfcake.com), receive only** activado, la estación también aparece para los oyentes que decodifican PACE, con el modo **PACEV1**. PACE nunca se envía a FreeDV Reporter.
- **Versión 1.0.4 (1 de enero de 2027).** Menos cortes tras audio perdido (una tarjeta de sonido o un ordenador ocupado que pierde o añade unos milisegundos), con ecos fuertes y cuando un filtro de recepción recorta la señal. El autor pide un filtro de recepción que conserve al menos de 1100 a 1900 Hz; el botón **PACE** ajusta exactamente eso, así que si estrecha la banda de paso a mano, no entre dentro de ese margen. La señal y los pesos no cambian.

---

## AUTO

**AUTO** encuentra por usted el modo de voz digital. Es el primero de los seis botones junto al encabezado **Mode** (antes de **PACE**, también en la ventana emergente **Modes**); en `/mobile` es el chip **AUTO** antes de **PACE**. Mientras está activo, la página mira las estaciones notificadas cerca de la frecuencia y pone en marcha ella misma el decodificador adecuado.

- **Dónde mira.** En el **NORA map** (hamdv.rfcake.com) y en **FreeDV Reporter**; `/mobile` usa solo el NORA map. Una estación cuenta si está notificada a menos de 300 Hz de la frecuencia y su fila del mapa se actualizó en los últimos 15 minutos. AUTO mira cada 10 segundos y otra vez justo después de cada resintonía.
- **A qué estación sigue.** Primero a una estación que transmite ahora, después a la que transmitió más recientemente, después a una radio puesta en un modo (gana la fila actualizada en último lugar) y después a lo que decodifica allí un oyente. Se omite la fila de solo recepción de este receptor. Cuando las estaciones cambian de modo, AUTO sigue unos 10–15 segundos después de que el mapa muestre el cambio.
- **Qué hace.** Pone en marcha el decodificador de ese modo (PACE V1, NORA V2, Mondrian, RADE V2, o RADE V1 en la banda lateral que notifica la estación) con su modo y su paso de banda, y sintoniza la frecuencia notificada de la estación. Si sintoniza a mano a menos de 300 Hz de la estación, AUTO devuelve la frecuencia a ella más o menos un segundo después de que deje de girar; más lejos, sigue lo que se notifique allí.
- **Nada notificado.** Se mantiene el decodificador que funciona y el botón se vuelve ámbar. El receptor pasa a USB, la banda lateral de todos los modos de voz digital (por debajo de 10 MHz la LSB habitual de la banda dejaría una estación USB fuera del filtro).
- **Una estación algo fuera de frecuencia.** PACE, NORA V2 y Mondrian miden el desplazamiento de la estación. A partir de 20 Hz, AUTO mueve solo el receptor sobre la estación durante ese cambio: la sintonía y la frecuencia mostrada se quedan donde están, y el receptor vuelve a la sintonía en cuanto termina el cambio. Los desplazamientos menores los corrigen los propios decodificadores. Una estación RADE V2 desplazada una portadora (unos 62 Hz), en la que RADE V2 no se engancha, se recibe 62 Hz más allá hasta que se engancha y durante el resto de su cambio. RADE V1, y RADE V2 una vez enganchado, corrigen solos su desplazamiento.
- **Los modos que esta página no decodifica** (ESCHER, 700D) se indican en el texto emergente del botón, y el decodificador se deja como está.
- **Apagarlo.** Pulse de nuevo **AUTO**: el decodificador sigue funcionando y, si AUTO había puesto USB, vuelve el modo propio de la banda. Si pulsa usted uno de los botones de voz, AUTO también se apaga.
- **Texto emergente y lectores de pantalla.** El texto emergente indica la estación, dónde se notificó y cualquier desplazamiento de recepción; los lectores de pantalla oyen cada elección, cada sintonía y cada desplazamiento, con el indicativo deletreado.

---

## Verificación y depuración

### ¿Está funcionando el sidecar?

```bash
ps aux | grep rade_helper | grep -v grep
ss -tlnp | grep 9012
```

### Observar la actividad en directo

```bash
tail -f ~/PhantomSDR-Plus/rade.log
```

Cuando se conecta un navegador:
```
[RADE] client connected: x.x.x.x:XXXXX
[RADE] x.x.x.x:XXXXX  sps=12000 sideband=LSB
[RADE] x.x.x.x:XXXXX spawning pipeline (torch_threads=1)
```

### Consola del navegador (F12)

```
[RADE] ▶ ENABLED LSB @ 12000 Hz → helper ws://localhost:9000/rade
```
Bien: el WebSocket se ha abierto. El valor en Hz coincide con el `audioOutputSps` de su servidor (normalmente 8000-12000 Hz).

```
[RADE] sidecar socket error
```
El sidecar no es accesible — compruebe que está en marcha (`ss -tlnp | grep 9012`) y que `proxy.py` está en marcha.

---

## Variables de entorno

| Variable | Por defecto | Descripción |
|---|---|---|
| `RADE_HELPER_PORT` | `9012` | Puerto TCP en el que escucha el sidecar |
| `RADE_HELPER_HOST` | `0.0.0.0` | Dirección de enlace (`127.0.0.1` si está tras un proxy) |
| `RADAE_DIR` | `~/radae` | Raíz del repositorio radae |
| `RADE_MODEL` | `RADAE_DIR/model19_check3/checkpoints/checkpoint_epoch_100.pth` | Pesos del modelo |
| `LPCNET_DEMO` | `RADAE_DIR/build/src/lpcnet_demo` | Binario lpcnet_demo |
| `RADE_AUXDATA` | `1` | Póngalo a `0` para pasar `--noauxdata` a `radae_rxe.py` |
| `RADE_TORCH_THREADS` | `1` | Hilos de PyTorch/OpenBLAS por instancia de `radae_rxe.py`: limita el uso de CPU |
| `RADE_PIN_CORES` | `1` | Fija cada cadena de decodificación a su propio conjunto de núcleos; `0` desactiva la fijación |
| `RADE_CORES_PER_CLIENT` | `2` | Núcleos asignados por cliente cuando la fijación está activa |
| `RADE_C_DIR` | `~/rade_c` | Raíz de rade_c (RADE V2) |
| `RADE_C_RX` | `RADE_C_DIR/build/src/rade_rx_iq` (`radae_rx`) | Programa receptor de rade_c |
| `RADE_C_LPCNET` | `RADE_C_DIR/build/src/lpcnet_demo` | El lpcnet_demo propio de rade_c |
| `RADE_V2_MIN_SNR` | `-2` | Por debajo de este SNR (dB) el audio de V2 se silencia |
| `RADE_V2_WEAK_SNR` | `-6` | Hasta este SNR (dB) V2 sigue sonando mientras la señal parezca V2 real; póngalo en `RADE_V2_MIN_SNR` o más para desactivarlo |
| `RADE_V2_TARGET_DB` | `-16` | Nivel hacia el que se lleva la voz de V2, en dBFS (`0` = desactivado) |

---

## Resolución de problemas

### Cartel rojo — «Sidecar not reachable»

```bash
# Is sidecar running?
ps aux | grep rade_helper | grep -v grep

# Start it manually for testing
python3 ~/PhantomSDR-Plus/rade_helper.py &
```

---

### `lpcnet_demo: No such file or directory`

La compilación de radae no llegó a completarse. Vuelva a compilar:

```bash
cd ~/radae/build
cmake .. && make -j$(nproc)
ls src/lpcnet_demo     # should exist now
```

---

### Indicador amarillo — «Searching for signal» — nunca sincroniza

- Confirme la banda lateral: RADEU (USB) en todas las bandas; RADEL solo si la estación transmite en LSB (su entrada en FreeDV Reporter muestra LSB)
- Consulte [qso.freedv.org](https://qso.freedv.org) para confirmar que hay una estación transmitiendo en ese momento
- RADE v1 usa 30 portadoras en 1500 Hz de ancho de banda: aparece como un grupo compacto en la cascada
- Deje hasta 1,5 segundos para la adquisición
- RADE2: si el panel indica *V2 signal ~62 Hz off*, pulse su botón **▲ / ▼ 62 Hz** (o resintonice unos 62 Hz)

---

### Varios usuarios simultáneos

Cada conexión de navegador genera su propio par independiente `radae_rxe.py` + `lpcnet_demo`, de modo que cada usuario puede sintonizar libremente una frecuencia distinta.

Por defecto, `radae_rxe.py` usa **todos los núcleos de CPU disponibles** para las operaciones matriciales de PyTorch, lo que provoca un uso de CPU del ~900 % por instancia. `rade_helper.py` lo limita con dos optimizaciones:

1. `OMP_NUM_THREADS=1` (y los equivalentes de MKL/OpenBLAS): limita PyTorch a 1 hilo
2. Funciones de conversión de audio vectorizadas con numpy: eliminan la sobrecarga de los bucles de Python

Resultado: cada instancia usa aproximadamente el **8-10 %** de un núcleo, suficiente para decodificar RADE en tiempo real. Si oye cortes de audio, suba a 2 hilos:

```bash
RADE_TORCH_THREADS=2 ./start-rx888mk2.sh     # or your receiver's launcher
# standalone: RADE_TORCH_THREADS=2 ./rade.sh restart
```

| Usuarios de RADE simultáneos | CPU aproximada |
|---|---|
| 1 | ~9 % |
| 5 | ~45 % |
| 10 | ~90 % |
| 20 | ~180 % |

En un i5-12450H (12 hilos) con spectrumserver usando ~42 % y rx888_stream ~11 %, dispone de aproximadamente un **1000 % de margen**, suficiente para **más de 20 usuarios simultáneos** de RADE antes de que la CPU sea un problema.

---

## Actualizar RADE v1

**Para actualizar RADE, ejecute de nuevo `./install_rade.sh`.** Descarga lo último de radae y rade_c, los recompila y reinicia el sidecar; el receptor no necesita reiniciarse. Para el decodificador RADE V2 solo, basta `./update_rade.sh` (o **⬆ SOFTWARE UPDATE… → Update…** en el panel de administración): no pregunta nada y no necesita sudo.

---

*Desarrollado y probado en PhantomSDR-Plus (fork sv1btl/PhantomSDR-Plus) con un RX-888 MK2 en Ubuntu 24.04. El servidor en C++ no se modifica.*

*RADE lo desarrollan David Rowe VK5DGR y el equipo de FreeDV.* *Véase [freedv.org/radio-autoencoder](https://freedv.org/radio-autoencoder).*

---

### Desinstalación completa y reinstalación limpia

Este es el desmontaje completo antes de volver a ejecutar install_rade.sh:
1. Detener el sidecar cd ~/PhantomSDR-Plus && ./rade.sh stop
2. Eliminar el repositorio radae y la compilación rm -rf ~/radae
3. Eliminar torch (instalado en el directorio local del usuario) pip3 uninstall -y torch rm -rf ~/.local/lib/python3.11/site-packages/torch*
4. Eliminar los paquetes de Python de apt (opcional: omítalo si los usan otros programas) sudo apt-get remove -y python3-numpy python3-scipy python3-matplotlib python3-websockets sudo apt-get autoremove -y
5. Comprobar que no queda nada python3 -c "import torch" 2>&1        # should say ModuleNotFoundError ls ~/radae 2>&1                        # should say No such file or directory
6. Instalación limpia chmod +x ~/PhantomSDR-Plus/install_rade.sh ~/PhantomSDR-Plus/install_rade.sh
