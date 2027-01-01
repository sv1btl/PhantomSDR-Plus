# PhantomSDR-Plus — Guía

Esta guía reúne en un documento imprimible lo que más necesitan un sysop y un oyente: cómo instalar, configurar y hacer funcionar una estación, cómo usar el panel de administración, cómo escuchar con la página del receptor y sus decodificadores, y qué hacer cuando algo falla. Cada tema termina con un enlace al capítulo completo en GitHub, donde están todos los detalles.

Los ejemplos usan los puertos que propone `install.sh`: **9000** para la página pública, **9001** para el receptor principal, **9002** y siguientes para otros receptores, **9010** para el panel de administración. Su estación puede usar otros.

## 1. Qué es PhantomSDR-Plus

PhantomSDR-Plus convierte un ordenador con un receptor SDR en un **WebSDR** público: muchos oyentes, cada uno en su propio navegador, sintonizan el mismo receptor de forma independiente, con cascada en directo, audio en todos los modos habituales y más de treinta decodificadores dentro de la página. El oyente no tiene que instalar nada; basta un navegador en un ordenador, una tableta o un móvil.

La estación funciona en Linux. El programa del receptor (`spectrumserver`) toma las muestras del SDR, calcula la cascada para todos y demodula el audio de cada oyente por separado. A su alrededor hay un pequeño proxy web (`proxy.py`) que da a toda la estación un único puerto público, un panel de administración para la gestión remota y ayudantes opcionales para FreeDV RADE, DRM, estadísticas y envío de spots.

### Receptores admitidos

| Receptor | Uso típico | Notas |
|---|---|---|
| RX-888 MkII | HF 0–30 MHz, toda la banda a la vez | Muestreo directo; el caso más pesado para la CPU |
| RTL-SDR (también Blog V4) | VHF/UHF, por ejemplo 2 m o la banda de FM | Unos 2–3 MHz de ancho |
| SDRplay RSP1A | HF o VHF | Mediante SoapySDR |
| Airspy HF+ | HF y partes de VHF | Mediante SoapySDR |
| HackRF One | banda ancha | |
| RigExpert Fobos | HF (muestreo directo) o VHF/UHF | Mediante SoapySDR |

Un ordenador puede hacer funcionar varios receptores, cada uno con su botón en la cabecera de la página, y dos ordenadores pueden compartir una dirección pública (capítulo 7).

### Qué necesita

| | Mínimo | Recomendado |
|---|---|---|
| Sistema operativo | Ubuntu 22.04 / 24.04 / 26.04, Debian 12 / 13, Fedora, Arch u openSUSE Tumbleweed, 64 bits | Ubuntu 24.04 LTS |
| CPU | doble núcleo, 2 GHz o más | cuatro núcleos o más (Ryzen 5 2600, Intel i5-6500T o superior) |
| Memoria | 4 GB | 8 GB o más |
| Disco | 10 GB libres | 20 GB o más en un SSD |
| Gráficos | — | tarjeta AMD o NVIDIA con OpenCL, que quita la FFT a la CPU |
| Red | 100 Mbps | 1 Gbps |

Cada oyente recibe un flujo continuo de audio y cascada, así que la velocidad de subida de su conexión a internet fija cuántos oyentes puede atender la estación. Para https:// necesita además un nombre DNS; un nombre de DNS dinámico gratuito sirve.

Capítulo completo: [Guía de instalación](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/INSTALLATION.md)

## 2. Instalación

### Ejecutar el instalador

```bash
cd ~
git clone https://github.com/sv1btl/PhantomSDR-Plus
cd PhantomSDR-Plus
bash install.sh
```

Use el script de su sistema; todos hacen el mismo trabajo y se ven igual:

| Sistema | Script |
|---|---|
| Ubuntu, Debian | `install.sh` |
| Fedora | `install_fedora.sh` |
| Arch | `install_arch.sh` |
| openSUSE Tumbleweed | `install_opensuse.sh` |

No hay que preparar nada a mano: ni lista de dependencias, ni Node.js, ni paquetes OpenCL. El instalador hace primero sus preguntas, pide una vez la contraseña de sudo y trabaja solo: de unos veinte minutos a bastante más de una hora, según el ordenador y si se instala RADE (su descarga es la parte larga). Al final arranca el receptor y muestra la dirección que usan los oyentes. Cada ejecución escribe un informe, `install.txt`, con el resultado de cada paso.

> **¿Ya funciona PhantomSDR-Plus?** No lo instale de nuevo: actualícelo (capítulo 8). Si ejecuta el instalador, primero ofrece detener la estación en marcha.

### Las preguntas de la estación

El instalador empieza con `configure-station.sh`, que hace cinco grupos de preguntas. ENTER acepta el valor entre corchetes.

| # | Pregunta | Notas |
|---|---|---|
| 1 | Qué receptor | El conectado se reconoce y se propone. Para un RTL-SDR también pregunta si es un Blog V4. |
| 2 | Qué recibir | Opciones listas para cada receptor (por ejemplo *HF 0–30 MHz* para el RX888, *2 m* para un RTL-SDR), o su propia frecuencia central y frecuencia de muestreo. |
| 3 | Su estación | Indicativo, nombre, correo, locator QTH, ciudad y país, antena, ordenador, región ITU (propuesta a partir del locator). |
| 4 | Internet | Su dirección pública (IP o nombre DNS), si listar el receptor en sdr-list.xyz y en el mapa de websdr.org, y si servirlo también por https://. Escriba aquí un nombre o una IP, no un puerto. |
| 5 | Puertos y extras | Panel de administración, FreeDV RADE, DRM, estadísticas, relé WebSDR, arranque con el sistema, y el puerto público. |

Las respuestas se guardan en `station.conf`, y a partir de él el asistente escribe todo lo que debe coincidir: el `config-<receptor>.toml` del receptor, `frontend/site_information.json` y los ajustes del relé. Los scripts de arranque leen ellos mismos la frecuencia y la frecuencia de muestreo de `station.conf`, así que nunca hay que editarlos. Para cambiar algo más tarde, vuelva a hacer las mismas preguntas; ENTER conserva cada respuesta, y en una estación instalada el cambio llega a todas partes donde hace falta:

```bash
bash configure-station.sh          # preguntar de nuevo
bash configure-station.sh --show   # mostrar las respuestas actuales
```

### Qué hace el instalador

| Paso | Qué ocurre |
|---|---|
| 1 | Ofrece detener los servicios de PhantomSDR-Plus que ya están en marcha (solo en un ordenador que los tenga) |
| 2 | Detecta la distribución, hace las preguntas de la estación y pide la contraseña de sudo, una vez |
| 3–6 | Instala todas las dependencias de compilación, con Node.js 22 mediante nvm si el del sistema falta o es antiguo |
| 7 | Compila el programa del receptor (backend) |
| 8 | Compila el controlador de su receptor, con su regla udev, para que el servidor nunca necesite sudo para el dispositivo |
| 9 | Escribe el `.toml` del receptor y `site_information.json` a partir de sus respuestas |
| 10–11 | Compila la página de escritorio y la página `/mobile` |
| 12 | Instala OpenCL para el hardware gráfico que encuentra |
| 13 | Instala el panel de administración (o, sin él, solo el proxy en el puerto público) |
| 14–16 | Instala el relé WebSDR, FreeDV RADE, DRM y el servidor de estadísticas, si los eligió |
| 17–19 | Añade la emulación de cliente KiwiSDR y recompila el backend |
| 20 | Elige el acelerador de la FFT, OpenCL solo cuando un dispositivo responde de verdad, si no la CPU, y configura el arranque con el sistema y https:// si los eligió |
| 21–22 | Arranca el receptor y muestra el resumen: la dirección, el puerto que hay que redirigir y cada paso con su resultado |

### Un puerto en el router

Todo lo que usan los oyentes pasa por un puerto público, así que solo ese se redirige en el router:

| Puerto | Qué | Abrir en el router |
|---|---|---|
| 9000 | la página del receptor (`proxy.py`), que también lleva `/admin`, `/rade`, `/drm`, `/stats` y `/relay` | **sí, solo este** |
| 9001 | el receptor principal (spectrumserver) | no |
| 9002+ | otros receptores en el mismo ordenador | no |
| 9010 | panel de administración | no |
| 9011 | servidor de estadísticas | no |
| 9012 | decodificador FreeDV RADE | no |
| 9013 | relé de diversidad WebSDR | no |
| 9014 | donde Caddy entrega los visitantes https a `proxy.py` | no |
| 9015 | decodificador DRM | no |

Un puerto ya ocupado se salta por el siguiente libre. El puerto público debe ser 1024 o mayor. Para https:// redirija también los puertos 443 y 80 (capítulo 7).

### Extras que ofrece el instalador

- Decodificación de voz digital **FreeDV RADE**, V1 y V2 (`install_rade.sh`, que también puede ejecutarse más tarde).
- Radiodifusión digital de onda corta **DRM**, decodificada en el servidor (`setup-drm.sh`).
- **Autorun spot reporter**: decodificación FT8/FT4/JS8/WSPR en segundo plano con informes a PSK Reporter y WSPRnet (capítulo 6).
- **Servidor de estadísticas** para la página pública de estadísticas, y el **relé WebSDR** para la recepción en diversidad con WebSDR.
- **Arranque con el sistema**, y **https://** con un certificado gratuito.

Capítulo completo: [Guía de instalación](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/INSTALLATION.md)

## 3. Configuración

En una estación instalada con las preguntas de la estación, todo lo de este capítulo ya está escrito a partir de sus respuestas. Cámbielo con `bash configure-station.sh` donde se pueda; edite los archivos siguientes solo para lo que el asistente no cubre.

### El archivo de configuración del receptor

Cada receptor tiene un `config-<receptor>.toml` (por ejemplo `config-rx888mk2.toml` o `config-rtl.toml`). Los ajustes que probablemente tocará:

| Sección y clave | Significado |
|---|---|
| `[server] port` | el puerto propio del receptor (9001 detrás del proxy) |
| `[server] otherusers` | 1 muestra a los demás oyentes en la cascada, 0 los oculta |
| `[server] iq` | `true` ofrece el modo IQ a los oyentes |
| `[server] threads` | hilos del servidor |
| `[websdr] register_online` | listar el receptor en sdr-list.xyz |
| `[websdr] name`, `antenna`, `grid_locator`, `hostname` | lo que muestra la ficha del directorio |
| `[input] sps` | frecuencia de muestreo: fija lo ancho que es el receptor |
| `[input] frequency` | la frecuencia base (central) en Hz |
| `[input] fft_size` | tamaño de la FFT; mayor da más resolución en la cascada |
| `[input] accelerator` | `"opencl"`, `"cuda"` o `"none"` |
| `[input] audio_compression` | `"opus"` o `"flac"` |
| `[input] analog_smeter_offset` | la única calibración del S-meter, para los dos medidores |
| `[input.defaults] frequency`, `modulation` | dónde empieza un oyente nuevo, y en qué modo |
| `[input.defaults] volume` | la posición del control de volumen (0–100) para un oyente nuevo |
| `[limits]` | límites de conexión por dirección (capítulo 13) |
| `[activity]` | los marcadores de actividad: `enabled = false`, o las bandas a vigilar |
| `[kiwi_emulation] enabled` | `true` deja conectar programas de KiwiSDR (capítulo 12) |

La frecuencia de muestreo y el tamaño de la FFT van juntos:

| Cobertura | `sps` | `fft_size` |
|---|---|---|
| 2 MHz | 2048000 | 131072 |
| 3.2 MHz | 3200000 | 131072 |
| 10 MHz | 10000000 | 1048576 |
| 30 MHz | 30000000 | 2097152 |
| 60 MHz | 60000000 | 4194304 |

Un `.toml` cambiado surte efecto cuando se reinicia el receptor.

### Dos ejemplos

Un RTL-SDR en la banda de 2 m:

```toml
[input]
sps = 2048000
frequency = 145000000
signal = "iq"

[input.driver]
format = "u8"

[input.defaults]
frequency = 145500000
modulation = "FM"
```

Un RX-888 MkII en HF, 0–30 MHz por muestreo directo:

```toml
[input]
sps = 60000000            # 0-30 MHz
fft_size = 4194304
frequency = 0             # el RX-888 muestrea desde 0 Hz
signal = "real"           # el muestreo directo da un flujo real, no IQ
accelerator = "opencl"    # "none" si no hay dispositivo OpenCL
audio_compression = "flac"

[input.driver]
name = "stdin"
format = "s16"

[input.defaults]
frequency = 7120000
modulation = "LSB"
```

Mantenga `fft_size` en 4194304 o más a 60 MSPS: una FFT más pequeña estropea la decodificación RADE. 8388608 duplica la resolución de la cascada, y con ella el coste de CPU y memoria.

### Controladores de los receptores

El instalador instala el controlador del receptor elegido. Para añadir o reinstalar uno en una estación ya instalada, ejecute su script como usuario normal (llama a sudo él mismo):

| Receptor | Script del controlador | Script de arranque | Configuración |
|---|---|---|---|
| RX-888 MkII | `./setup-rx888-udev.sh` (el instalador compila `rx888_stream`) | `start-rx888mk2.sh` | `config-rx888mk2.toml` |
| RTL-SDR | `./setup-rtlsdr.sh` (`RTL_V4=y` para un Blog V4) | `start-rtl.sh` | `config-rtl.toml` |
| SDRplay RSP1A | `./setup-rsp1a.sh` | `start-rsp1a.sh` | `config-rsp1a.toml` |
| Airspy HF+ | `./setup-airspyhf.sh` | `start-airspyhf.sh` | `config-airspyhf.toml` |
| RigExpert Fobos | `./setup-fobos.sh` | `start-fobos-hf.sh` (HF, 0–25 MHz) / `start-fobos.sh` (25–6000 MHz) | `config-fobos-hf.toml` / `config-fobos.toml` |
| HackRF One | `./setup-hackrf.sh` | `start-hackrf.sh` | `config-hackrf.toml` |

Cada script instala una regla udev y le añade al grupo `plugdev`, para que el receptor nunca necesite sudo: **cierre sesión y vuelva a entrar una vez**, y vuelva a conectar el dispositivo. Compruebe que se ve con `rtl_test` (RTL-SDR), `hackrf_info` (HackRF) o `SoapySDRUtil --find="driver=soapyMiri"` (RSP1A; `driver=fobos`, `driver=airspyhf` para los demás).

- El RSP1A usa el controlador de código abierto libmirisdr-5 y no necesita ningún servicio en segundo plano; la API de SDRplay sigue funcionando, y `start-rsp1a.sh` elige la que esté instalada.
- El Fobos envía una sola vía a la vez; arrancar uno de sus dos scripts detiene el otro. Su configuración de HF espera OpenCL; sin dispositivo OpenCL ponga allí `accelerator="none"`.
- El HackRF escribe muestras con signo, así que su configuración necesita `format="s8"`.
- En los receptores que sintonizan (RTL-SDR, Fobos RF, HackRF), la frecuencia y la frecuencia de muestreo del script de arranque deben coincidir con `frequency=` y `sps=` de la configuración; las preguntas de la estación las mantienen iguales.

### Información de la estación

`frontend/site_information.json` contiene lo que la página muestra de la estación: `siteSysop` (nombre e indicativo), `siteSysopEmailAddress`, `siteGridSquare`, `siteCity`, `siteHardware`, `siteReceiver`, `siteAntenna`, `siteNote`, `siteIP` (la dirección pública con su puerto), `siteSDRBaseFrequency` y `siteSDRBandwidth`, `siteRegion` (la región IARU: 1 Europa, África, Oriente Medio y norte de Asia; 2 las Américas; 3 Asia-Pacífico) y `siteChatEnabled`. El panel de administración lo edita en su página **Site Info**; tras un cambio, la página se recompila con `./recompile.sh --frontend`.

### Marcadores de frecuencia

`markers.json` contiene sus propias etiquetas en la cascada: repetidores, balizas, emisoras favoritas. Se editan más fácilmente en la página **Markers** del panel de administración, que también da un color a cada marcador. Un marcador cuyo modo es digital, como `FT8`, `NAVTEX` o `DRM`, arranca ese decodificador al pulsarlo. Las listas de radiodifusión HFCC y EiBi se añaden y se mantienen al día solas; los nombres de emisoras que no quiera pueden ir a una lista negra.

### El plan de bandas

`frontend/src/bands-config.js` define los botones de banda: los límites de cada banda, su frecuencia y modo por defecto, el brillo (Min) y el contraste (Max) de la cascada, y el modo de cada segmento, para que sintonizar un segmento de CW o LSB cambie el modo solo. Tras un cambio, recompile la página con `./recompile.sh --frontend`.

### El script de arranque

Cada tipo de receptor tiene un script de arranque (`start-rx888mk2.sh`, `start-rtl.sh`, `start-rsp1a.sh`, `start-airspyhf.sh`, `start-fobos.sh`, …). Es lanzador y watchdog a la vez. En una estación configurada con las preguntas de la estación toma la frecuencia y la frecuencia de muestreo de `station.conf`; si no, solo se edita su bloque **RECEIVER CONFIGURATION** del principio (por ejemplo `RX_ARGS="-f 145000000 -s 2048000 -"` para un RTL-SDR). Los parámetros del receptor también se pueden dar al arrancar, `RX_ARGS="…" ./start-rtl.sh` (`RX888_ARGS` para el RX888), y la página **Receivers** del panel guarda la ganancia en `main.env`, que cada script de arranque lee al final.

Capítulo completo: [Guía de instalación](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/INSTALLATION.md)

## 4. Funcionamiento de la estación

### Arrancar y detener

```bash
./start-rx888mk2.sh     # o start-rtl.sh, start-rsp1a.sh, start-airspyhf.sh, …
./stop-websdr.sh        # detiene los receptores
```

El script de arranque hace funcionar el receptor en segundo plano bajo un watchdog que lo reinicia si se para, así que **Ctrl+C no lo detiene**: use `./stop-websdr.sh`. En una estación con varios receptores, `start-all.sh` los arranca todos y `./stop-websdr.sh <nombre>` detiene uno.

### Comprobar que funciona

1. Siga el registro y espere a `Server started normally`:

```bash
tail -f logwebsdr.txt
```

2. Abra `http://localhost:9000` en la estación, luego `http://YOUR_SERVER_IP:9000` desde otro dispositivo de su red, y luego la dirección pública desde fuera (un móvil con datos móviles es una buena prueba de la redirección en el router).
3. Pulse sobre una señal fuerte: el audio debería empezar y la cascada moverse.
4. Observe un rato la carga de la CPU con `htop` o en el Dashboard del panel; un RX888 en 0–30 MHz sin OpenCL es el caso más pesado.

### Arranque con el sistema

```bash
bash setup-autostart.sh            # el script de arranque de station.conf
bash setup-autostart.sh --remove   # dejar de arrancar con el sistema
```

El receptor arranca entonces con el ordenador sin que nadie inicie sesión, y se detiene limpiamente al apagar.

### Recompilar

Tras un cambio en el código fuente, el plan de bandas o la información de la estación, recompile con:

```bash
./recompile.sh --both       # o --backend / --frontend
```

### Registros

| Archivo | Qué contiene |
|---|---|
| `logwebsdr.txt` | el registro del receptor principal (`logwebsdr-<nombre>.txt` para los demás) |
| `crash.log` | caídas, y lo que hizo la protección térmica |
| `install.txt` | el informe de la última ejecución del instalador |
| `logs/` | el panel de administración, el proxy, RADE, autorun y otros ayudantes |

Todos se pueden leer, seguir y vaciar desde la página **Logs** del panel.

Capítulo completo: [Guía de instalación](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/INSTALLATION.md)

## 5. El panel de administración

### Abrirlo

El instalador configura el panel cuando responde que sí; si no, ejecute `./setup_admin.sh`. Abra:

```
http://YOUR_SERVER_IP:9000/admin
```

La primera contraseña es **`admin`**. En el primer inicio de sesión, un asistente de un paso pide una contraseña nueva: cámbiela enseguida. El panel y el proxy funcionan como los servicios systemd `phantomsdr-admin` y `phantomsdr-proxy`, así que arrancan con el sistema y vuelven tras una caída:

```bash
sudo systemctl restart phantomsdr-admin
sudo systemctl status phantomsdr-admin phantomsdr-proxy
```

Antes de la primera actualización desde el panel, ejecute una vez en un terminal, como su propio usuario, `./setup_admin.sh --sudoers`: permite al panel detener y arrancar los servicios de la estación, y nada más.

### Las páginas

| Página | Qué hace |
|---|---|
| **Dashboard** | Estado del servidor, CPU y memoria, procesos principales, registro reciente, un terminal; **System Health**; **UPDATES**; las tarjetas **DRM** y **Receive Diversity** |
| **Receivers** | Cada receptor, qué cubre, su ganancia y si está en el aire; cambiar ajustes, arrancar, detener, renombrar, borrar, añadir uno nuevo |
| **Config** | Ver y editar los archivos `.toml`, `.sh` y `.json` de la estación |
| **Site Info** | El nombre, la ubicación y la descripción de la estación |
| **Markers** | Sus marcadores de frecuencia con colores, el estado de HFCC y EiBi, una actualización inmediata, la lista negra |
| **Spot Reporting** | El decodificador autorun FT8/FT4/JS8/WSPR (capítulo 6) |
| **Logs** | Leer y seguir cualquier registro; **Clear Logs** los vacía |
| **Chat** | El registro del chat; borrar mensajes sueltos o todo, sin reinicio |
| **Graphs** | Frecuencia, carga y temperatura de la CPU y oyentes, de 15 minutos a 24 horas |
| **Users** | Cada oyente; Kick, Ban, bloqueo de redes, el Time Limiter, un mapa |
| **Visitors** | Estadísticas privadas de visitantes de 1 a 31 días |
| **Waterfall Message** | Un texto para un receptor o todos, como banner, texto en movimiento o escrito en la cascada |
| **Settings** | Contraseña, carpetas, puertos, botones de arranque/parada, **HTTPS**, **Thermal Guard**, **Alerts**, **Backup & restore**, aspecto |

Un selector **THEME** en la barra superior elige Phosphor green, Amber display, Metal panel, Modern dark, Light o Auto (claro de día, oscuro de noche). Por debajo de 768 píxeles el panel pasa a un diseño de móvil con una barra inferior (**DASH**, **RX**, **USERS**, **GRAPHS**, **LOGS**, **☰ MENU**).

### Users: kick, ban y el Time Limiter

La página **Users** lista a cada oyente: nombre o indicativo, ubicación, dirección, frecuencia, modo, decodificador, tiempo conectado y cuánto lleva inactivo, con un mapa. **Kick** desconecta a un oyente; **Ban ▾** rechaza su dirección durante 8, 16 o 24 horas. También se puede bloquear una red entera, por su número AS o el nombre del proveedor, ante una avalancha que viene de muchas direcciones; ese bloqueo dura hasta que lo quite.

La tarjeta **TIME LIMITER** desconecta a los oyentes que han dejado de usar la página: **Off** (por defecto), 15, 30, 60 o 120 minutos. Uso es un clic, una tecla, un toque, la rueda del ratón o un mando CAT; solo escuchar, un decodificador funcionando solo o un ratón que solo se mueve no cuentan. Se avisa al oyente un minuto antes (*«Are you still there?»* con **I'm here**) y después puede pulsar **Connect again**: nadie queda bloqueado. Los oyentes en el ordenador de la estación o en su red local nunca se desconectan.

### Receivers

Cada receptor tiene **✎ CHANGE SETTINGS**, **■ STOP** / **▶ START** y, para un receptor adicional, **DELETE**. Para un receptor adicional que sintoniza, el formulario cambia la frecuencia central y el ancho de banda y reinicia solo ese receptor. En todos los receptores fija la frecuencia y el modo de inicio, la ganancia (VGA, atenuación y PGA en un RX888; ganancia RF o auto en un RTL-SDR), el volumen inicial, los ajustes IQ, los marcadores de actividad y el nombre de su botón. Los archivos antiguos van antes a `admin-backups/`. **ADD NEW RECEIVER** hace las preguntas de `add-receiver.sh` y da el comando que hay que ejecutar en un terminal.

### Settings

- **PORTS** lista cada puerto que usa la estación, con un ● verde para los que están en uso, y cuáles hay que redirigir en el router.
- **▶ START** y **■ STOP** ejecutan los scripts guardados de arranque y parada (los dos desconectan a todos los oyentes).
- **HTTPS** comprueba la configuración https, o le guía para activarla.
- **THERMAL GUARD** fija el modo de la protección térmica (capítulo 13).
- **Alerts** envían un correo y/o un mensaje de Telegram cuando un receptor sale del aire, vuelve o se reinicia, cuando la protección térmica cambia de etapa o cuando `crash.log` recibe una entrada nueva. Para Telegram, cree un bot con @BotFather, pulse Start en él, obtenga su chat ID de @userinfobot, pegue los dos y pulse **✉ SEND TEST**.
- **Backup & restore** descarga un zip con los ajustes propios de la estación (los archivos `.toml`, `station.conf`, la información de la estación, el plan de bandas, los marcadores, el envío de spots, los bloqueos y los archivos de los receptores adicionales), y lo restaura más tarde, guardando antes cada archivo sustituido en `admin-backups/`. La contraseña de administración y los secretos de las alertas nunca están dentro.

### Markers, mensaje en la cascada, gráficos y visitantes

- **Markers**: **YOUR MARKERS** es una tabla de frecuencia (kHz), nombre, modo y color; un modo de decodificador como `FT8` hace que el marcador arranque ese decodificador. **SAVE** comprueba antes cada fila. **STATUS** muestra las ediciones de HFCC y EiBi y cuántos marcadores hay en la cascada; **UPDATE NOW** las descarga enseguida (si no, cada 30 minutos, EiBi una vez al día). **BLACKLIST** contiene nombres de emisoras HFCC que no quiere, y **PREVIEW** muestra lo que quitaría antes de guardar. Un receptor adicional tiene sus propios marcadores, elegidos en una lista junto al cuadro de búsqueda.
- **Waterfall Message**: elija el receptor (o **All receivers**), escriba hasta 200 caracteres, elija un color y un **DISPLAY**: un banner sobre la cascada, un texto que la cruza, texto escrito en la imagen de la cascada (de nuevo cada minuto), o un banner con uno de los otros dos. **BROADCAST** lo muestra en 5 segundos; **CLEAR** lo quita. Se mantiene tras un reinicio hasta que lo borre; /mobile también lo muestra, y los lectores de pantalla lo anuncian.
- **Graphs**: frecuencia de la CPU, carga de la CPU, temperatura de la CPU (con guías a 70 y 80 °C) y oyentes en un mismo eje de tiempo, de 15 minutos a 24 horas; pase el ratón para leer los cuatro en un instante.
- **Visitors**: para hoy, 7, 14 o 31 días: visitantes, sesiones, horas de escucha, máximo de oyentes simultáneos, por día, horas UTC con más actividad, países, decodificadores y las direcciones con más sesiones a la vez, cada una con **BAN ▾**.

### System Health y UPDATES

En el Dashboard, **System Health** muestra cada receptor en el aire o fuera de él con su tiempo de funcionamiento, si RADE V1 y V2 están listos, el espacio libre en disco y el tamaño de los registros, las alertas recientes y la última entrada de `crash.log`. Una vez al día el panel pregunta a GitHub si existe un PhantomSDR-Plus o un decodificador RADE V2 más reciente. **⬆ SOFTWARE UPDATE…** abre la ventana Software Update:

| Botón | Qué hace |
|---|---|
| **Update Now…** | muestra lo que cambiaría y luego **Install Update** actualiza la estación (`./update.sh --apply --yes`) con una barra de progreso; los oyentes se desconectan unos minutos |
| **Update…** (decodificador RADE V2) | descarga y compila el decodificador RADE V2 más reciente de FreeDV; los receptores siguen funcionando |
| **Go Back…** (volver a una versión anterior) | enumera los puntos de restauración con versión y fecha; la estación vuelve a como estaba antes de la actualización elegida |
| **Go Back…** (decodificador RADE V2 anterior) | repone el decodificador RADE V2 que sustituyó la última actualización de RADE |

El registro del trabajo se queda en la página, que se vuelve a conectar sola mientras el panel se reinicia.

Capítulo completo: [Panel de administración](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/ADMIN_PANEL_SETUP.md)

## 6. Envío de spots

La estación puede decodificar por sí sola FT8, FT4, JS8 y WSPR, a todas horas, haya o no alguien escuchando, e informar de lo que oye con su indicativo: FT8, FT4 y JS8 a **PSK Reporter**, WSPR a **WSPRnet**. Es el servicio autorun, que se controla desde la página **Spot Reporting** del panel.

1. **Identity**: su indicativo y locator (4 o 6 caracteres), rellenados a partir de la información de la estación.
2. **Bandas y modos**: marque las combinaciones de banda y modo que quiere decodificar. WSPR cubre también 2200 m, 630 m y un canal adicional en 80 m.
3. **Destinations**: active PSK Reporter y/o WSPRnet. **El envío está desactivado por defecto**: el servicio puede decodificar y registrar primero, para que compruebe antes de que se publique nada.
4. **Max slots**: cuántos slots de banda/modo pueden funcionar a la vez; cada slot usa CPU y un puesto de oyente en el receptor.
5. **Start** / **Stop**, y **Start automatically after a reboot or crash**.

La tarjeta **SCHEDULE** da a cada banda y modo marcados 24 casillas, una por hora UTC, para que por ejemplo 10, 12 y 15 m decodifiquen de día y 160 y 80 m de noche, compartiendo la misma CPU. **Day** y **Night** rellenan las horas según la hora solar local en su locator. Un cambio guardado llega al servicio en marcha en 5 segundos, sin reinicio; solo un indicativo o locator nuevo necesita Stop y Start.

«0 sent» en los primeros minutos es normal: PSK Reporter sube cada 5 minutos y WSPRnet cada 2 minutos. Mientras el envío está activo aparece una insignia **REPORTING** en la cascada. Active solo las bandas que su receptor oye de verdad, y compruebe que el locator es correcto.

Capítulo completo: [Panel de administración](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/ADMIN_PANEL_SETUP.md)

## 7. Más receptores, dos ordenadores, https

### Un segundo receptor en el mismo ordenador

```bash
./add-receiver.sh
```

Pregunta qué receptor y qué debe cubrir, instala su controlador, elige un puerto interno libre (9002 en adelante), escribe su propia carpeta `instances/<nombre>/` con su configuración, lo añade a `receivers.toml` y lo arranca. La página **Receivers** del panel ofrece lo mismo como **ADD NEW RECEIVER**. Cada receptor es un servidor completo, con su propia cascada, chat, marcadores y oyentes; `proxy.py` lee `receivers.toml` y envía a cada visitante al receptor que eligió.

Los oyentes ven entonces una línea *Receivers:* en la cabecera de la página con un botón por receptor. El cambio se hace en la misma página sin recargar, una frecuencia que solo cubre otro receptor abre ese receptor sola, y **Show All** pone las cascadas de los demás receptores bajo la suya.

La lista de receptores es `receivers.toml`:

```toml
[[receiver]]
id       = "hf"
name     = "HF 0-30 MHz (RX-888 MkII)"
port     = 9001
default  = true
launcher = "start-rx888mk2.sh"

[[receiver]]
id       = "vhf"
name     = "2 m (RTL-SDR Blog V4)"
port     = 9002
launcher = "start-rtl.sh"
instance = "vhf"
```

| Clave | Significado |
|---|---|
| `id` | nombre corto que se usa en la dirección, `?rx=vhf` |
| `name` | el texto del botón del receptor |
| `port` | el puerto propio del receptor |
| `host` | dónde funciona, si no es en este ordenador (ver más abajo) |
| `default` | el receptor para un visitante que no nombra ninguno; como mucho uno |
| `launcher` | su script de arranque, para `start-all.sh` |
| `instance` | su carpeta en `instances/`; se omite para el receptor principal |

Un receptor adicional se arranca por sí solo con `INSTANCE=vhf ./start-rtl.sh` y se detiene con `./stop-websdr.sh vhf`. El proxy vuelve a leer `receivers.toml` cuando cambia, y las páginas abiertas vuelven a leer la lista cada 15 segundos.

Capítulo completo: [Varios receptores](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/MULTI_RECEIVER.md)

### Dos ordenadores tras una dirección

Un receptor en un segundo ordenador de la misma red puede compartir la dirección pública, por http o https. En resumen:

1. En el segundo ordenador, en el `config-….toml` de su receptor, bajo `[server]`, ponga `port=9001`, `host="0.0.0.0"` y `trusted_proxy="<la dirección local del ordenador público>"`, y reinicie ese receptor.
2. En el ordenador público, añada a `receivers.toml` un bloque con `host = "<la dirección del segundo ordenador>"` y su puerto, y luego `sudo systemctl restart phantomsdr-proxy`.

```toml
[[receiver]]
id = "second"
name = "VHF"
host = "192.168.1.20"
port = 9001
```

Deje `launcher` fuera de ese bloque, ya que este ordenador no arranca ese receptor.

3. En el router, redirija solo el puerto del ordenador público.

Con `trusted_proxy` el segundo receptor ve la dirección y la ubicación propias de cada visitante, así que sus límites por dirección y el Time Limiter funcionan, y el panel del ordenador público lista, desconecta, bloquea y limita en tiempo a los oyentes de los dos ordenadores. Instale la misma versión de PhantomSDR-Plus en los dos; un segundo ordenador que rechaza el panel aparece en la página Users con lo que hay que hacer.

Capítulo completo: [Dos ordenadores, una dirección](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/TWO_COMPUTERS.md)

### https://

Con https:// el navegador muestra el candado, y la página obtiene su mejor vía de audio (el AudioWorklet del navegador necesita una página segura). Necesita un nombre DNS y los puertos 443 y 80 redirigidos a la estación, además del 9000. Elija https en las preguntas de la estación, o en una estación en marcha:

```bash
bash setup-https.sh
bash setup-https.sh --status
```

Instala Caddy, que obtiene un certificado Let's Encrypt gratuito y lo renueva solo, y entrega los visitantes a `proxy.py` en el puerto 9014. La dirección http sigue funcionando para websdr.org, los clientes Kiwi y los socios que solo usan http. Una estación que ya tiene su propio proxy inverso (nginx, Nginx Proxy Manager, Apache, Traefik) obtiene en su lugar una guía con `bash configure-station.sh --proxy-guide`: redirija todo el sitio a `http://<este ordenador>:9014/`.

Capítulo completo: [Acceso seguro (HTTPS)](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/HTTPS.md)

## 8. Mantener la estación al día

### Desde el panel de administración

La tarjeta **UPDATES** del Dashboard avisa cuando GitHub tiene una versión más reciente, actualiza en su propia ventana con una barra de progreso (**⬆ SOFTWARE UPDATE…**), muestra el registro y puede volver a la versión anterior (capítulo 5).

### Desde la línea de comandos

```bash
cd ~/PhantomSDR-Plus
bash update.sh
```

Descarga la versión publicada, la compara con la suya y muestra un informe, y luego pregunta **Update these files now?**: ENTER significa no, y no se escribe nada. Responda `y` y:

1. detiene los receptores, el panel, el proxy y el relé de esta instalación,
2. guarda cada archivo que va a sustituir en un archivo con fecha en `update-backups/`,
3. escribe los archivos nuevos,
4. vuelve a arrancar el panel de administración, el proxy y el relay, para que la ventana de actualización del panel siga el resto,
5. recompila solo lo que cambió: el servidor, la página web o los dos,
6. vuelve a arrancar exactamente lo que detuvo, cada receptor como él mismo.

Tres clases de archivos se tratan de forma distinta:

| Archivos | Qué ocurre |
|---|---|
| `station.conf`, los `config-….toml` de los receptores, `markers.json`, `admin_config.json`, `autorun.json`, `frontend/site_information.json`, `frequencylist/`, el historial del chat, los registros | **nunca se tocan** |
| los scripts de arranque, `stop-websdr.sh`, los instaladores, `recompile.sh`, `proxy.py`, `admin_server.py`, `frontend/src/bands-config.js` y otros archivos que un sysop puede editar | se actualizan si nunca los editó; **pregunta** si los editó |
| todo lo demás | se actualiza |

Para un archivo que editó, elige **[K]eep mine** (conservar el suyo), **[u]pstream** (el nuevo; el suyo va a la copia de seguridad) o **[b]oth** (el nuevo se escribe junto al suyo como `.new`). Un archivo que coincide con cualquier versión publicada anterior simplemente es más antiguo y se actualiza sin preguntar. Nunca se borra nada.

### Deshacer una actualización, y otras opciones

```bash
./update.sh --restore LAST        # volver a la versión anterior a la última actualización
./update.sh --check               # solo informe, para cron (salida 10 = actualización pendiente)
./update.sh --apply --yes         # nunca pregunta; se conserva cada archivo que editó
./update.sh --from FILE|DIR       # desde un .zip/.tar.gz o carpeta descargados, sin red
./update.sh --ref v6.6.0          # una etiqueta, rama o commit en lugar de la versión actual
```

Una instalación antigua sin `update.sh` lo descarga una vez:

```bash
curl -fLO https://raw.githubusercontent.com/sv1btl/PhantomSDR-Plus/main/update.sh
```

Si la recompilación de una instalación muy antigua se detiene con un error del compilador o de meson, necesita bibliotecas del sistema más nuevas: ejecute otra vez `./install.sh`; su configuración se conserva. Los decodificadores RADE se actualizan con `./install_rade.sh` (o `./update_rade.sh` solo para V2).

Capítulo completo: [Guía de instalación](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/INSTALLATION.md)

## 9. Escuchar — la página del receptor

### Primeros pasos

Abra la dirección de la estación en un navegador, pulse el botón de inicio y **haga clic en una señal** de la cascada: el receptor sintoniza allí y empieza el audio. Escriba una frecuencia, o use los botones de banda. La cascada muestra la frecuencia en horizontal y el tiempo hacia abajo; el azul oscuro es el ruido de fondo, el verde y el amarillo señales débiles a moderadas, el naranja, el rojo y el blanco señales fuertes.

### La página

Bajo la cabecera (nombre y enlaces de la estación, búsquedas de frecuencias, **Open Additional Info**) están el espectro y la cascada, con el plan de bandas abajo. Debajo, tres paneles: **Audio & Buffer** (volumen, squelch, AGC, filtros de ruido, modos, bandas) a la izquierda; la frecuencia, el S-meter, la sintonía fina, los filtros IF, los pasos de sintonía y **Decoders** en el centro; **Waterfall Controls** (Min/Max, zoom, mapa de colores, Auto Adj., 3D, marcadores) a la derecha. En una ventana de 640 a 1379 píxeles de ancho toda la página de escritorio se reduce para caber; las ventanas más estrechas apilan los paneles.

### Sintonizar

| Cómo | Qué hace |
|---|---|
| **Clic** en la cascada | sintoniza allí; **arrastrar** mueve la vista |
| **Rueda del ratón** sobre la cascada | hace zoom; con **Ctrl** o **Mayús** sintoniza |
| **Escribir una frecuencia** | haga clic en el recuadro negro de la frecuencia: se abre un teclado numérico; escriba y pulse **kHz** o **MHz** (en el teclado, Enter es kHz y `M` es MHz) |
| **Dígitos** de la frecuencia | ponga el ratón sobre un dígito; la rueda o el clic izquierdo lo suben, el clic derecho lo baja, según su propio valor de posición |
| **Flechas** | Arriba/Abajo ±10 Hz, Izquierda/Derecha ±100 Hz; con **Mayús** ±1 kHz / ±10 kHz, con **Ctrl** ±100 kHz / ±500 kHz |
| **Botones de banda** | muestran toda la banda con su propio brillo y contraste, y vuelven a la última frecuencia que usó allí; un segundo clic va a la frecuencia por defecto de la banda |

Una frecuencia escrita trae su banda como lo haría su botón, y el modo sigue el plan de bandas. Una frecuencia que solo cubre otro receptor de la estación abre ese receptor, ya sintonizado. **Escape** cierra cualquier ventana emergente.

### El escáner

En la fila **Fine Tuning**, **◀ ▶** exploran hacia abajo o hacia arriba y se paran en el primer canal que sube un número elegido de dB sobre el ruido de la banda; **■** para; **⊘** excluye un canal (un birdie o una portadora permanente). Sus ajustes: **Range** (la banda, o exactamente lo que muestra la cascada), **Scan** (cada canal, o saltar los vacíos leyendo el espectro), **Stop at** (dB sobre el ruido; mire la cifra en directo del botón para elegirlo), **Resume after** y **Max stay**. El paso sigue al modo: 1 kHz en SSB, 0,1 kHz en CW, 5 kHz en AM, 9 o 10 kHz en onda media.

### Modos

| Modo | Para |
|---|---|
| **AM** | radiodifusión AM, aviación; una segunda pulsación en AM da **SAM**, AM síncrona enganchada a la portadora |
| **QUAM** | AM estéreo C-QUAM; la etiqueta se vuelve verde cuando se encuentra el piloto estéreo |
| **USB**, **LSB** | voz de radioaficionado (USB por encima de 10 MHz, LSB por debajo) y los modos digitales (USB) |
| **CW**, **CW-L** | código Morse, en el lado superior o inferior |
| **FM** | FM estrecha: repetidores y voz en VHF, canales de 12,5 kHz por encima de 30 MHz |
| **WBFM** | radiodifusión FM de banda ancha |
| **IQ** | la señal en bruto (12 kHz, o 24/48 kHz donde la estación lo permita), para grabar o para otro software, con demoduladores opcionales |
| **AUTO**, **PACE**, **NORA**, **MOND**, **RADE2**, **RADE1** | voz digital: PACE V1, NORA V2, Mondrian y FreeDV RADE (capítulo 11) |

Cambie el ancho de banda arrastrando los bordes de la banda de paso en la cascada, o en la ventana **IF Filters**. Elegir un modo digital fija a la vez la banda lateral y la banda de paso.

### Controles de audio

- **AGC**: **Auto** (por defecto), **Fast** (sin retención, se recupera en unos 0,3 s), **Medium** (retiene 0,25 s, se recupera en unos 1,2 s) o **Slow** (retiene 1 s, se recupera en unos 3 s). Todos dan el mismo volumen; difieren en lo rápido que vuelve la ganancia cuando una señal se debilita. En AM el AGC sigue a la portadora, en FM la ganancia es fija. Mientras hay un decodificador abierto, el AGC se mantiene en Slow.
- **NR**: reducción de ruido para el soplido constante, unos 10–12 dB menos ruido entre palabras; los tonos de CW quedan protegidos.
- **NB**: supresor de impulsos para chasquidos, crujidos, ruido de encendido y de líneas eléctricas; los filtros del zumbido de 50/60 Hz van con él.
- **NS**: supresión lenta y constante del soplido de la banda en USB, LSB y AM.
- **AN**: notch automático: elimina silbidos y portadoras, varios a la vez, incluso si derivan.
- **SQL**: squelch. En FM se activa solo, 2 dB por encima del ruido del canal.
- **CTCSS**: squelch por tono para FM, con *Any tone* y los 49 tonos estándar; su línea *Heard:* muestra el tono del canal.
- **AI**: eliminación de ruido de voz RNNoise en su propio navegador para voz en USB, LSB, AM y SAM, con un control de intensidad: unos 10 dB menos de soplido al 50 %, hasta unos 20 dB al 100 %.

Los filtros se combinan libremente y nunca llegan a los decodificadores. NR y NS añaden unos 40 ms de retardo cada uno, AI unos 50 ms.

- **Buffer**: si el audio se corta, suba el búfer un paso (1 a 6); con una buena conexión por cable manténgalo bajo para menos retardo.
- **Volumen**: el control se recuerda; **Mute** silencia la página.

### El S-meter

El medidor analógico o digital muestra unidades S y dBm, con la SNR y el ruido de fondo (NF). Un clic en el medidor analógico cambia su aspecto (metal oscuro, gris claro o ámbar vintage). La ventana **Peak** muestra el nivel más fuerte del último momento; en el medidor analógico una segunda aguja azul claro mantiene cada pico un segundo, en el digital el segmento del pico queda encendido, blanco hasta S9 y rojo por encima. La retención de picos está activada por defecto; un clic en **Peak** la apaga. Por encima de 30 MHz el medidor sigue la escala VHF de la Región 1 de la IARU (S9 = −93 dBm en lugar de −73 dBm).

### La cascada

- **Zoom**: un control de ×1 (todo el receptor) a ×20 (unos pocos kHz); **In**, **Out**, **Max**, **Min**. **To Band** muestra toda la banda en que está, con 5 kHz de margen.
- **Min** y **Max**: brillo y contraste; **Auto Adj.** los ajusta por usted a partir del ruido en toda la vista, para que destaquen las señales débiles.
- **3D**: el espectro como un relieve de los últimos segundos; clic para sintonizar, arrastrar y zoom como siempre; **⚙** ajusta el ángulo y la profundidad.
- **Marcadores de actividad**: un interruptor en la esquina del espectro marca las señales SSB (verde), CW (amarillo) y digitales (magenta) en las bandas de aficionado; un clic en una la sintoniza.
- **Marcadores**: las etiquetas de la estación (amarillas, o en los colores del sysop) y el horario de radiodifusión HFCC; un clic sintoniza y, en un modo digital, arranca su decodificador.
- **Línea del cursor**: una línea amarilla discontinua sigue al ratón en el espectro y la cascada, con la frecuencia en MHz.

### El analizador de audio y los informes

**Show** abre un analizador del audio que escucha, con una rejilla en dB, retención de picos, el dial marcado en cian y marcas para los anchos de banda recomendados (SSB 300–2700 Hz, ESSB 50–4000 Hz, CW, AM). Debajo, en USB y LSB, un **informe de audio SSB** juzga a una estación que habla durante 20 segundos: equilibrio tonal frente a una referencia que usted elige, compresión, zumbido de red, portadora residual, banda lateral opuesta y ancho ocupado, cada uno con un punto verde, ámbar o rojo. En AM, C-QUAM y FM un informe juzga la profundidad de modulación, el equilibrio de las bandas laterales, la desviación, el desplazamiento y el ancho ocupado en el espectro de RF.

### Más en la página

- **Su nombre o indicativo**: hasta 10 caracteres, junto a **Open Additional Info**; se muestra a los demás oyentes, en sus líneas del chat y en su etiqueta en la cascada. Déjelo vacío para seguir anónimo. La dirección IP de un oyente nunca se muestra a los demás.
- **Users**: quién escucha, desde dónde, en qué frecuencia, modo y decodificador; **Tune** le pone en lo que oye esa persona. También se sigue la voz digital (PACE, NORA, Mondrian, RADE).
- **Chat**: con los demás oyentes; **↪ Reply** responde a un mensaje, y una frecuencia dentro de un mensaje es un enlace que sintoniza allí.
- **Bookmarks**: guarde frecuencias con un nombre y una etiqueta que se ve en la cascada; expórtelas e impórtelas como archivo para compartirlas.
- **EiBi**: busca en el horario mundial de radiodifusión EiBi por emisora, idioma, zona de destino, banda, frecuencia y hora; un clic en una fila la sintoniza, y los modos digitales arrancan su decodificador.
- **Propagation**: condiciones de las bandas de 160 m a 6 m para la ubicación de este receptor, a partir de datos en directo de ionosondas y datos solares, sobre un globo.
- **Grabación**: **Audio**, o **Video** con el espectro y la cascada; **Plotter** dibuja la intensidad de la señal como un gráfico continuo y lo guarda como imagen.
- **Tema claro**: el botón sol/luna cambia entre una página clara y una oscura.
- **Desconexión**: el botón ⏻ después del botón sol/luna (en la cabecera en `/mobile`) deja el receptor al instante y libera su plaza, o pone un temporizador de apagado de 15, 30, 60 o 90 minutos; **Connect again** le devuelve.
- **Receivers**: en una estación con varios receptores, un botón para cada uno, y **Show All** para sus franjas en directo.

### En un móvil

- **`/mobile`**: una página simplificada sin cascada, con la mitad de datos aproximadamente: entrada de frecuencia, pasos, modos, S-meter, bandas, marcadores, usuarios y chat.
- **La vista extendida**: la página completa en diseño de móvil, con la cascada; la frecuencia sintonizada se queda en el centro, y arrastrar el dedo por la cascada gira la frecuencia como un mando.

La frecuencia y el modo le acompañan entre las dos vistas y en la barra de direcciones, así que recargar o compartir un enlace vuelve a la misma señal.

### Teclado y lectores de pantalla

La página funciona con NVDA, JAWS, Narrator, VoiceOver, TalkBack, Orca y ChromeVox; cada control tiene un nombre hablado y las ventanas emergentes toman y devuelven el foco. Atajos que funcionan en todas partes: **Alt + Mayús + F** dice la frecuencia, el modo y el ancho de banda; **Alt + Mayús + S** la intensidad de la señal, la SNR y el pico; **Alt + Mayús + R** lee en voz alta el texto de los decodificadores; **Alt + Mayús + C** lee los mensajes nuevos del chat; **Alt + Ctrl** abre el teclado numérico; **Alt + Mayús + D** abre la desconexión y el temporizador de apagado; **Alt + Mayús + H** dice los atajos. Las teclas **l**, **u**, **a**, **q** y **f** cambian el modo.

Capítulo completo: [Guía del usuario](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/USER_GUIDE.md)

## 10. Decodificadores

### Arrancar un decodificador

Cada decodificador funciona en el navegador del oyente (DRM y RADE en el servidor), así que cada oyente puede decodificar una señal distinta. Arranque uno con su botón en la fila **Decoders**, o ponga **Decoder** en **ON** y elija de la lista. Su panel se abre bajo los controles; su botón otra vez, o **— Select decoder —**, lo detiene. Solo funciona un decodificador a la vez; el capturador QRSS puede funcionar a su lado.

| Botón | Decodifica |
|---|---|
| **FT8**, **FT4**, **FT2** | los modos digitales para señales débiles, ciclos de 15 / 7,5 / 3,75 segundos |
| **JS8** | mensajes de teclado de JS8Call |
| **WSPR** | balizas de propagación de señales débiles, slots de 2 minutos |
| **CW** | código Morse, con un **CW Browser** para todas las señales a la vez |
| **FLDIGI** | ALE 2G HAM, RTTY, PSK31/63/125, QPSK, Olivia, Contestia, FST4W, MFSK16/32/64, MSK144, DominoEX, THOR, THROB, Hellschreiber, MT63, Packet y APRS |
| **SSTV** | imágenes de televisión de barrido lento |
| **FAX** | cartas meteorológicas de fax HF |
| **NAVTEX** | mensajes de seguridad marítima |
| **SERVICES** | mensajes de aviones HFDL, RTTY marítimo y meteorológico, DSC, señales horarias, Selcall, ALE, módems militares |
| **DRM** | radiodifusión digital (capítulo 11) |

Un decodificador en marcha mantiene el modo y la banda de paso que necesita mientras usted resintoniza. Hacer clic en un marcador de frecuencia con un modo digital también arranca su decodificador. **Decoder ID**, encima de los botones, escucha durante medio minuto aproximadamente y nombra el modo de una señal desconocida con una cifra de confianza y las medidas que la apoyan; **Use** arranca el decodificador adecuado. Reconoce FT8, FT4, JS8, WSPR, CW, NAVTEX/SITOR-B, RTTY, RTTY meteorológico, PSK31, Olivia, fax HF, SSTV y DSC.

### FT8, FT4, FT2 y JS8

| Banda | FT8 | FT4 | JS8 |
|---|---|---|---|
| 160 m | 1.840 | — | 1.842 |
| 80 m | 3.573 | 3.575 | 3.578 |
| 40 m | 7.074 | 7.047 | 7.078 |
| 30 m | 10.136 | 10.140 | 10.130 |
| 20 m | 14.074 | 14.080 | 14.078 |
| 17 m | 18.100 | — | 18.104 |
| 15 m | 21.074 | 21.140 | 21.078 |
| 12 m | 24.915 | — | 24.922 |
| 10 m | 28.074 | 28.180 | 28.078 |

Frecuencias en MHz, dial en USB. FT2 está unos kHz por encima de FT4 (por ejemplo 7.052–7.062 y 14.084 MHz). Cada ciclo trae una nueva tanda de mensajes; un mensaje largo se abre completo con un clic en su fila, y **Farthest** muestra la mayor distancia decodificada. Estos modos están muy sincronizados: mantenga sincronizado el reloj de su ordenador, o la decodificación falla.

### WSPR

Frecuencias del dial (USB): 1.8366, 3.5686, 7.0386, 10.1387, 14.0956, 18.1046 y 21.0946 MHz. Elegir WSPR fija USB y una banda de paso de 1350–1650 Hz. Una barra muestra el slot de 2 minutos: cian mientras recoge, ámbar mientras decodifica, vacía mientras espera el siguiente minuto par.

### CW y QRSS

La CW está en la parte baja de cada banda de aficionado (7.000–7.040, 14.000–14.070, 21.000–21.080 MHz). Arrancar el decodificador pasa a CW; el interruptor **Browser — all signals** decodifica a la vez cada señal de CW entre 200 y 3000 Hz, una por línea. El capturador **QRSS** muestra balizas de CW muy lentas como una imagen a lo largo de minutos; su lista **Band** sintoniza las ventanas conocidas, la más activa en 10.140 MHz en 30 m.

| Banda | Centro de la ventana (kHz) |
|---|---|
| 2200 m | 137.70 |
| 630 m | 476.10 |
| 160 m | 1837.90 |
| 80 m | 3569.90 (Knights: 3500.85) |
| 60 m | 5288.55 |
| 40 m | 7039.90 (Knights: 7000.85) |
| 30 m | 10140.00, la más activa |
| 20 m | 14096.90 |
| 17 m | 18105.90 |
| 15 m | 21095.90 |
| 12 m | 24925.90 |
| 10 m | 28125.70 |
| 6 m | 50294.30 |

### FLDIGI

Una ventana para muchos modos de teclado: elija la **Variant** (Amateur RTTY, PSK31·63·125, Olivia/Contestia, FST4W, MFSK, MSK144, DominoEX, THOR, THROB, Hellschreiber, MT63, ALE 2G HAM, Packet, APRS), y luego el **Mode** o la velocidad donde la variante tenga varios. Donde tiene frecuencias de llamada, elija una en **Known frequency** y pulse **Tune**; si no, busque la señal en la cascada y use **⟳ Auto-tune Center**. Amateur RTTY, PSK y Olivia tienen **Browsers** que decodifican a la vez cada señal de la banda de paso. Packet a 300 Bd es USB por debajo de 30 MHz; 1200 Bd es FM por encima, y APRS muestra las estaciones en un mapa en directo.

| Variante | Centro | Velocidad | Notas |
|---|---|---|---|
| Amateur RTTY | 1000 Hz | 45,45 Bd, desplazamiento de 170 Hz | ITA2; **RTTY Browser** |
| PSK31·63·125 (BPSK/QPSK) | 1000 Hz | 31,25 / 62,5 / 125 Bd | Varicode; **PSK Browser** |
| Olivia / Contestia | 1000 Hz | según el modo (tonos / ancho de banda) | FEC robusta; **Olivia Browser** |
| FST4W | 1500 Hz | T/R 120–1800 s | balizas de señales débiles |
| MFSK16·32·64 | 1500 Hz | según el modo | **MFSK Browser** |
| MSK144 | 1500 Hz | T/R 15 / 30 s | dispersión meteórica |
| DominoEX, THOR | 1500 Hz | según el modo | FSK incremental |
| THROB | 1500 Hz | 1, 2 o 4 Bd | pares de tonos |
| Hellschreiber | 1500 Hz | según el modo | se dibuja como imagen |
| MT63 | 750, 1000 o 1500 Hz | MT63-500, -1000 o -2000, entrelazado corto o largo | robusto; MT63-1000 long es el más usado |
| ALE 2G HAM | 1625 Hz | 125 Bd | canales HFLINK |
| Packet / APRS | tonos 1200/2200 Hz, o 1700 Hz a 300 Bd | 1200 o 300 Bd | AX.25; APRS con mapa |

Si el texto de RTTY sale ilegible, pruebe primero **Invert mark / space**: el RTTY de aficionado y Maritime FSK lo dejan sin marcar, el RTTY meteorológico y el Naval RTTY lo necesitan marcado (sus preajustes lo hacen).

### SSTV, fax HF y NAVTEX

- **SSTV**: imágenes en 14.230 MHz (la frecuencia de llamada principal), 14.233, 21.340, 28.680, y 7.171 y 3.845 MHz en LSB. La banda lateral se elige por usted (LSB por debajo de 10 MHz, USB por encima); deje **Mode** en **Auto** para Martin, Scottie y Robot.

| Modo | Imagen | Duración |
|---|---|---|
| Martin M1 / M2 | 320×256 en color | 114 s / 58 s |
| Scottie S1 / S2 | 320×256 en color | 110 s / 71 s |
| Scottie DX | 320×256 en color | 269 s |
| Robot 36 / 72 | 320×240 en color | 36 s / 72 s |

- **HF FAX**: elija una estación (más de 20 en todo el mundo, como DDH3/DDK3 Alemania, SVJ4 Grecia, JMH Japón) y una frecuencia, y pulse **▶ Tune**; una tabla **Next Transmissions** cuenta hacia atrás hasta las próximas emisiones, en ámbar a menos de 3 minutos y en rojo a menos de 30 segundos.
- **NAVTEX**: 518 kHz (internacional, en inglés), 490 kHz (nacional) y cinco canales HF (4209.5, 6314, 8416.5, 12579, 16806.5 kHz); pulse **⇒ Tune & Set IF**.

### SERVICES

Una ventana para los servicios utilitarios, con una lista **Service**:

- **HFDL**: mensajes entre aviones y estaciones de tierra: posiciones, texto ACARS, conexiones. Elija una estación de tierra y una frecuencia, pulse **⇒ Tune & Set IF** y espere a los squitters de 32 segundos. Cada línea enlaza el avión con FlightAware, y **Map** muestra los aviones que informaron de una posición. Se oyen bien desde Europa de día: 17967 y 21955 kHz.
- **Maritime FSK / SITOR**, **Weather RTTY** (el Servicio Meteorológico Alemán, DWD, en 4583, 7646 y 10100.8 kHz) y **Naval RTTY**.
- **DSC** (llamadas de barcos), **Time Signals** (DCF77, MSF, RWM, WWV, WWVH), **HF Selcall**, **ALE 2G**, **AQC-ALE**, los **modos FSK** SITOR-A, ARQ-E y ARQ-E3, **STANAG 4285**, **MIL-STD-188-110A** y **3G ALE**.

| Servicio | Qué obtiene |
|---|---|
| Maritime FSK / SITOR | tráfico de estaciones costeras y mensajes de seguridad: 2174.5 kHz, NAVTEX 518/490 kHz y los canales SITOR de HF (4210 a 26100.5 kHz) |
| Weather RTTY | previsiones del DWD en inglés (4583, 7646, 10100.8 kHz) y en alemán (11039, 14467.3, 147.3 kHz), con las próximas emisiones |
| Naval RTTY (PBB CARB) | la emisión de disponibilidad de canales de la Real Armada de los Países Bajos, 18 frecuencias de 2474 a 20098 kHz |
| DSC | llamadas selectivas digitales de barcos: socorro, urgencia, seguridad y rutina, con posiciones |
| Time Signals | fecha y hora de DCF77 (77.5 kHz) y MSF (60 kHz), WWV/WWVH (2.5–25 MHz) con DUT1, RWM (4996, 9996, 14996 kHz) solo sincronización; de uno a dos minutos con buena señal |
| HF Selcall | llamadas selectivas de Codan, Barrett y otras redes terrestres y marítimas (CCIR 493-4) |
| ALE 2G, AQC-ALE, 3G ALE | establecimiento automático de enlace de redes HF |
| SITOR-A, ARQ-E, ARQ-E3 | modos FSK utilitarios |
| STANAG 4285, MIL-STD-188-110A | módems militares de tono serie; STANAG 4285 encuentra solo su velocidad y su entrelazado |

Cada servicio fija su propio modo y filtro, y tiene su propia lista de frecuencias conocidas con **⇒ Tune & Set IF**.

### Consejos

- Sintonice la frecuencia que propone el panel del decodificador, en el modo indicado; la mayoría de los modos digitales usan USB.
- NR, NB, NS, AN y AI nunca llegan a los decodificadores, y los decodificadores siguen funcionando con la página silenciada, así que puede silenciar el altavoz y dejar un decodificador o una captura QRSS recogiendo.
- **Alt + Mayús + R** lee en voz alta el texto decodificado.

Capítulo completo: [Decodificadores](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/DECODERS.md)

## 11. RADE y DRM

### FreeDV RADE

**RADE** es la voz digital de FreeDV: habla clara desde señales débiles de HF en unos 1,5 kHz. Las dos versiones se decodifican en el servidor de la estación con un pequeño ayudante que instala `install_rade.sh` (el instalador lo ofrece):

- **RADE2**: RADE V2, el modo estable de FreeDV 3.0 y posteriores, siempre USB. Sigue sonando hasta unos −6 dB de SNR.
- **RADE1**: RADE V1; la primera pulsación en USB, el modo por defecto en todas las bandas, como en FreeDV; la segunda en LSB, para una estación que aún transmite así; la tercera lo apaga.

Pulse el botón y sintonice la estación en su frecuencia USB (en 40 m, 7.174 MHz). El panel muestra cuándo el decodificador está sincronizado y la relación señal/ruido. Con V2 aparece una indicación **Tune up / Tune down 62 Hz** cuando la frecuencia está desviada una portadora. Cualquier otro botón de modo apaga RADE. La lista **FreeDV Reporter** muestra las estaciones que están en el aire ahora; un clic en una sintoniza allí y elige sola la versión de RADE adecuada. La voz V1 y V2 sale al mismo nivel. El panel muestra también los indicativos leídos de las pasadas (*Heard INDICATIVO · SNR · hora UTC*).

El sysop mantiene los decodificadores al día con `./install_rade.sh`, `./update_rade.sh` (solo V2) o el botón **SOFTWARE UPDATE** del Dashboard; System Health muestra si V1 y V2 están listos. Con **FreeDV Reporter, receive only** marcado en System Health, la estación aparece en qso.freedv.org como estación de solo recepción: una fila por cada frecuencia en la que los oyentes decodifican RADE, como máximo 4, con los indicativos oídos.

Capítulo completo: [RADE README](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/RADE_README.md)

### NORA V2

**NORA V2** es una voz digital neuronal de Pieter Ibelings, N4IP: voz a partir de señales débiles de HF en menos de 1 kHz en USB. Se decodifica en su propio navegador, no en el servidor, así que la estación no necesita instalar nada para ella.

Pulse **NORA** junto al encabezado Mode (o elija **Nora v2** en la lista Decoder, después de DRM) y sintonice la frecuencia de la estación (en 40 m, 7,177 MHz); el decodificador la encuentra hasta unos 150 Hz desviada. La primera vez el navegador carga el decodificador (unos 7 MB, que se guardan para las visitas siguientes). El panel muestra cuándo el decodificador está sincronizado, la relación señal/ruido y los indicativos oídos. **NORA Map** lista las estaciones NORA que están en el aire, de hamdv.rfcake.com; **RADE too**, marcada por defecto, añade las estaciones RADE, y un clic en una frecuencia sintoniza allí e inicia el decodificador adecuado.

Con **NORA map (hamdv.rfcake.com), receive only** marcada en System Health, la estación aparece en ese mapa como estación de solo recepción mientras haya oyentes decodificando NORA V2, como en FreeDV Reporter. Está desactivada por defecto y es independiente de FreeDV Reporter.

Capítulo completo: [RADE README — NORA V2](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/RADE_README.md#nora-v2)

### Mondrian

**Mondrian**, del mismo autor, es el modo más ancho: 2,3 kHz en USB (350–2650 Hz), con mejor sonido cuando hay espacio y buena señal. Pulse **MOND** junto a **NORA** (o elija **Mondrian** en la lista Decoder) y sintonice la frecuencia de la estación; el decodificador la encuentra hasta unos 200 Hz desviada. Se decodifica en su navegador con los pesos de Mondrian Lite (3,2 MB, se cargan una vez) y comparte la ventana de NORA, la lista **NORA Map** y la aparición en el mapa.

Capítulo completo: [RADE README — Mondrian](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/RADE_README.md#mondrian)

### PACE V1

**PACE V1**, del mismo autor, es el modo para señales débiles: una sola portadora de solo 600 Hz en USB (1200–1800 Hz), con la que en las pruebas del autor aún pasan la mayoría de las palabras a −8 dB. Pulse **PACE**, el segundo botón junto al encabezado Mode, después de AUTO (o elija **PACE v1** en la lista Decoder), y sintonice con cuidado la frecuencia de la estación; el decodificador la encuentra hasta unos 50 Hz desviada. Se decodifica en su navegador con los pesos del autor (6,9 MB, se cargan una vez) y comparte la ventana de NORA, la lista **NORA Map** y la aparición en el mapa (modo PACEV1).

Capítulo completo: [RADE README — PACE V1](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/RADE_README.md#pace-v1)

### AUTO

**AUTO**, el primer botón junto al encabezado Mode (también en `/mobile`), pone en marcha él mismo el decodificador de voz digital adecuado. Mira las estaciones que el NORA map y FreeDV Reporter notifican a menos de 300 Hz de la frecuencia (filas actualizadas en los últimos 15 minutos; `/mobile` usa solo el NORA map), prefiere la estación que transmite ahora o la más reciente, pone en marcha su decodificador y sintoniza la estación. Una resintonía a mano a menos de 300 Hz vuelve a la estación; si no hay nada notificado, el receptor pasa a USB y el botón se vuelve ámbar. Una estación algo fuera de frecuencia se recibe donde está, solo durante ese cambio: la frecuencia mostrada no se mueve. Pulse de nuevo **AUTO** para apagarlo; el decodificador sigue funcionando.

Capítulo completo: [RADE README — AUTO](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/RADE_README.md#auto)

### DRM

**DRM** (Digital Radio Mondiale) es la radiodifusión digital en onda corta y onda media. Se decodifica en el servidor de la estación, así que suena en cualquier navegador, incluido xHE-AAC.

1. Pulse **DRM**. El modo indica DRM y la banda de paso cubre todo el canal de 10 kHz.
2. Elija una emisión en el selector y haga clic en **⇒ Tune**, o sintonice usted mismo el centro de un canal DRM.
3. Mire las luces: en cuanto **Audio** está en verde, sale el sonido.

El selector muestra el horario del DRM Reception Project, renovado cada hora, con primero las emisiones dirigidas hacia esta estación. El panel muestra las luces de sincronización (Signal, Time, Frame, FAC, SDC, Audio), el **WMER** (desde unos 10 dB el audio se decodifica), MER, SNR, el modo de robustez, el ancho de banda, la QAM, la protección y el códec, y el nombre, el idioma y el mensaje de texto de la emisora. Mientras DRM está activo, el audio propio del receptor queda silenciado. El sysop compila el decodificador con `./setup-drm.sh` y fija en el Dashboard cuántos oyentes DRM pueden decodificar a la vez (1–20).

Capítulo completo: [Decodificadores](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/DECODERS.md)

## 12. Recepción en diversidad, software KiwiSDR, control del transceptor

### Recepción en diversidad

Combine su receptor con un segundo receptor en otro lugar y escuche el que tenga la mejor señal en cada momento. Cuando un sitio cae en un desvanecimiento, el otro normalmente no. Es una selección, con un breve fundido en cada cambio, y el volumen de la voz se iguala para que un cambio no dé un salto.

1. Abra el panel **Receive Diversity** bajo las ventanas de los decodificadores.
2. Elija el tipo del segundo receptor: **PhantomSDR+** (`host:9000`), **KiwiSDR** (`host:8073`), **UberSDR** (su puerto web normal) o **WebSDR** (`host:8901`).
3. Escriba su dirección, o elija una que guardó, y pulse **Start**.
4. Sintonice su propio receptor como siempre; el segundo sigue la frecuencia, el modo y la banda de paso.

Todo funciona en el navegador del oyente; solo un WebSDR como socio necesita el relé WebSDR de la estación. Escucha de uno a tres segundos por detrás del tiempo real, y los decodificadores siguen usando el receptor local. Lo que gana es continuidad en un trayecto con desvanecimientos, y a menudo menos ruido local, no una señal más fuerte.

Capítulo completo: [Recepción en diversidad](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/RECEIVE_DIVERSITY.md)

### Software KiwiSDR

Con `[kiwi_emulation] enabled = true` en la configuración del receptor, los programas escritos para KiwiSDR (AetherSDR, kiwiclient, kiwirecorder y otros) se conectan directamente a la estación, en el mismo puerto, con resintonía real, cascada, S-meter e IQ. Está desactivado hasta que lo active.

Capítulo completo: [Emulación de cliente KiwiSDR](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/Aether_config.md)

### Control del transceptor

Mantenga su propio transceptor y un receptor en la misma frecuencia, modo y ancho de filtro: gire el dial del equipo y la cascada le sigue; haga clic en una señal y el equipo sintoniza allí; el receptor puede silenciarse mientras transmite. Solo mueve su propia sesión de escucha. Tres maneras:

- **Desktop PhantomSDR+**, la aplicación de escritorio para Linux y Windows, con su menú **Rig**: soporte integrado para equipos Icom, Yaesu, Kenwood, Elecraft, FlexRadio y QRP Labs, más de 300 equipos mediante Hamlib, rigctld o flrig, e Icom LAN/WiFi. La versión 7.0 también controla 24 equipos Icom, Kenwood y Yaesu más antiguos mediante un cable CI-V o CAT, y muestra la cascada y el S-meter del propio equipo donde los envía.
- El botón **TCI-CAT** de la página del receptor: **TCI** para ExpertSDR, AetherSDR, Thetis o cualquier equipo Hamlib mediante el puente incluido, o **Direct USB** directo al equipo por su cable USB (Chrome, Edge, Opera o Firefox 151+, en una página https://), con **CAT Sync**, **Split** y **Mute on TX**.
- La **CATsync Tool**, un programa aparte para Windows que sincroniza frecuencia y modo.

Capítulo completo: [Control del transceptor](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/RIG_CONTROL.md)

## 13. Proteger la estación

### Límites de conexión

Un receptor público puede saturarse por una dirección que abre muchas sesiones. Tres capas lo defienden:

1. **El receptor**: límites por dirección en `[limits]` de su configuración:

```toml
[limits]
per_ip=3            # oyentes a la vez desde una dirección
per_ip_sockets=0    # sockets a la vez; 0 significa per_ip * 4 + 4
per_ip_rate=40      # conexiones nuevas por minuto desde una dirección
per_ip_ban_s=600    # segundos que se rechaza una dirección que supera la tasa
```

Todo está desactivado hasta que lo fije; tres oyentes por dirección es un buen comienzo. El ordenador de la propia estación nunca se limita, y detrás de `proxy.py` los límites cuentan la dirección real del visitante.

2. **El kernel**: `setup-firewall.sh` añade una capa nftables opcional que descarta una avalancha antes de que el servidor lea un solo byte, y que no puede dejarle fuera de su propia máquina.
3. **El navegador**: a un oyente rechazado se le dice por qué, y la página no lo reintenta sola.

Los bloqueos del panel, de direcciones sueltas y de redes enteras, se suman a esto.

Capítulo completo: [Límites de conexión](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/CONNECTION_LIMITS.md)

### Protección térmica

Un WebSDR mantiene la CPU ocupada todo el día. La protección térmica lee la temperatura de la CPU cada 2 segundos y sube una escalera: avisar, frenar (bajar el reloj de la CPU un 20 %), detener el servidor, y reiniciarlo cuando la CPU se ha mantenido fría 5 minutos. Los umbrales salen de su propia CPU.

| Modo | Avisa | Frena | Detiene | Reinicia |
|---|:--:|:--:|:--:|:--:|
| `log` (por defecto) | ✓ | — | — | — |
| `throttle` | ✓ | ✓ | — | — |
| `stop` | ✓ | ✓ | ✓ | — |
| `stop+restart` | ✓ | ✓ | ✓ | ✓ |

Viene en modo `log`, que solo escribe en `crash.log` lo que habría hecho: nada queda protegido hasta que elija un modo. Compruebe primero con `python3 thermal_guard.py --once`, déjela en `log` unos días y luego ármela: panel → **Settings** → **THERMAL GUARD** → **MODE** → `stop+restart`, el modo recomendado para una estación pública y desatendida. Tras dos paradas térmicas en una hora deja de reiniciar sola y deja el servidor parado para que usted lo revise.

Capítulo completo: [Thermal Guard](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/THERMAL_GUARD.md)

### Estadísticas

El servidor de estadísticas opcional recoge estadísticas de oyentes para la página pública **Statistics**; la página **Visitors** del panel guarda estadísticas privadas para el sysop: visitantes, sesiones, horas de escucha, horas de más actividad y países.

Capítulo completo: [Servidor de estadísticas](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/sdr-stats/readme_es.md)

## 14. Solución de problemas

### Para oyentes

| Problema | Pruebe |
|---|---|
| No hay sonido | Pulse el botón de inicio; compruebe que la pestaña del navegador y el ordenador no están silenciados; haga clic en una señal fuerte; pruebe otro modo; recargue la página (F5). |
| Sonido distorsionado | Baje el volumen, use el modo correcto (una señal AM en AM), estreche el filtro. |
| El sonido se corta o va con retraso | Suba el búfer un paso; use Wi-Fi o cable en lugar de datos móviles; cierre otras pestañas. |
| La cascada se para | Compruebe la conexión, cierre otras pestañas, recargue la página. |
| Un decodificador no muestra nada | Sintonice la frecuencia que propone su panel, en el modo indicado; para FT8, FT4 y WSPR compruebe el reloj de su ordenador. |
| *Disconnected … without activity* | El Time Limiter de la estación; pulse **Connect again**. |
| *You disconnected* / *The sleep timer disconnected you* | Su propio **⏻ Disconnect** o el temporizador de apagado; pulse **Connect again**. |
| *This receiver refused the connection* | El límite de conexiones de la estación (todos los que comparten su conexión a internet cuentan como una dirección), o una página desactualizada; cierre otras pestañas abiertas en la misma estación y recargue. |

### Para sysops

| Problema | Compruebe |
|---|---|
| La instalación falló | Lea `install.txt`: muestra qué paso falló y por qué. Ejecute el instalador de nuevo tras corregirlo. |
| El receptor no arranca | `tail -f logwebsdr.txt`; ¿está conectado el receptor? Ejecute `./stop-websdr.sh`, y luego el script de arranque otra vez. |
| No se encuentra el dispositivo | Desconéctelo y vuelva a conectarlo; cierre sesión y vuelva a entrar tras la instalación (permisos de grupo). Un RTL-SDR no debe estar tomado por el controlador DVB-T del kernel, ni un RSP1A por el controlador msi2500 del kernel; `logwebsdr.txt` muestra qué controlador eligió el script de arranque. |
| La página no abre desde otros ordenadores | El cortafuegos, y la redirección del puerto público (9000) en el router. |
| Puerto ya en uso | Otro programa o una segunda copia del receptor: `./stop-websdr.sh`, y arranque de nuevo. |
| No hay dispositivo OpenCL | `clinfo` no lista ninguno: instale el paquete OpenCL del controlador gráfico, o funcione con `accelerator = "none"`. |
| CPU alta, el audio se corta para todos | Use OpenCL; reduzca los slots del envío de spots; revise la protección térmica y la página Graphs. |
| El panel de administración no abre | `sudo systemctl status phantomsdr-admin phantomsdr-proxy`; reinícielos. |
| https no funciona | `bash setup-https.sh --status`; puertos 443 y 80 redirigidos, el nombre DNS apunta a su dirección. |
| Algo va mal tras una actualización | `./update.sh --restore LAST`, o **⬆ SOFTWARE UPDATE… → Go Back…** en el Dashboard. |
| La compilación se para tras una actualización | Una instalación antigua necesita bibliotecas más nuevas: ejecute otra vez `./install.sh`. |

Capítulos completos: [Guía de instalación](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/INSTALLATION.md), [Guía del usuario](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/USER_GUIDE.md)

## 15. Los comandos de un vistazo

Ejecútelos desde dentro de la carpeta `PhantomSDR-Plus`.

### Instalar y configurar

| Comando | Qué hace |
|---|---|
| `bash install.sh` | instalador completo para Ubuntu/Debian (`install_fedora.sh`, `install_arch.sh`, `install_opensuse.sh` para los demás) |
| `bash configure-station.sh` | vuelve a hacer las preguntas de la estación y reescribe cada archivo de configuración |
| `bash configure-station.sh --show` | muestra las respuestas actuales |
| `bash configure-station.sh --proxy-guide` | guía para una estación detrás de su propio proxy inverso |
| `./add-receiver.sh` | añade un receptor más |
| `./setup-rtlsdr.sh`, `./setup-rsp1a.sh`, `./setup-airspyhf.sh`, `./setup-fobos.sh`, `./setup-hackrf.sh`, `./setup-rx888-udev.sh` | instalan o reinstalan el controlador de un receptor |
| `./install_rade.sh` | instala o actualiza los decodificadores FreeDV RADE |
| `./setup-drm.sh` | compila el decodificador DRM |
| `bash setup-https.sh` | configura https:// con Caddy (`--status` lo comprueba) |
| `bash setup-autostart.sh` | arranca el receptor con el sistema (`--status`, `--remove`) |

### Funcionamiento

| Comando | Qué hace |
|---|---|
| `./start-rx888mk2.sh` (o el script de arranque de su receptor) | arranca o reinicia el receptor con su watchdog |
| `./start-all.sh` | arranca cada receptor de `receivers.toml` |
| `INSTANCE=vhf ./start-rtl.sh` | arranca el receptor adicional configurado en `instances/vhf/` |
| `./stop-websdr.sh` | detiene cada receptor (`./stop-websdr.sh vhf` solo ese) |
| `RADE_ENABLED=0 ./start-rx888mk2.sh` | arranca sin el ayudante RADE (`DRM_ENABLED=0` sin DRM) |
| `tail -f logwebsdr.txt` | sigue el registro del receptor |
| `./recompile.sh --both` | recompila el servidor y la página (`--backend`, `--frontend`) |

### Actualizar

| Comando | Qué hace |
|---|---|
| `bash update.sh` | informa de lo que cambiaría, y luego pregunta |
| `./update.sh --check` | solo informe (salida 10 = hay una actualización pendiente) |
| `./update.sh --apply --yes` | actualiza sin preguntar; se conservan sus archivos editados |
| `./update.sh --restore LAST` | repone la versión anterior a la última actualización |
| `./update.sh --from FILE` | actualiza desde un `.zip`/`.tar.gz` o carpeta descargados |
| `./update_rade.sh` | actualiza el decodificador RADE V2 (`--revert` repone el anterior) |

### Panel de administración y protección

| Comando | Qué hace |
|---|---|
| `./setup_admin.sh` | configura el panel de administración |
| `./setup_admin.sh --sudoers` | permite al panel reiniciar los servicios de la estación (una vez, antes de actualizar desde el panel) |
| `sudo systemctl restart phantomsdr-admin phantomsdr-proxy` | reinicia el panel y el proxy; los receptores siguen funcionando |
| `sudo journalctl -u phantomsdr-admin -f` | sigue el registro del panel |
| `python3 thermal_guard.py --once` | muestra lo que mide la protección térmica y sus umbrales |
| `./setup-firewall.sh` | la protección opcional contra avalanchas en el kernel (nftables) |
| `./waterfall.sh` | cambia el nivel mínimo por defecto de la cascada |
| `./smeter_theme.sh` | elige el aspecto por defecto del S-meter |

Capítulo completo: [Apéndice](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/Appendix.md)

## 16. Dónde leer más

La documentación completa está en GitHub, en siete idiomas: <https://github.com/sv1btl/PhantomSDR-Plus/tree/main/docs>

| Capítulo | Trata de |
|---|---|
| [Guía de instalación](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/INSTALLATION.md) | requisitos, instaladores, configuración, receptores, actualización, solución de problemas |
| [Panel de administración](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/ADMIN_PANEL_SETUP.md) | cada página del panel |
| [Guía del usuario](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/USER_GUIDE.md) | cada control de la página del receptor |
| [Decodificadores](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/DECODERS.md) | cada decodificador, sus frecuencias y ajustes |
| [RADE README](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/RADE_README.md) | FreeDV RADE V1 y V2 |
| [Varios receptores](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/MULTI_RECEIVER.md), [Dos ordenadores](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/TWO_COMPUTERS.md), [HTTPS](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/HTTPS.md) | estaciones más grandes y acceso seguro |
| [Recepción en diversidad](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/RECEIVE_DIVERSITY.md), [Control del transceptor](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/RIG_CONTROL.md), [Emulación KiwiSDR](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/Aether_config.md) | escuchar con dos receptores, con su propio equipo, con software KiwiSDR |
| [Límites de conexión](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/CONNECTION_LIMITS.md), [Thermal Guard](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/THERMAL_GUARD.md), [Servidor de estadísticas](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/sdr-stats/readme_es.md) | proteger y vigilar la estación |
| [Apéndice](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/Appendix.md) | cada comando en una tabla |
