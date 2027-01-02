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

### Qué necesita el ordenador

| | Mínimo | Recomendado | Para un RX888 en 0–30 MHz con muchos oyentes |
|---|---|---|---|
| CPU | dos núcleos, 2 GHz | cuatro núcleos (Ryzen 5 2600, Intel i5-6500T o mejor) | seis núcleos o más |
| Memoria | 4 GB | 8 GB | 16 GB |
| Disco | 10 GB libres | 20 GB en un SSD | un SSD NVMe |
| Gráfica | — | AMD o NVIDIA con OpenCL | una GPU dedicada con OpenCL o CUDA |
| Red | 100 Mbit/s | 1 Gbit/s | 1 Gbit/s o más |

Ubuntu 24.04 LTS es el sistema recomendado; también se admiten Ubuntu 22.04 y 26.04, Debian 12 y 13, el último Fedora, Arch y openSUSE Tumbleweed (no Leap). La subida de su línea importa más que la bajada: cada oyente recibe un flujo de audio y cascada.

### Notas para cada receptor

El instalador prepara el controlador del receptor que elija. En una estación ya instalada, el propio script de preparación del receptor hace el mismo trabajo por sí solo; cada uno instala el controlador, añade una regla udev y el grupo `plugdev`, para que el receptor nunca necesite `sudo`. **Cierre la sesión y vuelva a entrar una vez** después, para que el grupo tenga efecto. Los scripts pueden volver a ejecutarse en cualquier momento para actualizar el controlador.

| Receptor | Script de preparación | Script de inicio | Comprobar que se ve |
|---|---|---|---|
| RX888 MkII | lo compila el instalador; `./setup-rx888-udev.sh` para las reglas | `start-rx888mk2.sh` | el registro muestra `rx888_stream running` |
| RTL-SDR (`RTL_V4=y` para un Blog V4) | `./setup-rtlsdr.sh` | `start-rtl.sh` | `rtl_test` |
| SDRplay RSP1A | `./setup-rsp1a.sh` | `start-rsp1a.sh` | `SoapySDRUtil --find="driver=soapyMiri"` |
| RigExpert Fobos SDR | `./setup-fobos.sh` | `start-fobos-hf.sh` (HF) o `start-fobos.sh` (RF) | `SoapySDRUtil --find="driver=fobos"` |
| Airspy HF+ | `./setup-airspyhf.sh` | `start-airspyhf.sh` | `SoapySDRUtil --find="driver=airspyhf"` |
| HackRF One | `./setup-hackrf.sh` | `start-hackrf.sh` | `hackrf_info` |

- **RX888 MkII.** Tras instalar las reglas, desconecte y vuelva a conectar el dispositivo una vez. Muestrea 0–30 MHz directamente a 60 MSPS, el caso más pesado para el ordenador: se recomienda mucho una tarjeta gráfica con OpenCL.
- **RTL-SDR.** Si no se encuentra, puede tenerlo ocupado el controlador DVB-T del núcleo (`lsusb | grep Realtek` muestra si está conectado); el script de preparación pone ese controlador en lista negra.
- **SDRplay RSP1A.** El script de preparación instala el controlador de código abierto y pone en lista negra los controladores `msi2500` y `msi001` del núcleo, que de otro modo ocuparían el dispositivo. Una estación ya preparada con la API propia de SDRplay la conserva: `start-rsp1a.sh` elige por sí mismo, y `grep "RSP1A driver" logwebsdr.txt` muestra cuál usó.
- **RigExpert Fobos.** Transmite un camino cada vez: `start-fobos-hf.sh` para las entradas de HF, 0–25 MHz por muestreo directo, y `start-fobos.sh` para 25–6000 MHz; arrancar uno detiene el otro. El camino de HF es tan pesado como el RX888 y su configuración usa OpenCL; en un ordenador sin él ponga `accelerator = "none"`.
- **Airspy HF+** transmite 912 kHz de IQ.
- **HackRF One** transmite una ventana cada vez: el centro y la frecuencia de muestreo de la línea `RX_ARGS` de `start-hackrf.sh` deben coincidir con `frequency` y `sps` de `config-hackrf.toml`, y la configuración necesita `format = "s8"`.

Más receptores en el mismo ordenador (por ejemplo un RX888 para HF y un RTL-SDR para 2 m) se añaden con `add-receiver.sh` (capítulo 7).

### Cuando el instalador se detiene

El instalador muestra cada paso con su veredicto y escribe el informe en `install.txt`. Cuando un paso falla, lea las líneas encima de su veredicto: un paquete que falta o una descarga que agotó el tiempo es la causa habitual; corríjalo y ejecute de nuevo el instalador. Las respuestas a las preguntas de la estación se guardan en `station.conf`, y el `.toml` del receptor y la información de la estación se escriben a partir de ellas, así que un cambio en ellos corresponde a `bash configure-station.sh`.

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

### Qué ocurre al arrancar

El script de inicio arranca el receptor bajo su watchdog, y luego los ayudantes que le pertenecen: el ayudante RADE para los decodificadores RADE y, donde está instalado, el ayudante DRM. Prueba el SDR hasta tres veces antes de rendirse, y el registro dice qué controlador y qué ajustes se usaron. A un receptor que se detiene lo vuelve a arrancar el watchdog, así que un fallo cuesta a los oyentes una recarga. `./stop-websdr.sh` detiene también el watchdog, así que nada vuelve solo; en una estación con varios receptores `./stop-websdr.sh <name>` detiene solo ese. En el panel de administración, **Settings** tiene **▶ START** y **■ STOP** para el script de inicio por defecto, y la página **Receivers** detiene o arranca cada receptor; **System Health** del Dashboard muestra cada receptor en el aire o no, con su tiempo en marcha.

Un receptor de prueba que no debe molestar a la estación en marcha necesita su propio nombre de instancia (`PHANTOMSDR_INSTANCE=<name>` delante de la orden), para que su chat y sus ayudantes queden separados de los del receptor en directo.

### Cuando no arranca

- Lea primero `logwebsdr.txt`: las últimas líneas casi siempre nombran la causa.
- Errores de OpenCL: ponga `accelerator = "none"` en el `.toml` del receptor para comprobar el resto de la estación, y luego instale el controlador OpenCL de su tarjeta gráfica.
- No se encuentra el SDR: desconéctelo y vuelva a conectarlo, y conecte un dispositivo USB 3 a un puerto USB 3.
- La página se abre en la estación pero no desde fuera: compruebe el reenvío del puerto 9000 en el router y el cortafuegos del ordenador; `./setup_admin.sh --firewall` lo abre en Fedora y openSUSE.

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

### Las alertas en detalle

Un vigilante dentro del panel de administración revisa la estación cada 30 segundos. Cada evento tiene su propia casilla:

| Evento | Cuándo se envía |
|---|---|
| **off the air** | un receptor no ha respondido durante un minuto aproximadamente (dos comprobaciones seguidas) |
| **back on air** | vuelve a responder |
| **restarted** | responde como un proceso nuevo: reiniciado por el watchdog, un script de inicio o la protección térmica |
| **thermal guard** | la protección térmica cambia de etapa (normal, warn, throttle, stopped) |
| **crash.log** | el `crash.log` de algún receptor recibe una entrada nueva; el mensaje lleva sus últimas líneas |

La misma alerta se envía como mucho una vez cada 5 minutos. La primera comprobación tras iniciarse el panel solo aprende el estado actual, así que reiniciar el panel no envía nada. Para el **e-mail**, rellene el servidor SMTP de su proveedor, el puerto y la seguridad (SSL en el puerto 465, STARTTLS en el 587), el usuario, la contraseña y **TO**; **FROM** puede ser una dirección completa, `Nombre <dirección>`, o solo un nombre, y entonces **USER** debe ser una dirección completa. **✉ SEND TEST** guarda primero el formulario y luego dice, para cada canal, si el mensaje salió o qué falta todavía. Los ajustes se guardan en `admin_config.json`, el archivo privado del panel, que nunca forma parte de una copia de seguridad ni de una actualización; una contraseña o token guardados se muestran como `********` y quedan como están salvo que escriba uno nuevo.

### Copia de seguridad y restauración en detalle

**DOWNLOAD BACKUP** entrega un zip llamado `phantomsdr-settings-<call>-<date>.zip`. Contiene cada `*.toml` de la instalación (las configuraciones de los receptores y `receivers.toml`), `station.conf`, `frontend/site_information.json`, `frontend/src/bands-config.js`, `markers.json`, `autorun.json` (informe de spots), `websdr_relay.json`, `drm.json`, las dos listas de bloqueos y, para cada receptor adicional, su `config.toml`, `instance.env` y `markers.json`, con un `BACKUP-INFO.json` que indica la fecha, el ordenador y los archivos. La contraseña de administración, los secretos de las alertas, los registros y el propio programa nunca van dentro.

**RESTORE** solo vuelve a escribir archivos de esa misma lista; cualquier otra cosa del zip se omite y se nombra. Antes de reemplazar un archivo, el actual se copia en `admin-backups/restore-<date-time>/`, de modo que una restauración equivocada se puede deshacer a mano. La respuesta dice qué hacer después: reiniciar los receptores tras un `.toml`, `instance.env` o `station.conf`; reconstruir la página con `./recompile.sh --frontend` tras la información de la estación o los ajustes de bandas; reiniciar `phantomsdr-websdr-relay` tras los ajustes del relay.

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

### El horario en detalle

En **BANDS & MODES**, la tarjeta **SCHEDULE** tiene una fila por cada banda y modo marcados, con 24 casillas para las horas 00 a 23 UTC. Una casilla marcada significa que esa plaza decodifica e informa en esa hora; en las otras horas duerme con su conexión al receptor cerrada, así que no cuesta CPU ni ocupa plazas de oyente del receptor. Una plaza con todas las horas marcadas funciona todo el día, y así empieza cualquier configuración existente.

- Haga clic en una casilla para marcarla o desmarcarla, o arrastre sobre varias. **24h** marca todas las horas, **Clear** ninguna.
- **Day** y **Night** significan 06–18 y 18–06 hora *solar* local en su locator (para KM17, Day es aproximadamente 04–15 UTC). La hora solar vale para cualquier estación y no cambia con el horario de verano.
- El botón de banda de una fila (por ejemplo **→ 20m**) da las mismas horas a los otros modos marcados de esa banda.
- **show local time** rotula las columnas en la hora de su navegador; el horario en sí se guarda siempre en UTC.
- La fila **AT ONCE** cuenta las plazas que funcionan en cada hora. Un número rojo supera **MAX SLOTS**, y **SAVE CONFIG** se niega hasta que lo corrija. MAX SLOTS limita las plazas que funcionan a la vez, no a lo largo del día, así que un horario permite que más bandas compartan el mismo ordenador.
- El punto delante de cada fila es verde mientras esa plaza decodifica, ámbar mientras abre para su próxima hora o cierra, y gris mientras duerme o el demonio está detenido.

Una plaza abre un poco antes de su primera hora, unos 25 segundos para FT8 y JS8 y algo más de 2 minutos para WSPR, para que el primer ciclo de la hora se decodifique; cierra unos segundos después de su última hora. Una conexión que se cae, porque el receptor se reinició por ejemplo, se vuelve a abrir tras 30 segundos.

### Arranque automático, contadores y límites

Con **Start automatically after a reboot or crash** marcado y guardado, el panel de administración arranca el demonio un minuto después de arrancar él mismo, y luego comprueba cada minuto que sigue funcionando. **STOP siempre gana**: tras STOP el demonio queda apagado, reinicios incluidos, hasta que pulse START, y la tarjeta de estado indica `ON, held by STOP`. Un demonio que muere cinco veces en 15 minutos se deja en paz durante 30 minutos.

Las fichas bajo **SPOTS UPLOADED PER DECODER** cuentan los spots subidos desde el último arranque del demonio. El número junto a cada casilla es el total histórico de esa banda y modo; en ámbar con un punto delante (`·123`) significa decodificado pero aún no subido, lo normal entre subidas. **FREE ALL SLOTS** desmarca todo, apaga los dos destinos, detiene el demonio y borra los contadores históricos; no se puede deshacer.

El demonio es ligero, pero el límite real es el receptor: un RX888 a 30 MHz necesita OpenCL. WSPR es lo que más cuesta, unos 30 segundos de un núcleo por banda y plaza, así que en un ordenador de cuatro núcleos limítese a unas seis plazas FT8/FT4 y tres plazas WSPR a la vez, y vigile la página Graphs.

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

**Cómo elige el proxy el receptor.** Cada receptor es un servidor completo, con su propio SDR, su configuración y su puerto interno; `proxy.py` lee `receivers.toml` y envía cada petición a uno de ellos. Decide primero por `?rx=<id>` en la dirección (la página lo añade a todo lo que abre, para que una pestaña se quede en su receptor), luego por la cookie `rx`, luego por el nombre de host si un receptor lo lista en `hostnames`, y si no toma el receptor por defecto.

**Arrancarlos.** `./start-all.sh` arranca cada receptor que tiene `launcher`; ponga el **Default start script** del panel de administración en `start-all.sh`, para que su Restart y la protección térmica devuelvan todos los receptores y no solo el principal. Mientras un receptor está detenido su botón desaparece de la página, y vuelve cuando el receptor funciona de nuevo; con un solo receptor en marcha, la línea *Receivers:* desaparece. El ayudante RADE pertenece solo al receptor principal.

**Qué ven los oyentes en cada receptor.** Una página en un segundo receptor carga su propio `site_information.json`, así que sus botones de banda, su frecuencia inicial, su lista de usuarios y los datos de la estación son los suyos, y las ventanas *Connected Users* y *User Statistics* muestran el receptor de la página en la que están. Por encima de 30 MHz los S-meters marcan unidades S de VHF (S9 a −93 dBm, la norma de la IARU Región 1); la cifra en dBm nunca cambia. Para un RTL-SDR, `add-receiver.sh` escribe una calibración inicial a ganancia fija, así que compruébela con una señal conocida y vuelva a calibrar si cambia la ganancia.

**Cuántos caben.** El software no pone límite; el hardware sí. Un RTL-SDR usa un 5–10 % de un núcleo y unos 38 Mbit/s de USB. Todos los dispositivos USB 2 comparten un bus de 480 Mbit/s, así que tres o cuatro RTL-SDR por bus es una cifra segura; añádalos de uno en uno y use un hub alimentado a partir de dos. Un segundo receptor de banda ancha compite con el primero por USB 3, CPU y GPU. Los oyentes cuestan más que los receptores: cada uno consume CPU y subida en el receptor que usa.

**Trampas.** Dos llaves RTL-SDR Blog V4 indican el mismo número de serie: dé a cada una el suyo con `rtl_eeprom -s <serial>`, con una sola llave conectada cada vez, y nómbrela en `instance.env`, o tras un reinicio pueden intercambiar receptores. Un cliente KiwiSDR siempre llega al receptor por defecto, así que deje `[kiwi_emulation]` apagado en los demás. Dé a cada receptor su propio nombre en `[websdr]`, y detrás del proxy ponga `[websdr] public_port` al puerto que usan los oyentes, o el directorio anunciará el interno.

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

**Conviene saber.** Cada ordenador mantiene su propio panel de administración; arranque, detenga y actualice el segundo receptor desde el suyo. La página **Users** del ordenador público lista los oyentes de los dos ordenadores, y su columna **RX** dice qué receptor usa cada uno. RADE, DRM y las estadísticas vienen del ordenador público para los dos receptores, y los programas Kiwi siempre llegan al receptor principal. Desactive las entradas de directorio propias del segundo receptor en su configuración (`register_online=false` bajo `[websdr]`, `enabled=false` bajo `[websdr.org]`).

| Síntoma | Qué comprobar |
|---|---|
| Falta el botón del segundo receptor | el proxy solo lista receptores a los que llega: el segundo receptor está detenido, está ligado a `127.0.0.1`, o un cortafuegos bloquea su puerto |
| Todos los oyentes del segundo receptor aparecen como Local, o el cuarto es rechazado | falta `trusted_proxy` allí, o no es la dirección local del ordenador público |
| Los ajustes se perdieron tras ejecutar `configure-station.sh` en el segundo ordenador | vuelve a escribir `siteIP`: ponga de nuevo la dirección pública |

Capítulo completo: [Dos ordenadores, una dirección](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/TWO_COMPUTERS.md)

### https://

Con https:// el navegador muestra el candado, y la página obtiene su mejor vía de audio (el AudioWorklet del navegador necesita una página segura). Necesita un nombre DNS y los puertos 443 y 80 redirigidos a la estación, además del 9000. Elija https en las preguntas de la estación, o en una estación en marcha:

```bash
bash setup-https.sh
bash setup-https.sh --status
```

Instala Caddy, que obtiene un certificado Let's Encrypt gratuito y lo renueva solo, y entrega los visitantes a `proxy.py` en el puerto 9014. La dirección http sigue funcionando para websdr.org, los clientes Kiwi y los socios que solo usan http. Una estación que ya tiene su propio proxy inverso (nginx, Nginx Proxy Manager, Apache, Traefik) obtiene en su lugar una guía con `bash configure-station.sh --proxy-guide`: redirija todo el sitio a `http://<este ordenador>:9014/`.

**Qué cambia para los oyentes con https.** Las dos direcciones siguen funcionando: los directorios y el mapa de websdr.org siguen listando la dirección http, y la llamada de vuelta de websdr.org y los clientes Kiwi usan http. Por https el navegador da a la página el AudioWorklet, un camino de audio más estable. Los compañeros de receive diversity que solo ofrecen http simple (la mayoría de las estaciones PhantomSDR+ y todos los KiwiSDR) no pueden abrirse directamente desde una página segura, así que la página llega a ellos a través del propio relay de la estación; mantenga el relay activo y compruébelo con `https://<su nombre>/relay/status`. A través del relay el compañero ve la dirección de su estación, así que un compañero con límite por dirección cuenta juntos a todos sus oyentes que pasan por el relay. Para el control del equipo, Chrome y Edge piden una vez permiso para llegar a dispositivos del propio ordenador del oyente; negarlo solo desactiva TCI-CAT.

**Solo en casa.** Sin nombre DNS, `bash setup-https.sh --lan` deja que Caddy emita su propio certificado para la dirección local del ordenador. Los navegadores avisan la primera vez: acéptelo, o ejecute `sudo caddy trust` en el ordenador del receptor e importe el certificado raíz de Caddy en los demás.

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

El texto antes de las flechas muestra qué hace el escáner: `Scanner` en reposo, la frecuencia a la que ha llegado mientras escanea, `◉ 3s` mientras cuenta hacia atrás para seguir, `◉ 30·22s` mientras el canal sigue ocupado, y `◉ hold` cuando se quedará quieto. El botón del umbral (por ejemplo `30 dB · 4 ▾`) muestra junto al umbral el nivel que mide en ese momento y abre los ajustes:

| Ajuste | Qué hace |
|---|---|
| **Range** | *Scan Band* recorre la banda en la que empieza el escaneo; *Scan Visible* recorre exactamente lo que muestra la cascada y la sigue si amplía o arrastra |
| **Scan** | *Every channel* sintoniza y escucha cada canal por turno; *Skip empty* lee el espectro y salta directamente a las señales |
| **Stop at** | cuánto por encima del suelo de ruido de la banda debe estar un canal para detener el escaneo, en dB; el suelo se sigue continuamente, así que un solo ajuste vale de día y de noche |
| **Resume after** | cuánto tiempo debe quedar en silencio un canal antes de que el escaneo siga; las pausas del habla no lo reinician; *Hold* se queda hasta que pulse un botón |
| **Max stay** | sigue adelante tras este tiempo aunque la señal siga ahí, para que una portadora permanente no retenga el escaneo para siempre |

Un canal vacío no marca 0 dB: observe un momento la cifra en directo y ponga el umbral por encima. El paso sigue el modo, 1 kHz en SSB, 0,1 kHz en CW, 5 kHz en AM, 9 o 10 kHz en onda media y 9 kHz en onda larga, y las paradas caen en la rejilla de canales. En el borde de su rango el escaneo da la vuelta y sigue. Los ajustes y los canales excluidos se recuerdan en su navegador.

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

Se cambia entre ellas con los botones al pie de `/mobile` (**Mobile extended view**, **Full desktop view**) y el botón **Simplified mobile** en la vista ampliada. En la vista ampliada un toque, dígitos escritos, un botón de banda o un enlace desplazan la vista para que la nueva frecuencia quede centrada, con el zoom que eligió. La barra de direcciones sigue su sintonía, así que recargar la página, guardarla como favorito o enviar el enlace a alguien vuelve a esa misma frecuencia; una frecuencia fuera del rango del receptor se lleva al borde más cercano, así que un enlace antiguo nunca le deja fuera de la banda.

El modo sigue el plan de bandas en las dos páginas: sintonice un segmento marcado AM, LSB, USB o CW y el receptor cambia a ese modo. Un modo elegido a mano se mantiene mientras se mueve dentro del mismo segmento, y fuera de las bandas definidas su modo queda como está. Un decodificador de voz digital en marcha conserva el receptor, así que sintonizar no lo interrumpe. Cuando la vista a la que pasa no tiene equivalente para su modo, lo elige el plan de bandas; SAM en la página simplificada pasa a AM con el detector síncrono en la vista ampliada, y al revés.

`/mobile` tiene las pestañas **Audio**, **Bands**, **Marks** (marcadores), **Users**, **Chat** y **Div** (receive diversity), el botón **⏻ Disconnect** con el temporizador de apagado, y en una estación con varios receptores una segunda fila de botones de receptor en su barra superior. En una conexión móvil lenta, añada `?diag=1` a la dirección para ver el retardo y el estado del búfer.

### Teclado y lectores de pantalla

La página funciona con NVDA, JAWS, Narrator, VoiceOver, TalkBack, Orca y ChromeVox; cada control tiene un nombre hablado y las ventanas emergentes toman y devuelven el foco. Atajos que funcionan en todas partes: **Alt + Mayús + F** dice la frecuencia, el modo y el ancho de banda; **Alt + Mayús + S** la intensidad de la señal, la SNR y el pico; **Alt + Mayús + R** lee en voz alta el texto de los decodificadores; **Alt + Mayús + C** lee los mensajes nuevos del chat; **Alt + Ctrl** abre el teclado numérico; **Alt + Mayús + D** abre la desconexión y el temporizador de apagado; **Alt + Mayús + H** dice los atajos. Las teclas **l**, **u**, **a**, **q** y **f** cambian el modo.

**Todas las teclas de sintonía.** Las flechas sintonizan desde cualquier lugar de la página:

| Teclas | Arriba / Abajo | Izquierda / Derecha |
|---|---|---|
| flecha sola | ±10 Hz | ±100 Hz |
| **Shift** + flecha | ±1 kHz | ±10 kHz |
| **Ctrl** (o **Cmd**) + flecha | ±100 kHz | ±500 kHz |
| **Shift + Ctrl** + flecha | ±1 MHz | ±10 MHz |

**Ctrl derecho** quita la fracción, sintonizando el kHz entero igual o inferior a la frecuencia. En la casilla del chat, y siempre que un deslizador, una lista o un campo de texto tenga el foco, las flechas actúan sobre ese control. En la pantalla de frecuencia, sitúe el ratón sobre un dígito y use la rueda, o haga clic izquierdo para subirlo y derecho para bajarlo, según el valor de posición del dígito. La rueda del ratón sobre la cascada amplía; con **Ctrl** o **Shift** sintoniza, y con **Shift + Ctrl** salta al kHz entero más cercano. **Escape** cierra la ventana emergente abierta, primero la de arriba.

**El teclado numérico.** Un clic en el recuadro negro de la frecuencia, fuera de los dígitos y del medidor analógico, lo abre. Escriba la frecuencia en sus teclas o en el teclado (`.` o `,` como separador decimal) y pulse **kHz** o **MHz**; en el teclado, Enter significa kHz y `M` MHz. Así `7100` + kHz sintoniza 7,100 MHz y `14.2` + MHz 14,200 MHz. **C** borra, **⌫** quita el último dígito, y Escape cierra el teclado sin sintonizar.

**Lo que el lector de pantalla dice por sí mismo.** Los dos interruptores de lectura (decodificadores y chat) quedan apagados hasta que los active, y el navegador los recuerda. Tras sintonizar con las flechas o cambiar de modo, se dicen la nueva frecuencia y el modo en cuanto las teclas paran. Se dicen una vez, por sí mismos: un indicativo que lee el decodificador RADE, el aviso de RADE V2 de que ha aparecido un botón **Tune up / Tune down 62 Hz**, y la advertencia de inactividad (pulse cualquier tecla para seguir conectado). En QUAM el botón del modo dice cuándo se encuentra el piloto estéreo, en SAM cuándo se engancha. Con NVDA o JAWS las teclas de modo de una letra necesitan el modo foco (NVDA + Espacio). En un Mac, Alt es la tecla **Option**. En un teléfono, use `/mobile`: sus controles dicen su nombre y cuál está seleccionado, y los mensajes nuevos del chat se leen mientras la pestaña Chat está abierta.

### Los controles de ruido en detalle

**NR**, **NB**, **NS** y **AN** son interruptores separados, cada uno para otro tipo de ruido, y se combinan libremente. Ninguno llega a los decodificadores, así que ajústelos solo de oído.

- **NR** estima el ruido en cada parte del espectro de audio y baja esas partes, dejando lo que sobresale del ruido. Los tonos constantes, como una nota de CW o una portadora, se reconocen como señal y se conservan. Normalmente el ruido entre palabras baja de 10 a 12 dB, mientras que la voz fuerte pierde bastante menos de 1 dB.
- **NB** vigila la envolvente del audio y silencia solo las muestras que se disparan muy por encima de ella, aproximadamente un milisegundo por chasquido, con entrada y salida suaves para que el propio borrado no haga clic. Los filtros de zumbido de red de 50 Hz y 60 Hz siguen a este botón.
- **NS** mide durante varios segundos el propio suelo de ruido de la banda y aplica un recorte fijo a lo que está en ese suelo, más profundo en las frecuencias de audio altas que en las bajas. Donde NR reacciona momento a momento, NS es lento y constante: baja el siseo sin el sonido «bajo el agua» de una reducción de ruido fuerte. Solo funciona en USB, LSB y AM, y vuelve a medir tras cada sintonía o cambio de modo.
- **AN** encuentra y elimina por sí mismo los tonos constantes, varios a la vez, y mantiene anulado también uno que deriva. Queda desactivado en CW, donde la señal deseada es ella misma un tono constante.

NR y NS añaden unos 40 ms de retardo cada uno (unos 80 ms juntos); NB y AN no añaden nada.

**SQL** tiene tres posiciones: **Off** (siempre suena), **Auto** (fija el umbral por sí mismo) y manual, con el deslizador. En FM se activa solo 2 dB por encima del ruido del canal; si ya hay una estación en la frecuencia, queda abierto hasta que el canal se calla y solo entonces fija el umbral, para no cortar nada de lo que está oyendo. Otro modo lo apaga de nuevo, salvo que entre tanto pulsara SQ o moviera su deslizador. Mientras SQ está apagado, su umbral se muestra en gris.

**AI** usa RNNoise, una pequeña red neuronal entrenada con voz, íntegramente en su navegador: no se envía nada a ninguna parte y el receptor no trabaja más. El primer clic carga el módulo (unos 1,3 MB) y el botón late mientras carga. El deslizador fija con qué fuerza trabaja mientras alguien habla (50 % por defecto); entre palabras trabaja más por sí mismo. La indicación AI bajo la frecuencia se enciende en cian mientras trabaja y queda atenuada en los modos donde no actúa (CW, FM, los modos de datos y C-QUAM). En estaciones débiles, por debajo de unos +6 dB de SNR, suaviza sus decisiones para que la voz no suene «aguada»; si una señal muy débil sigue sonando procesada, baje el deslizador.

### Búfer y retardo

El audio llega al navegador en paquetes pequeños, de unos 35 ms cada uno, y el navegador guarda un poco de reserva para que un paquete tardío no deje un hueco. Esa reserva es el **búfer**, y es la mayor parte del retardo entre el receptor y su altavoz. El botón con el símbolo de red sube el búfer un paso por clic y se pone verde por encima del paso más bajo; el deslizador junto a él elige un paso de 1 a 6. El paso más bajo conviene a una conexión por cable; los teléfonos empiezan en el paso 2, y en una wifi doméstica el retardo suele ser de unos 100 a 150 ms. Para ver cómo se comporta su conexión, abra la página con `?diag=1` añadido a la dirección: `/mobile` muestra entonces el retardo, la irregularidad de la conexión y el estado del búfer, y la página de escritorio escribe la misma línea en la consola del navegador (F12) cada diez segundos.

### Los modos en detalle

- **SAM.** Una segunda pulsación en **AM** da AM síncrona; la indicación se vuelve amarilla. Una línea como `SAM +3.2 Hz · 97%` muestra a qué distancia está la portadora de la estación del dial y lo bien enganchado que está el detector: amarillo desde el 85 %, gris por debajo del 60 %. Una estación en su frecuencia nominal marca unas pocas décimas de hercio; una cifra mayor es la desviación propia de la estación. Una tercera pulsación vuelve a AM normal.
- **QUAM.** El estéreo empieza unos dos segundos después de sintonizar, cuando el piloto de 25 Hz de la estación está presente y limpio. Dos decodificadores funcionan a la par, uno para la mejor separación mientras la portadora es estable y otro más robusto mientras se desvanece, y el receptor pasa de uno a otro por sí mismo; el piloto se filtra del sonido. El sonido recibe un suave realce de agudos de unos 2 dB desde 2 kHz, y por encima de unos 3,7 kHz los agudos suenan en mono, porque ahí la diferencia estéreo de una emisora de onda media es sobre todo ruido. En AM y QUAM el deslizador de volumen deja de subir hacia el 60 %: el sonido de radiodifusión ya va comprimido y alcanza el nivel completo ahí. C-QUAM es el único modo que se transmite con Opus (estéreo, 320 kbit/s, ajustado para música); todos los demás llegan como FLAC sin pérdidas.
- **FM** abre con 10 kHz de ancho por debajo de 30 MHz y en el canal de 12,5 kHz por encima; un receptor que envía audio de 12 kHz demodula 11,96 kHz de ese canal, lo que cabe una señal FM completa de 12,5 kHz.
- **CW** abre con 250 Hz de ancho. La ventana **IF Filters** tiene botones **100 Hz** y **250 Hz**; a 100 Hz la señal debe estar sintonizada dentro de unos ±50 Hz. **CW-L** toma el tono por debajo de la portadora; la página de escritorio no tiene botón para ello, pero `/mobile` sí, y un enlace puede nombrarlo. Los enlaces escritos para KiwiSDR o UberSDR también funcionan: `modulation=CWU` abre en CW y `modulation=CWL` en CW-L.

### IQ: grabación y demoduladores

**IQ** envía 12 kHz de la banda centrados en el dial, I a la izquierda y Q a la derecha, como lo reproduce un KiwiSDR. Suena como un siseo, porque es la señal antes de cualquier demodulación. Siempre se envía sin pérdidas (FLAC), ya que Opus destruiría la fase entre los dos canales. El nivel sigue a la banda: el ruido se queda en unos −45 dBFS y una estación fuerte se lleva a unos −20 dBFS. NR, NB, NS, AN, AI y el squelch no actúan, y elegir IQ apaga cualquier decodificador en marcha. **Audio** en *Recording Options* lo graba; **Download IQ** guarda entonces un archivo WAV (estéreo de 16 bits) con un nombre como `PhantomSDR_20261026_031500Z_6030000Hz_IQ.wav`, que HDSDR, SDR#, SDRuno y SDR++ abren ya sintonizado.

Donde la estación lo ofrece, **Width** tiene también **24 kHz** y **48 kHz**: 24 kHz abarcan los modos anchos de DRM o una estación con sus dos vecinas, 48 kHz un grupo de emisoras o una subbanda entera de CW. Un IQ más ancho cuesta a la estación más subida (unos 0,7 Mbit/s a 24 kHz y 1,4 Mbit/s a 48 kHz, frente a 0,35 Mbit/s a 12 kHz), así que la estación decide cuántos oyentes pueden tenerlo a la vez; cuando todas las plazas están ocupadas usted se queda en 12 kHz y la página vuelve a preguntar cada 30 segundos.

El panel **IQ Demodulators** hace funcionar hasta seis receptores sobre el I/Q en su navegador, sin volver a sintonizar el receptor. Cada fila tiene su modo (USB, LSB, CW, AM, DSB, FM), su frecuencia con botones de 100 Hz y 10 Hz, una barra de nivel, **M** para silenciar y un botón para quitarla; la fila seleccionada tiene además **Width**, **Volume** y **Pan**. **DSB** sigue la portadora por sí mismo, de modo que la DSB con portadora suprimida y la AM quedan limpias y estables. Un ejemplo: una estación DX trabajando en split, con un demodulador LSB en el DX a la izquierda y otro en los que llaman unos kHz más arriba a la derecha.

### Herramientas de la cascada en detalle

- **Zoom** tiene 20 pasos; cada uno estrecha la vista alrededor del dial en el mismo factor, hasta unos pocos kHz. **To Band** y los botones de banda mueven también el deslizador, así que el siguiente movimiento sigue ampliando desde la vista de la banda.
- **Auto Adj.** convierte el suelo de ruido de todo el tramo visible en un fondo oscuro uniforme, incluso donde el ruido difiere de una parte del tramo a otra, y estira todo lo que queda por encima. Mientras está activo, los deslizadores Min y Max quedan bloqueados y muestran el suelo y el pico medidos, y la escala dB del espectro se oculta, porque sus alturas son entonces niveles ajustados. SERVICES, HF FAX y NAVTEX lo activan mientras funcionan.
- **3D.** Un clic en una fila más antigua sintoniza la frecuencia de esa fila, y la frecuencia bajo el ratón da entonces también la edad de la fila (por ejemplo `7.074.000 · −6 s`). Las marcas de la izquierda indican cuántos segundos atrás está una fila, las de la derecha cuántos dB por encima de Min llega un pico. **⚙** ajusta **Angle** y **Depth**, **Reset** vuelve a los valores por defecto. La vista necesita WebGL2; una grabación de vídeo hecha con ella abierta graba la vista 3D.
- Las **marcas de actividad** aparecen con un tramo de 3,5 MHz o menos. Las señales por debajo de unos 10 dB de SNR (salvo la SSB débil), lo que es más ancho que un canal y una portadora que no se interrumpe en 10 minutos se omiten, y los modos digitales anchos como RADE pueden aparecer como SSB. El sysop puede apagarlas, o elegir las bandas, por receptor en **Receivers → ✎ CHANGE SETTINGS**.

### El analizador de audio en detalle

El eje de frecuencia del analizador sigue el modo: 0–4,5 kHz en SSB, 0–2 kHz en CW, 0–5,5 kHz en AM y FM, invertido en LSB para que se lea en la misma dirección que la cascada. Una línea cian marca el dial (en CW la nota de 600 Hz), y bajo el ratón muestra tanto la frecuencia de audio como la frecuencia en el aire. En AM y FM muestra la estación como está en la cascada, con la portadora en el centro. La línea bajo el espectro da el ancho ocupado (el método de −26 dB) con un veredicto: verde dentro de la norma, ámbar ancho, rojo para un probable splatter. Mientras el analizador está abierto, la página mantiene una segunda conexión de cascada, oculta, centrada en la estación, para que cada medida funcione con cualquier zoom; cuesta unos 12–14 KB/s, unos 45 MB por hora, así que cierre el analizador en una conexión con límite de datos. El botón **Mute** en su cabecera silencia el receptor mientras sigue el análisis, útil para comprobar su propia emisión. En el informe SSB, **Store A** conserva la forma media de la voz como curva discontinua para comparar después de que la otra estación cambie algo, y **Generate a listening report** descarga un archivo HTML con los veredictos, una imagen del espectro y los últimos 20 segundos de audio. Las medidas son orientativas: el desvanecimiento, el filtro y el AGC las afectan, así que prefiera Slow AGC.

### Chat y marcadores en detalle

En el chat, **↪ Reply** junto a la hora de un mensaje lo responde: una línea sobre la casilla de entrada muestra a qué responde (Esc cancela), y la respuesta aparece sangrada bajo el mensaje, con una cita breve. El servidor guarda los últimos 20 mensajes. Una frecuencia dentro de un mensaje es un enlace que sintoniza ahí en el modo indicado con ella y encuadra la banda como **To Band**.

Un **marcador** tiene un nombre y una etiqueta corta opcional. En la cascada aparece como un fino marco cian con texto amarillo, por encima de las marcas de la estación, y su clic tiene prioridad: sintoniza y fija el modo, exactamente como una marca. El lápiz edita un marcador, la papelera lo borra, **Export** guarda la lista como archivo JSON e **Import** lee uno, así una lista se puede compartir o llevar a cualquier otro receptor PhantomSDR-Plus.

### La página de propagación

**Propagation**, bajo **Open Additional Info**, califica cada banda de 160 m a 6 m como Good, Fair, Poor o Closed para cinco distancias: hasta 300 km, 300–1000 km, 1000–2000 km, 2000–3000 km y DX más allá de 3000 km. Las calificaciones salen de las ionosondas más cercanas (foF2 y MUF), la posición del sol y los datos solares y geomagnéticos (flujo solar, Kp, rayos X, viento solar). El mapa es un globo centrado en la estación: arrastre para girarlo, arrastre con el botón derecho o con Ctrl para inclinarlo, y **2D / 3D** pasa a un mapa plano. Para cada banda abierta un anillo discontinuo muestra dónde termina su zona de silencio y uno continuo su mayor alcance; un clic en una banda muestra su propia zona abierta. El globo muestra también los contornos de MUF y foF2, el día y la noche con la línea gris, y cada ionosonda que informa. Necesita WebGL2 y se actualiza cada 10 minutos. Es una estimación para trayectos desde este receptor, no un registro de lo que se oye.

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

### Decoder ID en detalle

**Decoder ID** está apagado por defecto y no cuesta nada mientras lo está. Pulse **On** y deje la señal sintonizada: durante medio minuto muestra *Listening…* con una barra de progreso, porque sus medidas de tiempo necesitan dos ciclos completos de FT8, y después nombra el modo con una cifra de confianza, verde por encima del 75 %, ámbar por encima del 50 %, naranja por debajo. Tome una respuesta naranja como una pista. A su lado aparece lo medido: ancho ocupado, separación de tonos, velocidad de símbolos, duración de la ráfaga, la rejilla UTC en la que encaja y la relación señal/ruido. **Use** arranca el decodificador y prepara el receptor para él; para los modos de las ventanas FLDIGI y SERVICES elige además la variante correcta (RTTY, PSK31 u Olivia; Weather RTTY; DSC). Los siguientes candidatos aparecen tras **or**; un clic prueba uno. Una pequeña marca significa que la frecuencia sintonizada es una frecuencia de llamada conocida para ese modo, lo que contó en la clasificación. Decoder ID nunca cambia el decodificador por sí mismo, y se apaga solo en cuanto arranca un decodificador.

### El capturador QRSS en detalle

El capturador tiene su propia sección **QRSS** junto al Spectrogram. **Show** la abre; elija una ventana en **Band** y pulse **Tune**, que sintoniza ahí, pasa el receptor a CW y fija una banda de paso justo lo bastante ancha para el tramo que mira, de modo que el dial marca la verdadera frecuencia QRSS. **Speed** se ajusta a la duración del punto de la baliza; **Centre** (100–3000 Hz) y **Span** (20, 50, 100 o 200 Hz, empieza en 100 Hz) eligen el tramo; **Gain** (−10 a +40 dB) aclara las trazas débiles; **Color** ofrece Rainbow, Green y Grayscale; **Clear** borra la imagen. La línea de estado de debajo da la resolución en uso (por ejemplo `0.183 Hz/bin · 5.5 s window`) y el ritmo de columnas.

Cómo leerlo: una portadora constante dibuja una línea recta; el Morse lento la dibuja como rayas cortas y largas, que se leen de izquierda a derecha; las trazas curvas o que derivan son el oscilador de una baliza que se calienta o se enfría, a menudo lo que permite a los observadores habituales reconocer una estación; las franjas verticales en todo el tramo son chasquidos de estática o ruido local. Tenga paciencia: en QRSS 30 una columna tarda 5,5 segundos, así que un indicativo puede tardar diez minutos o más en cruzar la pantalla. Un tramo ancho a velocidad lenta es la combinación más pesada para su ordenador; en uno modesto prefiera 50 Hz.

### HF FAX en detalle

La mayoría de las estaciones de fax usan los valores marcados con ★: **LPM** 120 (líneas por minuto), **IOC** 576 (índice de cooperación) y **Shift** 800 Hz; cámbielos solo para una estación que se sepa que usa otros. Dos luces bajo la imagen muestran los tonos de inicio y fin: **300 Hz phasing** se enciende en cian al principio de una carta, **450 Hz stop** en rojo al final, y **[PHASING]** en la cabecera significa que el decodificador se ha enganchado a una carta nueva. La imagen se desplaza hacia arriba, así que la línea más reciente está siempre abajo.

### Buenas costumbres con los decodificadores

- FT8, FT4, FT2, JS8 y WSPR dependen del reloj de su ordenador, no del de la estación: manténgalo sincronizado con la hora de internet (NTP). Un reloj desviado un par de segundos basta para que deje de decodificar.
- Los decodificadores siguen funcionando mientras la página está en silencio o con squelch, y los controles de ruido nunca les llegan. La única pantalla que sigue lo que usted oye es el analizador de audio, pensado para mostrar el sonido filtrado.
- Solo funciona un decodificador a la vez, pero el capturador QRSS puede funcionar a su lado.
- Un decodificador en marcha mantiene su modo y su banda de paso mientras usted sintoniza; cuando lo apaga, el modo y la banda de paso vuelven al valor por defecto del plan de bandas para la frecuencia.
- Cuando muchos oyentes decodifican a la vez, nada se ralentiza en la estación: los decodificadores trabajan en el navegador de cada oyente (DRM y RADE en el servidor).

### Leer la salida de los decodificadores

**FT8, FT4 y FT2.** Cada ciclo trae un lote de mensajes. Uno típico, `CQ DX AA1BB FN31`, es una llamada CQ de AA1BB desde el cuadro FN31 que pide estaciones lejanas. Un mensaje largo termina en «…»: un clic en su fila lo abre entero, otro clic lo cierra. El campo **Farthest** muestra la mayor distancia decodificada en esta sesión, en kilómetros.

**JS8** tiene dos listas. Los *mensajes que aún llegan* están arriba en verde con un cursor que parpadea: un mensaje JS8 puede tardar cuatro ciclos, un minuto entero a velocidad Normal, así que una frase se va formando ahí. Los *mensajes completos* llenan la lista principal con la frecuencia de audio, el SNR (en un ancho de referencia de 2500 Hz) y el texto, con los indicativos en verde. `SV1BTL KM17: HB` es un heartbeat, una estación que dice que está en el aire; `KN4CRD: K0OG SNR -05` es un mensaje dirigido, KN4CRD dice a K0OG que lo oye a −5 dB. Un mensaje atenuado y en cursiva caducó antes de que llegara su última parte: el texto es real pero puede estar cortado. JS8 tiene cinco velocidades (Slow 30 s, Normal 15 s, Fast 10 s, Turbo 6 s, Ultra 4 s); casi toda la actividad está en Normal, y JS8 es mucho más tranquilo que FT8, así que dele cinco o diez minutos en 7,078 o 14,078 MHz antes de decidir que algo va mal. Deje **Sync offset** en **Auto**.

**WSPR.** Cada spot muestra el minuto par UTC, el indicativo, el cuadro del transmisor, su potencia en dBm, la frecuencia de audio exacta dentro de la banda de paso WSPR y el SNR. La primera plaza empieza en el siguiente minuto par UTC, así que una breve espera tras activarlo es normal, y el reloj del ordenador debe estar a menos de un segundo de UTC.

**CW.** La cabecera del panel da el tono de la señal en Hz y la velocidad estimada, por ejemplo `≈ 700 Hz · 22 WPM`, o *scanning…* mientras no encuentra señal. En un canal vacío no se imprime nada, porque el ruido solo no da una diferencia clara entre tecla pulsada y soltada. Se copian velocidades de unos 8 a 40 WPM, incluido el envío Farnsworth, y una señal que se desvanece y vuelve se sigue leyendo. El deslizador **Pitch** fija la nota de 500 a 800 Hz (600 Hz hasta que la cambie), **Save** escribe el texto en un archivo. El decodificador prefiere una señal limpia; señales fuertes cercanas pueden confundirlo. El **CW Browser** mantiene el receptor en USB con un filtro de 200–3000 Hz mientras funciona y le devuelve su propio modo y filtro al apagarlo.

**NAVTEX.** Cada mensaje va enmarcado por `ZCZC` y `NNNN`. Los cuatro caracteres tras `ZCZC` dan la letra de la estación, el tema (`A` son avisos a la navegación) y un número de serie, así que `ZCZC MA12` es el mensaje 12 de la estación M, un aviso a la navegación. La tabla de horarios muestra la letra de cada estación, su próxima emisión y una cuenta atrás, en ámbar a menos de 2 minutos y en rojo a menos de 30 segundos. En 518 y 490 kHz el alcance suele ser de 200 a 400 millas náuticas; los canales de HF llegan mucho más lejos.

**SSTV.** La línea de estado dice qué hace el decodificador:

| Estado | Significado |
|---|---|
| `Waiting for VIS / AUTO lock` | escuchando; aún no ha identificado nada |
| `Martin M1? verifying sync…` | se está comprobando un candidato con las líneas siguientes |
| `Martin M1 lock (VIS)` | enganchado por la cabecera de la imagen |
| `Martin M1 lock (AUTO)` | enganchado por el ritmo de los impulsos de sincronismo |
| `Martin M1 lock (MANUAL)` | iniciado con **⏺ Force** |
| `Candidate rejected (no sync)` | el candidato falló; normal con ruido |
| `— sync lost, resetting` | la señal desapareció en mitad de una imagen |
| `Frame complete` | se recibió la imagen completa |

Una imagen bien sintonizada tiene sus impulsos de sincronismo en 1200 Hz y su contenido entre 1500 Hz (negro) y 2300 Hz (blanco). Si ve una imagen en la cascada pero el decodificador no se engancha (un modo poco común, una señal débil, una cabecera perdida), elija el modo a mano y pulse **⏺ Force**: la imagen empieza en su clic y aun así se ajusta a un impulso de sincronismo real si lo encuentra. Cambiar la banda lateral a mano borra la imagen y empieza de nuevo.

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

### Elegir un modo de voz digital

| Modo | Ancho en USB | Se decodifica | Se encuentra fuera de sintonía | Mejor para |
|---|---|---|---|---|
| **RADE V1** | unos 1500 Hz (filtro 700–2200 Hz) | en el servidor | se engancha en unos 1,5 s | las estaciones FreeDV de la mayoría de los operadores |
| **RADE V2** | unos 800 Hz (filtro 1040–1930 Hz) | en el servidor | unos ±30 Hz; a una portadora de distancia, el panel da un aviso de 62 Hz | señales débiles, hasta unos −6 dB de SNR |
| **NORA V2** | unos 800 Hz (1100–1900 Hz) | en el navegador | unos ±150 Hz | voz estrecha y robusta |
| **Mondrian** | 2,3 kHz (350–2650 Hz) | en el navegador | unos ±200 Hz | el mejor sonido, cuando hay sitio y buena señal |
| **PACE V1** | 600 Hz (1200–1800 Hz) | en el navegador | unos ±50 Hz | las señales más débiles, la mayoría de las palabras aún a −8 dB |

Todos se reciben en la banda lateral superior; solo una estación RADE V1 que aún transmite en LSB necesita pulsar **RADE1** una segunda vez. Cuando no conoce el modo, **AUTO** lo encuentra en las listas de estaciones.

### Audio sin pérdidas para cada decodificador de voz

Los decodificadores de voz digital necesitan la señal exactamente tal como se recibió. Todos reciben audio FLAC sin pérdidas, nunca Opus: mientras funciona un decodificador de voz (RADE V1, RADE V2, NORA V2, Mondrian o PACE V1), la página indica al servidor que no acepta Opus, y el servidor mantiene a ese oyente en FLAC, también en una estación cuyo `audio_compression` es `"opus"`, y mientras tanto C-QUAM no puede pasarlo a Opus. Cuando el decodificador se detiene, el oyente vuelve al ajuste de la estación. El sysop no tiene nada que configurar.

### Los decodificadores del 1 de enero de 2027

El autor de PACE y Mondrian, Pieter Ibelings (N4IP), mejoró ambos receptores el 1 de enero de 2027, y esta estación usa las versiones nuevas. La señal, los pesos y la forma en que la página los usa no cambian, así que las estaciones antiguas y nuevas funcionan juntas, y los navegadores obtienen los decodificadores nuevos por sí mismos.

- **PACE V1 1.0.4** tiene menos cortes tras audio perdido (una tarjeta de sonido o un ordenador ocupado que pierde o añade unos milisegundos), con ecos fuertes y cuando un filtro de recepción recorta la señal. El autor pide un filtro que conserve al menos de 1100 a 1900 Hz; el botón **PACE** fija exactamente esa banda de paso, así que si la estrecha a mano, no entre dentro de ella.
- **Mondrian** encuentra ahora portadoras constantes sobre la señal (una emisora de radiodifusión, alguien que sintoniza) y quita hasta cuatro a la vez, y limita los crujidos de estática. En una prueba con dos portadoras fuertes sobre una señal Mondrian, el receptor antiguo se enganchaba solo entre una quinta y una tercera parte del tiempo y no leía ningún indicativo; el nuevo conservó toda la voz y el indicativo.

### El panel RADE y los indicativos

| Luz | Significado |
|---|---|
| roja, *Connecting to sidecar…* | el ayudante RADE de la estación no es accesible (puerto 9012) o no funciona |
| amarilla, *Searching for signal…* | el ayudante está conectado, pero aún no se ha encontrado ninguna trama RADE |
| amarilla, *V2 signal ~62 Hz off — tune up / down* | solo RADE V2: la estación está a una portadora de distancia; el botón **▲ / ▼ 62 Hz** vuelve a sintonizar |
| verde, *Synced · SNR x.x dB* | decodificando: la voz suena |

FreeDV envía el indicativo del operador en cada pasada: RADE V1 al final de la pasada, RADE V2 cada pocos segundos durante ella. Un indicativo solo se muestra cuando se decodifica sin error, así que con una señal débil o con desvanecimiento algunas pasadas no traen ninguno. Con RADE V2 cada pasada empieza 2 a 3 segundos tarde, porque V2 retiene la señal mientras se engancha y luego reproduce el principio de la pasada. Por debajo de unos −2 dB de SNR el audio de V2 se silencia, salvo que los dos últimos segundos parezcan V2 de verdad; entonces suena hasta unos −6 dB. Así se evita el sonido distorsionado en frecuencias de voz LSB concurridas oídas en USB. Cuando apaga un decodificador de voz, el modo y la banda de paso vuelven al valor por defecto del plan de bandas.

### Cuando la voz digital queda en silencio

1. Compruebe que alguien transmite: **FreeDV Reporter** y **NORA Map** muestran quién está en el aire ahora, y **AUTO** va ahí por sí mismo.
2. Compruebe la banda lateral: todos los modos aquí son USB; solo una estación RADE V1 antigua puede necesitar RADE1 en LSB.
3. Sintonice lo bastante cerca: PACE dentro de unos 50 Hz, RADE V2 dentro de unos 30 Hz (o pulse el botón de 62 Hz que ofrece), NORA V2 dentro de unos 150 Hz.
4. Dele tiempo: RADE V1 tarda hasta 1,5 segundos en engancharse, RADE V2 de 2 a 3 segundos, y los decodificadores del navegador necesitan sus archivos la primera vez (unos 7 MB para NORA V2 y PACE, 3,2 MB para Mondrian).
5. Mondrian necesita sus 2,3 kHz completos y una buena señal; con una débil pruebe PACE o RADE V2 si la estación los ofrece.
6. Una luz RADE roja es asunto del sysop: System Health muestra si RADE V1 y V2 están listos, y volver a arrancar el receptor arranca también el ayudante RADE.

### DRM

**DRM** (Digital Radio Mondiale) es la radiodifusión digital en onda corta y onda media. Se decodifica en el servidor de la estación, así que suena en cualquier navegador, incluido xHE-AAC.

1. Pulse **DRM**. El modo indica DRM y la banda de paso cubre todo el canal de 10 kHz.
2. Elija una emisión en el selector y haga clic en **⇒ Tune**, o sintonice usted mismo el centro de un canal DRM.
3. Mire las luces: en cuanto **Audio** está en verde, sale el sonido.

El selector muestra el horario del DRM Reception Project, renovado cada hora, con primero las emisiones dirigidas hacia esta estación. El panel muestra las luces de sincronización (Signal, Time, Frame, FAC, SDC, Audio), el **WMER** (desde unos 10 dB el audio se decodifica), MER, SNR, el modo de robustez, el ancho de banda, la QAM, la protección y el códec, y el nombre, el idioma y el mensaje de texto de la emisora. Mientras DRM está activo, el audio propio del receptor queda silenciado. El sysop compila el decodificador con `./setup-drm.sh` y fija en el Dashboard cuántos oyentes DRM pueden decodificar a la vez (1–20).

| Luz o cifra | Significado |
|---|---|
| **Signal, Time, Frame, FAC, SDC, Audio** | las luces de sincronismo: verde OK, ámbar error de datos, roja error de CRC, gris no presente; el sonido sale cuando **Audio** está en verde |
| **WMER** | la cifra que predice la decodificación: desde unos 10 dB el audio se decodifica |
| **MER, SNR** | relación de error de modulación y relación señal/ruido, en dB |
| **Mode, BW, QAM, Prot** | modo de robustez (A–E), ancho del canal, constelación y niveles de protección |
| **Codec** | AAC, AAC+SBR o xHE-AAC, según lo señale la estación |

Con una señal débil o con desvanecimiento, una trama dañada se apaga en una breve reverberación y silencio en vez de una ráfaga de ruido, y el decodificador se vuelve a enganchar solo cuando la señal regresa. «No decoder on the server for …» significa que esta estación no puede decodificar ese códec. Para sysops: `./setup-drm.sh` compila el decodificador (los instaladores lo ejecutan y `update.sh` lo ofrece), el ayudante arranca y se detiene con el receptor, y `DRM_ENABLED=0` delante del script de inicio lo desactiva.

Capítulo completo: [Decodificadores](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/DECODERS.md)

## 12. Recepción en diversidad, software KiwiSDR, control del transceptor

### Recepción en diversidad

Combine su receptor con un segundo receptor en otro lugar y escuche el que tenga la mejor señal en cada momento. Cuando un sitio cae en un desvanecimiento, el otro normalmente no. Es una selección, con un breve fundido en cada cambio, y el volumen de la voz se iguala para que un cambio no dé un salto.

1. Abra el panel **Receive Diversity** bajo las ventanas de los decodificadores.
2. Elija el tipo del segundo receptor: **PhantomSDR+** (`host:9000`), **KiwiSDR** (`host:8073`), **UberSDR** (su puerto web normal) o **WebSDR** (`host:8901`).
3. Escriba su dirección, o elija una que guardó, y pulse **Start**.
4. Sintonice su propio receptor como siempre; el segundo sigue la frecuencia, el modo y la banda de paso.

Todo funciona en el navegador del oyente; solo un WebSDR como socio necesita el relé WebSDR de la estación. Escucha de uno a tres segundos por detrás del tiempo real, y los decodificadores siguen usando el receptor local. Lo que gana es continuidad en un trayecto con desvanecimientos, y a menudo menos ruido local, no una señal más fuerte.

**Leer el panel.** Junto al título una palabra dice dónde está: `off` (gris), `Please wait…` (ámbar: conectando, o conectado y aún alineando), `Ready` (verde: enlazado, enganchado y siguiendo el mejor sitio), o el propio error del otro receptor en rojo, que significa que ha fallado y no se recuperará solo. Ámbar significa siga esperando, rojo significa lea el mensaje. Un punto de color muestra qué sitio oye: verde para su propio receptor, cian para el otro. La pequeña tabla de debajo da:

| Fila | Significado |
|---|---|
| **link** | la conexión con el segundo receptor; `ready` es lo que quiere, un fallo muestra el texto de error del otro servidor |
| **aligned** | el retardo medido entre los dos flujos una vez enganchados, o `searching` |
| **corr** | cuánto coinciden los dos flujos, con sentido una vez alineados |
| **remote audio** | audio que llega del segundo receptor; `none` en ámbar significa que no se decodifica nada |
| **SNR local / remote** | las dos cifras de señal/ruido que se comparan |
| **switches** | cuántas veces ha cambiado de sitio |

La alineación tarda unos 15 segundos y es normal: los dos flujos se emparejan por sus envolventes de audio, y una segunda medida debe coincidir con la primera antes de fiarse del resultado. Necesita señal en ambos extremos; por debajo de unos 10 dB de SNR en un sitio se queda en `searching`, y una banda con solo ruido nunca se alinea.

**Remote SNR trim.** Este deslizador inclina la elección entre los dos sitios; no cambia nada más. Sintonice ambos en una señal estable, espere a `aligned` y observe las dos cifras de SNR durante medio minuto. **+15** fuerza el sitio remoto y **−15** el suyo: escuche cada uno, porque es la única forma de oír un sitio solo. Si el remoto marca, por ejemplo, 5 dB menos pero suena igual de bien, ponga **+5**. Cambios constantes significan que el ajuste está demasiado cerca del empate. Empiece en 0 para otro PhantomSDR-Plus y un poco por encima de 0 para un KiwiSDR o UberSDR; si necesita más de unos ±8 dB, un receptor es de verdad peor para ese trayecto.

**Receptores guardados.** Cada dirección que usa la recuerda su propio navegador, en una lista por tipo de receptor; el botón **☰** la abre. Las entradas se pueden nombrar, reordenar y quitar; **export** e **import** guardan las listas como archivo, y **QR** las muestra como un código que la cámara de un teléfono lleva a la pestaña **Div** de `/mobile`.

**Cuando no funciona.** Si `link` nunca sale de *connecting*, la dirección o el puerto están mal (un UberSDR usa su puerto web normal). El texto tras un error viene del otro receptor: un servidor lleno, una sesión rechazada o uno que no acepta clientes externos; algunos KiwiSDR piden contraseña. Si llega audio pero nunca se alinea, los dos receptores no oyen lo mismo: pruebe con una emisora fuerte. La diversidad no es coherente (ni suma de fases ni anulación), funciona solo con dos receptores, y en un modo estéreo como C-QUAM el sonido pasa sin tocar.

Capítulo completo: [Recepción en diversidad](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/RECEIVE_DIVERSITY.md)

### Software KiwiSDR

Con `[kiwi_emulation] enabled = true` en la configuración del receptor, los programas escritos para KiwiSDR (AetherSDR, kiwiclient, kiwirecorder y otros) se conectan directamente a la estación, en el mismo puerto, con resintonía real, cascada, S-meter e IQ. Está desactivado hasta que lo active.

Indique al cliente la misma dirección y el mismo puerto que usan los oyentes, sin ruta. Por ejemplo, con kiwirecorder:

```bash
python3 kiwirecorder.py -s your.receiver.example -p 9000 -f 7100 -m lsb --tlimit=30
python3 kiwirecorder.py -s your.receiver.example -p 9000 -f 6030 -m iq --tlimit=30
```

Un cliente Kiwi suena más delgado que la página web, porque la página reconstruye el sonido en el navegador (graves, presencia, compresor y el deslizador de volumen). `audio_gain = 55.0` bajo `[kiwi_emulation]` cierra la diferencia solo para los clientes Kiwi; empiece en 55 a 60 dB y elija de oído. El S-meter de Kiwi reproduce el propio medidor de la página etapa por etapa, así que un cliente y la página muestran la misma señal con la misma intensidad.

Capítulo completo: [Emulación de cliente KiwiSDR](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/Aether_config.md)

### Control del transceptor

Mantenga su propio transceptor y un receptor en la misma frecuencia, modo y ancho de filtro: gire el dial del equipo y la cascada le sigue; haga clic en una señal y el equipo sintoniza allí; el receptor puede silenciarse mientras transmite. Solo mueve su propia sesión de escucha. Tres maneras:

- **Desktop PhantomSDR+**, la aplicación de escritorio para Linux y Windows, con su menú **Rig**: soporte integrado para equipos Icom, Yaesu, Kenwood, Elecraft, FlexRadio y QRP Labs, más de 300 equipos mediante Hamlib, rigctld o flrig, e Icom LAN/WiFi. La versión 7.0 también controla 24 equipos Icom, Kenwood y Yaesu más antiguos mediante un cable CI-V o CAT, y muestra la cascada y el S-meter del propio equipo donde los envía.
- El botón **TCI-CAT** de la página del receptor: **TCI** para ExpertSDR, AetherSDR, Thetis o cualquier equipo Hamlib mediante el puente incluido, o **Direct USB** directo al equipo por su cable USB (Chrome, Edge, Opera o Firefox 151+, en una página https://), con **CAT Sync**, **Split** y **Mute on TX**.
- La **CATsync Tool**, un programa aparte para Windows que sincroniza frecuencia y modo.

En la página del receptor, **Direct USB** también puede encender y apagar el equipo, y con un Icom que envía su scope (el IC-7300 y otros) un interruptor **Rig scope** muestra ese scope como una franja de cascada bajo la del receptor, en las mismas frecuencias. **Split** deja el equipo donde está mientras usted sintoniza la página, y **Mute on TX** silencia la página mientras transmite. El ancho de filtro y el silencio al transmitir funcionan también en receptores KiwiSDR, WebSDR y UberSDR, y en cualquier receptor PhantomSDR-Plus desde la versión 4.1.0; en un PhantomSDR-Plus más antiguo la frecuencia y el modo siguen, el filtro no.

### Direct USB en detalle

**Direct USB** habla con el equipo por su cable USB, a través del Web Serial del navegador; en su ordenador no funciona nada más. Necesita Chrome, Edge, Opera o Firefox 151 o posterior en un ordenador de escritorio (Safari y los navegadores de teléfono no tienen Web Serial), y una página `https://`, o `http://localhost` en el ordenador de la estación; en una dirección `http://` simple el botón aparece en gris con el motivo. En Linux su usuario debe estar en el grupo `dialout`.

1. Abra **TCI-CAT** y elija **Connection: Direct USB**.
2. Elija el **Rig** (54 modelos por fabricante, u *Other CI-V rig* / *Other Kenwood-compatible rig*). Se rellenan su **Baud** habitual y, en un Icom, su dirección **CI-V** (`94` para el IC-7300); hágalos coincidir con el menú del propio equipo.
3. Haga clic en **Choose port…** y elija el puerto del equipo; el navegador lo recuerda para este receptor.
4. Active **CAT Sync**: el puerto se abre y la página va a la frecuencia, el modo y el filtro del equipo.

| Qué | Cómo sigue |
|---|---|
| Equipo → página: frecuencia | solo se mueve el dial; el zoom y el brillo se quedan, y la cascada se desplaza solo cuando la frecuencia sale de la pantalla |
| Equipo → página: modo y filtro | USB, LSB, CW, AM, FM (los modos de datos como USB o LSB); la banda de paso toma el ancho de filtro del equipo. Un decodificador en marcha conserva los suyos |
| Página → equipo | escribir una frecuencia, un marcador, un clic en la cascada, arrastrar la banda de paso y cada cambio de modo mueven el equipo; en un Icom se elige el más cercano de FIL1/FIL2/FIL3, los anchos propios del equipo nunca se cambian |
| No se gestiona | VFO B, RIT/XIT y desplazamientos de transverter; **Split** solo impide que la página mueva el equipo |

**DTR** y **RTS** quedan apagados: en muchos cables CAT activan el transmisor o reinician el equipo. El puerto se abre solo mientras CAT Sync está activo, así que abrir la ventana nunca quita el equipo a WSJT-X o a un programa de registro; **Disconnect** lo libera para ellos. Desconectar el cable muestra *Link lost*, y volver a conectarlo reconecta. Con un IC-705 o IC-905 elija *Serial Port A (CI-V)*, con un IC-7610 o IC-9700 el puerto *Enhanced*; si el puerto elegido no responde, la página prueba el otro. En Windows la página no abre un IC-705, porque el controlador de Icom congela el navegador; use allí TCI con el puente Hamlib o Desktop PhantomSDR+. Los equipos Yaesu y los Icom que no envían scope muestran una barra **Rig S-meter** en lugar de la franja del scope.

| Mensaje | Qué hacer |
|---|---|
| *Could not open the port* | cierre el otro programa que lo ocupa; en Linux `sudo usermod -aG dialout $USER`, y luego cierre y abra la sesión |
| *The rig did not answer at any usual speed* | el equipo está apagado, o **CI-V** o el tipo son incorrectos; **⏻ Power on** si está apagado |
| *The rig answers only at 19200 baud* | ponga el CI-V USB Baud Rate del equipo en 115200, para que su scope funcione a toda velocidad |
| El dial salta de un lado a otro | otro programa (Desktop PhantomSDR+, un programa de registro) también sincroniza el equipo; use uno solo a la vez |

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

**Qué ve un oyente rechazado.** Una conexión de audio que se cae termina la sesión; nada se reconecta solo, a propósito. Un oyente rechazado por un límite (código de cierre 4003) ve *This receiver refused the connection*, el motivo y la nota de que todos los que comparten una conexión a internet cuentan como una dirección. Un kick (código de cierre 4001) simplemente termina la sesión sin mensaje: es el sysop terminando una sesión, no un castigo, y una recarga devuelve al oyente. Un **ban** es el mismo kick con un rechazo de 8, 16 o 24 horas.

**Verlo funcionar.** `grep Refused spectrumserver.log` lista las direcciones rechazadas, como mucho una línea por dirección cada cinco segundos, para que una avalancha no llene el disco. `sudo ./setup-firewall.sh --status` muestra las reglas de la capa del núcleo, y el `counter packets` de cada regla es el número que realmente ha descartado; todo a cero significa que no se bloqueó nada.

**Elegir los números.** Recuerde que un club, una escuela, una oficina o una red móvil aparecen como una sola dirección, y todos detrás comparten un cupo. Si un oyente dice que no puede conectar, compruebe primero `grep Refused`.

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

**Cómo decide.** La protección solo confía en sensores reales de CPU (`coretemp` en Intel, `k10temp` o `zenpower` en AMD, `cpu_thermal` en una Raspberry Pi). Cada umbral se fija por debajo de la temperatura crítica que publica su propia CPU:

| Su CPU indica | warn (−12 °C) | throttle (−8 °C) | stop (−5 °C) | resume (−25 °C) |
|---|---|---|---|---|
| Intel, crítica 100 °C | 88 | 92 | 95 | 75 |
| AMD Ryzen, crítica 95 °C | 83 | 87 | 90 | 70 |
| Raspberry Pi, crítica 85 °C | 73 | 77 | 80 | 60 |

No pasa nada con una sola lectura caliente: warn y throttle deben mantenerse 30 segundos, stop 60 segundos, y un reinicio espera 5 minutos por debajo de la temperatura resume.

**Probarla.** No espere a una ola de calor para saber si su script de parada funciona. En **Settings → THERMAL GUARD → TEST TEMPERATURE**, escriba un valor por encima de su umbral de parada (por ejemplo 97 en un Intel), guarde y observe la tarjeta térmica del Dashboard y la pestaña CRASH. En modo `log` esto muestra toda la escalera sin ningún riesgo; en modo `stop+restart` el servidor se detiene de verdad y vuelve unos cinco minutos después de vaciar el campo, así que hágalo cuando nadie escuche. **Vacíe el campo después**, o la protección seguirá leyendo su número en vez del sensor.

**Enterarse después.** La protección actúa sin preguntar, que es lo que importa en una estación desatendida. Cada acción se escribe en `crash.log` (pestaña CRASH); la tarjeta del Dashboard muestra la temperatura, la etapa y las paradas de la última hora, la página Graphs la forma del evento, y una alerta puede avisarle al momento. `grep THERMAL crash.log` cuando entre: vacío significa que no hay nada que saber.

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

### Más para los oyentes

| Problema | Pruebe |
|---|---|
| **AI** late y nada cambia | Está cargando su módulo (unos 1,3 MB) la primera vez; espere unos segundos. |
| La voz suena «aguada» con AI | Baje el deslizador de AI; en estaciones muy débiles una fuerza menor mantiene la voz natural. |
| El principio de las palabras se corta en FM | Baje el umbral de SQ, o apague SQ mientras escucha una estación débil. |
| Falta el botón **3D** o el globo de propagación | Su navegador no tiene WebGL2; actualícelo, o active la aceleración por hardware. |
| No hay botón **IQ** | La estación ha desactivado IQ para los oyentes. |
| IQ se queda en 12 kHz | Todas las plazas del IQ más ancho están ocupadas; la página vuelve a preguntar cada 30 segundos. |
| La indicación **QUAM** no se pone verde | La estación es AM normal, o la señal se desvanece o la comparte otra estación; el estéreo empieza unos 2 segundos después de sintonizar. |
| El texto RTTY sale desordenado | Pruebe **Invert mark / space**; el RTTY de aficionado y Maritime FSK lo dejan sin marcar, Weather y Naval RTTY lo necesitan marcado. |
| No hay marcas de actividad | Actívelas en la esquina del espectro y amplíe a 3,5 MHz o menos; una estación más antigua no tiene marcas. |
| La voz digital está en silencio | Vea *Cuando la voz digital queda en silencio* en el capítulo 11. |
| FT8, FT4 o WSPR no decodifican nada | Sincronice el reloj de su ordenador con la hora de internet. |

### Más para los sysops

| Problema | Compruebe |
|---|---|
| Fedora u openSUSE: el panel o el proxy no arranca al iniciar | SELinux prohíbe a systemd abrir registros en su carpeta personal: `./setup_admin.sh --selinux`, y luego reinicie ambos servicios. |
| Fedora u openSUSE: nadie de fuera puede conectar | firewalld descarta el puerto público: `./setup_admin.sh --firewall`. |
| El panel se queda en *activating*, el registro dice *address already in use* | Una copia arrancada a mano ocupa el puerto: `./manage_admin.sh stop`, y luego `sudo systemctl restart phantomsdr-admin phantomsdr-proxy`. |
| La cascada está vacía a través del proxy | `sdr_host` en `admin_config.json` debe ser `127.0.0.1`; reinicie el panel tras cambiarlo. |
| **Kick** dice *no connections* | `sudo setcap cap_net_admin+ep $(which ss)` |
| El estado siempre muestra OFFLINE | Settings → SDR Process Name debe coincidir con el nombre que muestra `ps`. |
| El informe de spots no arranca | Lea `autorun.log`: normalmente falta el enlace `autorun/node_modules` (`ln -sfn ../frontend/node_modules autorun/node_modules`) o falta `taskset` (paquete util-linux). |
| El informe de spots funciona pero no decodifica nada (`504`, `tap closed 1006`) | La toma de audio no llega al receptor; fíjela en `autorun.json` con `"server": { "host": "127.0.0.1", "port": <su puerto> }`, y luego Stop y Start. |
| Prueba de Telegram: *Forbidden* | Abra primero su bot y pulse **Start**; use su propio Id de @userinfobot, no el del bot. |
| Prueba de e-mail: *Sender address rejected* | Ponga una dirección completa en **FROM**, o haga de **USER** una dirección completa. |
| Ninguna alerta cuando se detuvo un receptor | Tarda un minuto aproximadamente (dos comprobaciones), una alerta se repite como mucho cada 5 minutos, y la casilla del evento debe estar marcada. |
| Luz RADE roja para todos los oyentes | `ps aux | grep rade_helper`; vuelva a arrancar el receptor con su script de inicio, que arranca también el ayudante; System Health muestra si V1 y V2 están listos. |
| `lpcnet_demo: No such file or directory` | La compilación de RADE V1 no terminó: ejecute de nuevo `./install_rade.sh`. |
| Un tema nuevo no aparece en el panel | Reinicie el panel, y luego recargue la página con **Ctrl+F5**. |
| La página Visitors está vacía | Lee `logs/users_*.jsonl`; compruebe que esos archivos existen para los días elegidos. |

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
