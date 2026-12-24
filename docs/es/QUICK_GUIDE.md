# PhantomSDR-Plus — Guía rápida

Esta guía reúne lo más importante en un documento breve: cómo instalar y hacer funcionar una estación, cómo usar el panel de administración y cómo escuchar con la página del receptor. Cada tema termina con un enlace a su capítulo completo en GitHub, donde están todos los detalles.

Los ejemplos usan los puertos que sugiere `install.sh`: **9000** para la página pública, **9001** para el receptor principal, **9010** para el panel de administración. Su estación puede usar otros.

## 1. Qué es PhantomSDR-Plus

PhantomSDR-Plus convierte un ordenador con un receptor SDR en un **WebSDR** público: muchos oyentes, cada uno en su propio navegador, sintonizan el mismo receptor de forma independiente, con cascada en directo, audio en todos los modos habituales y más de veinte decodificadores en la propia página.

### Receptores compatibles

| Receptor | Uso habitual |
|---|---|
| RX-888 MkII | HF 0–30 MHz, toda la banda a la vez |
| RTL-SDR (también Blog V4) | VHF/UHF, por ejemplo 2 m o la banda de FM |
| SDRplay RSP1A | HF o VHF |
| Airspy HF+ | HF y partes de VHF |
| HackRF One | banda ancha |
| RigExpert Fobos | HF o VHF |

Un ordenador puede hacer funcionar varios receptores, cada uno con un botón en la cabecera de la página, y dos ordenadores pueden compartir una dirección pública.

### Qué necesita

- Un ordenador Linux de 64 bits: Ubuntu 22.04 / 24.04 / 26.04, Debian 12 / 13, Fedora, Arch u openSUSE Tumbleweed.
- Al menos una CPU de dos núcleos y 4 GB de RAM; se recomiendan cuatro núcleos o más, 8 GB y una tarjeta gráfica con OpenCL. HF 0–30 MHz con un RX-888 es el caso más exigente.
- Una buena conexión a internet: cada oyente recibe un flujo continuo de audio y cascada.
- Para https://, un nombre DNS (basta un nombre de DNS dinámico gratuito).

Capítulo completo: [Guía de instalación](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/INSTALLATION.md)

## 2. Instalación

### Ejecute el instalador

```bash
cd ~
git clone https://github.com/sv1btl/PhantomSDR-Plus
cd PhantomSDR-Plus
bash install.sh
```

Use el script de su sistema; todos hacen el mismo trabajo:

| Sistema | Script |
|---|---|
| Ubuntu, Debian | `install.sh` |
| Fedora | `install_fedora.sh` |
| Arch | `install_arch.sh` |
| openSUSE Tumbleweed | `install_opensuse.sh` |

El instalador primero hace unas preguntas, después pide una vez la contraseña de sudo y luego trabaja solo: de veinte minutos a más de una hora, según el ordenador y según se instale o no RADE. Al final arranca el receptor y muestra la dirección que usan los oyentes. Cada ejecución escribe un informe, `install.txt`, con el resultado de cada paso.

> **¿Ya tiene PhantomSDR-Plus funcionando?** No lo instale de nuevo: actualícelo (capítulo 6).

### Las preguntas de la estación

| # | Se pregunta |
|---|---|
| 1 | Qué receptor — el conectado se reconoce y se propone |
| 2 | Qué recibir — opciones preparadas, o su propia frecuencia central y frecuencia de muestreo |
| 3 | Su estación — indicativo, nombre, e-mail, locator, ciudad, antena |
| 4 | Internet — su dirección pública o nombre DNS, listados en directorios, https |
| 5 | Puertos y extras — panel de administración, FreeDV RADE, DRM, estadísticas, relé WebSDR, arranque con el ordenador |

Las respuestas se guardan en `station.conf`. Para cambiarlas más tarde, vuelva a hacer las mismas preguntas; ENTER conserva cada respuesta:

```bash
bash configure-station.sh          # preguntar de nuevo
bash configure-station.sh --show   # mostrar las respuestas actuales
```

### Un puerto en el router

Todo lo que usan los oyentes pasa por un puerto público, así que solo ese se redirige en el router:

| Puerto | Qué | Abierto en el router |
|---|---|---|
| 9000 | la página del receptor (`proxy.py`), con `/admin`, `/rade`, `/drm`, `/stats`, `/relay` | **sí, solo este** |
| 9001 | el receptor (spectrumserver) | no |
| 9010 | panel de administración | no |
| 9011 | estadísticas | no |
| 9012 | decodificador FreeDV RADE | no |
| 9013 | relé de diversidad WebSDR | no |
| 9015 | decodificador DRM | no |

Para https:// redirija también los puertos 443 y 80 (capítulo 5).

### Extras que ofrece el instalador

- Decodificación de voz digital **FreeDV RADE** (`install_rade.sh`, también ejecutable después).
- Decodificación de radio digital de onda corta **DRM**.
- **Autorun spot reporter**: decodificación FT8/FT4/WSPR en segundo plano, con informes a PSK Reporter y WSPRnet.
- **Servidor de estadísticas** y **relé WebSDR** (para recepción en diversidad con WebSDR).
- **Arranque con el ordenador.**

Capítulo completo: [Guía de instalación](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/INSTALLATION.md)

## 3. Funcionamiento de la estación

### Arrancar y detener

Cada receptor tiene un script de arranque con su nombre:

```bash
./start-rx888mk2.sh     # o start-rtl.sh, start-rsp1a.sh, start-airspyhf.sh, …
./stop-websdr.sh        # detiene cualquier receptor
```

El script de arranque hace funcionar el receptor en segundo plano bajo un watchdog que lo reinicia si se detiene, por eso **Ctrl+C no lo detiene**: use `./stop-websdr.sh`. El progreso se escribe en `logwebsdr.txt`:

```bash
tail -f logwebsdr.txt
```

Espere a `Server started normally`. Luego abra `http://localhost:9000` en la estación, o `http://YOUR_SERVER_IP:9000` desde otro dispositivo de su red.

### Arranque con el ordenador

```bash
bash setup-autostart.sh            # el script de arranque de station.conf
bash setup-autostart.sh --remove   # dejar de arrancar con el ordenador
```

El receptor arranca entonces con el ordenador sin que nadie haya iniciado sesión, y se detiene limpiamente al apagarlo.

### Recompilar

Tras cambiar el código o la página, recompile con:

```bash
./recompile.sh --both       # o --backend / --frontend
```

Capítulo completo: [Guía de instalación](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/INSTALLATION.md)

## 4. El panel de administración

### Abrirlo

El instalador prepara el panel cuando responde que sí; si no, ejecute `./setup_admin.sh`. Abra:

```
http://YOUR_SERVER_IP:9000/admin
```

La primera contraseña es **`admin`**. En el primer inicio de sesión un asistente de un paso pide una contraseña nueva: cámbiela enseguida. El panel y el proxy funcionan como servicios systemd, `phantomsdr-admin` y `phantomsdr-proxy`:

```bash
sudo systemctl restart phantomsdr-admin
```

### Las páginas

| Página | Qué hace |
|---|---|
| **Dashboard** | Estado del servidor, CPU y memoria, log reciente, un terminal; **System Health** (cada receptor en el aire o no, espacio en disco, último fallo); **UPDATES** (actualizar PhantomSDR-Plus y RADE, o volver a la versión anterior); las tarjetas DRM y de recepción en diversidad |
| **Users** | Cada oyente: nombre o indicativo, ubicación, dirección, frecuencia, modo, decodificador, tiempo conectado, mapa. **Kick** desconecta; **Ban ▾** bloquea 8, 16 o 24 horas, o una red entera (número AS o nombre del proveedor); **Time Limiter** |
| **Receivers** | Cada receptor, qué cubre, su ganancia y si está en el aire; cambiar ajustes, arrancar, detener, renombrar, borrar, añadir uno nuevo |
| **Markers** | Sus propios marcadores de frecuencia, las listas de emisiones HFCC y EiBi, una lista negra |
| **Chat** | El registro del chat; borrar mensajes sueltos o vaciarlo |
| **Waterfall Message** | Un texto para un receptor o para todos: un banner, un texto móvil o escrito dentro de la cascada |
| **Spot Reporting** | El decodificador autorun FT8/FT4/JS8/WSPR: bandas, modos, horas, informes |
| **Graphs** | Frecuencia, carga y temperatura de la CPU y oyentes, hasta 24 horas |
| **Visitors** | Estadísticas privadas de visitantes de 1 a 31 días |
| **Settings** | Contraseña, carpetas, puertos, botones de arranque/parada, la tarjeta **HTTPS**, **Thermal Guard**, **Alerts** (e-mail y/o Telegram cuando un receptor sale del aire o se reinicia, la CPU se sobrecalienta o se registra un fallo) y **Backup & restore** de los ajustes de la estación |
| **Site Info**, **Config**, **Logs** | Nombre, ubicación y descripción de la estación; editar los archivos de configuración; leer cualquier log |

Un botón **THEME** en la barra superior cambia el aspecto. El panel funciona también en un teléfono.

### Time Limiter

En la página **Users**, la tarjeta **TIME LIMITER** desconecta a los oyentes que han dejado de usar la página: **Off** (por defecto), 15, 30, 60 o 120 minutos. Usar la página es un clic, una tecla, un toque, la rueda o un mando CAT; solo escuchar o un decodificador que funciona solo no cuentan. Se avisa al oyente un minuto antes (*"Are you still there?"* con **I'm here**) y después puede pulsar **Connect again**: no se bloquea a nadie. Los oyentes del ordenador de la estación o de su red local nunca se desconectan.

Capítulo completo: [Panel de administración](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/ADMIN_PANEL_SETUP.md)

## 5. Más receptores, dos ordenadores, https

### Un segundo receptor en el mismo ordenador

```bash
./add-receiver.sh
```

Pregunta qué receptor y qué debe cubrir, instala su controlador, escribe sus ajustes, lo añade a `receivers.toml` y lo arranca. La página **Receivers** del panel hace lo mismo con **ADD NEW RECEIVER**. Los oyentes ven entonces un botón por receptor en la cabecera de la página; el cambio se hace sin recargar, y **Show All** muestra las cascadas de los demás receptores bajo la propia.

Capítulo completo: [Varios receptores](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/MULTI_RECEIVER.md)

### Dos ordenadores tras una dirección

Un receptor en un segundo ordenador de la misma red puede compartir la dirección pública: el `proxy.py` del ordenador público pasa cada oyente al receptor que eligió. En resumen:

- En el segundo ordenador, en el `config-….toml` de su receptor, bajo `[server]`, ponga `port=9001`, `host="0.0.0.0"` y `trusted_proxy="<dirección local del ordenador público>"`.
- En el ordenador público, añada a `receivers.toml` un bloque con `host = "<dirección del segundo ordenador>"` y después `sudo systemctl restart phantomsdr-proxy`.
- En el router redirija solo el puerto del ordenador público.

Con `trusted_proxy` el segundo receptor ve la dirección y la ubicación propias de cada visitante, y el panel del ordenador público lista, expulsa, bloquea y limita en tiempo a los oyentes de ambos. Instale la misma versión de PhantomSDR-Plus en los dos ordenadores.

Capítulo completo: [Dos ordenadores, una dirección](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/TWO_COMPUTERS.md)

### https://

Con https:// el navegador muestra el candado y da a la página su mejor vía de audio. Necesita un nombre DNS y los puertos 443 y 80 redirigidos a la estación, además del 9000. Elija https en las preguntas de la estación, o en una estación que ya funciona:

```bash
bash setup-https.sh
bash setup-https.sh --status
```

Instala Caddy, que obtiene un certificado gratuito de Let's Encrypt y lo renueva solo. La dirección http sigue funcionando.

Capítulo completo: [Acceso seguro (HTTPS)](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/HTTPS.md)

## 6. Mantener la estación al día

### Desde el panel de administración

La tarjeta **UPDATES** del Dashboard muestra si GitHub tiene una versión más reciente y actualiza con un botón; muestra el log y puede volver a la versión anterior. El decodificador RADE V2 también se actualiza allí.

### Desde la línea de comandos

```bash
cd ~/PhantomSDR-Plus
bash update.sh
```

Muestra lo que cambiaría y pregunta **Update these files now?** (ENTER significa no). Responda `y` y detiene los servicios de la estación, guarda una copia de cada archivo que sustituye en `update-backups/`, escribe los archivos nuevos, recompila lo que cambió y vuelve a arrancarlo todo.

- **Sus propios archivos nunca se tocan**: `station.conf`, los `config-….toml` de los receptores, los marcadores, `admin_config.json`, la información de la estación, la lista de frecuencias, el historial del chat, los logs.
- Por un archivo que usted modificó (un script de arranque, por ejemplo) se le pregunta: conservar el suyo, tomar el nuevo o conservar ambos.
- **Deshacer** la última actualización: `./update.sh --restore LAST`.
- Una instalación antigua sin `update.sh` lo descarga una vez:

```bash
curl -fLO https://raw.githubusercontent.com/sv1btl/PhantomSDR-Plus/main/update.sh
```

Los decodificadores RADE se actualizan con `./install_rade.sh` (o `./update_rade.sh` solo para V2).

Capítulo completo: [Guía de instalación](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/INSTALLATION.md)

## 7. Escuchar — la página del receptor

### Primeros pasos

Abra la dirección de la estación en un navegador, pulse el botón de inicio y **haga clic en una señal** de la cascada: el receptor sintoniza allí y empieza el audio. Escriba una frecuencia en el cuadro de frecuencia o use los botones de banda.

### Sintonizar

- **Clic** en la cascada para sintonizar; **arrastrar** para mover la vista.
- La **rueda del ratón** sobre la cascada hace zoom; con **Ctrl** o **Mayús** sintoniza.
- Las **flechas** sintonizan desde cualquier sitio: Arriba/Abajo ±10 Hz, Izquierda/Derecha ±100 Hz; con **Mayús** ±1 kHz / ±10 kHz, con **Ctrl** ±100 kHz / ±500 kHz.
- En la indicación de frecuencia, la rueda o un clic sobre una cifra la cambia.
- **Escape** cierra la ventana emergente abierta.

### Modos

| Modo | Para |
|---|---|
| **AM**, **QUAM** | radiodifusión AM; QUAM reproduce AM estéreo C-QUAM |
| **USB**, **LSB** | voz de radioaficionado (USB por encima de 10 MHz, LSB por debajo) y modos digitales (USB) |
| **CW**, **CW-L** | código Morse |
| **FM**, **WBFM** | FM estrecha (voz en VHF); FM de radiodifusión de banda ancha |
| **IQ** | la señal en bruto, para software de decodificación |
| **RADE**, **DRM** | voz digital FreeDV; Digital Radio Mondiale (capítulo 9) |

La banda de paso se cambia arrastrando sus bordes en la cascada o con la ventana **IF Filters**.

### Controles de audio

- **AGC** — **Auto** (por defecto), **Fast**, **Medium** o **Slow**: lo rápido que vuelve el nivel cuando una señal se debilita.
- **Controles de ruido** — **NR** (reducción de ruido), **NB** (noise blanker, para chasquidos e impulsos), **NS** (supresión del ruido de fondo), **AN** (notch automático, para portadoras), **SQL** (squelch automático) y **AI** (reducción de ruido con IA). Se combinan libremente y nunca afectan a los decodificadores.
- **Búfer** — si el audio se corta, suba el búfer un paso; con buena conexión manténgalo bajo para menos retardo.
- **Mute** y el control de **volumen**.

### La pantalla

- **S-meter**, analógico o digital, con retención **Peak**.
- **Cascada** con **Auto Adj.** para los colores, espectro 3D, superposición del plan de bandas, marcadores de frecuencia (un clic en un marcador sintoniza y, en modos digitales, arranca su decodificador) y marcadores de actividad.
- **Gráfico de intensidad de señal** y un analizador de audio.

### Más en la página

- **Su nombre o indicativo** — visible para los demás oyentes y en el chat.
- **Chat** con los demás oyentes.
- **Bookmarks** — guardar frecuencias con un nombre y compartirlas.
- **Users** — quién escucha y desde dónde.
- **EiBi schedule** y **Band propagation** — qué se emite y qué bandas están abiertas.
- **Grabación** de audio, o de audio con la cascada.
- **Tema claro** — el botón sol/luna cambia entre una página clara y una oscura.
- **Receivers** — en una estación con varios receptores, un botón para cada uno.

### En un teléfono

- **`/mobile`** — una página simplificada sin cascada, con la mitad de datos aproximadamente: entrada de frecuencia, modos, S-meter, bandas, bookmarks, usuarios, chat.
- **La vista ampliada** — la página completa con disposición para teléfono, con la cascada; la frecuencia queda en el centro.

### Lectores de pantalla

La página se puede usar con un lector de pantalla: atajos con **Alt+Mayús**, y se leen los textos de los decodificadores y el chat.

Capítulo completo: [Guía del usuario](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/USER_GUIDE.md)

## 8. Decodificadores

Cada decodificador funciona en el navegador del oyente, así que cada oyente puede decodificar una señal distinta. Arranque uno con su botón en la fila **Decoders**, o ponga **Decoder** en **ON** y elija de la lista. Su panel se abre bajo los controles; el botón otra vez, o **— Select decoder —**, lo detiene. Un clic en un marcador de frecuencia de un modo digital también arranca su decodificador, y **Decoder ID** reconoce el modo de una señal desconocida.

| Decodificador | Qué decodifica | Modo habitual |
|---|---|---|
| **FT8**, **FT4**, **FT2** | modos digitales de radioaficionado para señales débiles | USB |
| **JS8** | mensajes de teclado de JS8Call | USB |
| **WSPR** | balizas de propagación de señales débiles | USB |
| **CW** | código Morse, con un **CW Browser** que decodifica todas las señales a la vez | CW |
| **QRSS** | balizas CW muy lentas, como imagen | USB |
| **FLDIGI** | RTTY, PSK31/63/125, Olivia, Contestia, MFSK, DominoEX, THOR, THROB, Hellschreiber, MT63, FST4W, MSK144, ALE 2G, Packet y APRS | USB (Packet 1200 Bd: FM) |
| **SSTV** | imágenes de televisión de barrido lento | USB |
| **HF FAX** | cartas de fax meteorológico | USB |
| **NAVTEX** | mensajes de seguridad marítima | USB |
| **SERVICES** | mensajes de aeronaves HFDL, RTTY marítimo y meteorológico, DSC, señales horarias, selcall, modos utility | USB |
| **DRM** | radiodifusión digital (decodificada en el servidor) | DRM |
| **RADE** | voz digital FreeDV (decodificada en el servidor) | USB |

Consejos:

- Sintonice la frecuencia que propone el panel del decodificador, en el modo indicado; la mayoría de los modos digitales usan USB.
- Mientras un decodificador está abierto, el AGC queda en Slow, y los controles de ruido no le llegan, así que ajústelos libremente de oído.
- Los spots de FT8, FT4, JS8 y WSPR pueden enviarse a PSK Reporter y WSPRnet con el indicativo de la estación mediante el autorun spot reporter (capítulo 4, Spot Reporting).

Capítulo completo: [Decodificadores](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/DECODERS.md)

## 9. RADE y DRM

### FreeDV RADE

**RADE** es el modo de voz digital de FreeDV: voz clara a partir de señales débiles de HF en unos 1,5 kHz. Las dos versiones se decodifican en el servidor de la estación con un pequeño programa auxiliar, instalado con `install_rade.sh` (el instalador lo ofrece):

- **RADE-v2U** — RADE V2, el modo de FreeDV 3.0 y posteriores, siempre USB.
- **RADE-v1U** / **RADE-v1L** — RADE V1, en USB o LSB.

Pulse el botón, sintonice la estación en su frecuencia USB, y el panel muestra cuándo el decodificador está sincronizado y la relación señal/ruido. En V2 aparece una indicación **Tune up / Tune down** cuando la frecuencia está desviada unos 62 Hz. Un clic en una estación de la lista **FreeDV Reporter** sintoniza allí y elige por sí mismo la versión de RADE correcta. Actualice los decodificadores con `./install_rade.sh` o desde el Dashboard del panel.

Capítulo completo: [RADE README](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/RADE_README.md)

### DRM

**DRM** (Digital Radio Mondiale) es radiodifusión digital en onda corta y onda media. Pulse **DRM**, elija una emisión y haga clic en **⇒ Tune**, o sintonice el centro de un canal DRM; en cuanto **Audio** se pone verde, sale sonido. DRM se decodifica en el servidor; el operador fija en el Dashboard cuántos oyentes DRM puede haber a la vez.

Capítulo completo: [Decodificadores](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/DECODERS.md)

## 10. Recepción en diversidad, software KiwiSDR, control del transceptor

### Recepción en diversidad

Combine el receptor con un segundo receptor en otro lugar — otro PhantomSDR-Plus, un KiwiSDR, un UberSDR o un WebSDR — y escuche siempre el lugar con mejor señal. Cuando uno se desvanece, el otro normalmente no. Todo funciona en el navegador del oyente; solo un WebSDR como pareja necesita el relé WebSDR en la estación.

Capítulo completo: [Recepción en diversidad](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/RECEIVE_DIVERSITY.md)

### Software KiwiSDR

Con `[kiwi_emulation]` activado en la configuración del receptor, el software escrito para KiwiSDR — AetherSDR, kiwiclient y otros — se conecta directamente a la estación, en el mismo puerto. Está desactivado hasta que usted lo active.

Capítulo completo: [Emulación de cliente KiwiSDR](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/Aether_config.md)

### Control del transceptor

Mantenga su propio transceptor y un receptor en la misma frecuencia, modo y filtro: gire el dial del transceptor y la cascada le sigue, haga clic en una señal y el transceptor sintoniza allí, y el receptor puede callar mientras usted transmite. Solo mueve su propia sesión de escucha. Tres maneras:

- **Desktop PhantomSDR+**, la aplicación de escritorio, con su menú **Rig** (Linux y Windows).
- El botón **TCI-CAT** de la página del receptor, para ExpertSDR, AetherSDR, Thetis o cualquier transceptor Hamlib mediante un pequeño puente.
- **CATsync Tool**, un programa aparte para Windows.

Capítulo completo: [Control del transceptor](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/RIG_CONTROL.md)

## 11. Proteger la estación

### Límites de conexión

Un receptor público puede ser inundado por una dirección que abre muchas sesiones. La configuración del receptor tiene límites por dirección bajo `[limits]`: `per_ip` (oyentes por dirección), `per_ip_sockets` y `per_ip_rate`. Un oyente rechazado ve el motivo, y la página no reintenta por sí misma. Los bloqueos del panel, también los de redes enteras, se suman a ellos.

Capítulo completo: [Límites de conexión](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/CONNECTION_LIMITS.md)

### Protección térmica

Un WebSDR mantiene la CPU ocupada todo el día. El thermal guard detiene el servidor si la CPU se sobrecalienta y lo vuelve a arrancar cuando se ha enfriado, con límites tomados de su propia CPU. Viene en modo solo registro: nada está protegido hasta que elija un modo — panel → **Settings** → **THERMAL GUARD** → **MODE** → `stop+restart`.

Capítulo completo: [Thermal Guard](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/THERMAL_GUARD.md)

### Estadísticas

El servidor de estadísticas opcional reúne estadísticas de oyentes para la página pública **Statistics**; la página **Visitors** del panel guarda estadísticas privadas para el operador.

Capítulo completo: [Servidor de estadísticas](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/sdr-stats/readme_es.md)

## 12. Solución de problemas

### Para oyentes

| Problema | Pruebe |
|---|---|
| No hay sonido | Pulse el botón de inicio; compruebe que la pestaña y el ordenador no están silenciados; haga clic en una señal fuerte; pruebe otro modo; recargue la página (F5). |
| Sonido distorsionado | Baje el volumen, use el modo correcto (señal AM en AM), estreche el filtro. |
| El sonido se corta o va con retraso | Suba el búfer un paso; prefiera Wi-Fi o cable a los datos móviles; cierre otras pestañas. |
| La cascada se para | Compruebe la conexión, cierre otras pestañas, recargue la página. |
| *Disconnected … without activity* | El Time Limiter de la estación; pulse **Connect again**. |

### Para operadores

| Problema | Compruebe |
|---|---|
| La instalación falló | Lea `install.txt`: indica qué paso falló y por qué. Vuelva a ejecutar el instalador tras corregirlo. |
| El receptor no arranca | `tail -f logwebsdr.txt`; ¿está conectado el receptor? Ejecute `./stop-websdr.sh` y luego otra vez el script de arranque. |
| No se encuentra el dispositivo | Desconéctelo y vuelva a conectarlo; cierre la sesión y vuelva a entrar tras la instalación (permisos de grupo). En un RTL-SDR, el controlador DVB-T del kernel no debe ocuparlo. |
| No hay página desde otros ordenadores | El cortafuegos y la redirección del puerto público (9000) en el router. |
| Puerto ya en uso | Otro programa o una segunda copia del receptor: `./stop-websdr.sh` y vuelva a arrancar. |
| El panel no se abre | `sudo systemctl status phantomsdr-admin phantomsdr-proxy`; reinícielos. |
| https no funciona | `bash setup-https.sh --status`; puertos 443 y 80 redirigidos, el nombre DNS apuntando a su dirección. |
| Tras una actualización algo va mal | `./update.sh --restore LAST`, o **back to previous** en el Dashboard. |

Capítulos completos: [Guía de instalación](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/INSTALLATION.md), [Guía del usuario](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/USER_GUIDE.md)

## 13. Dónde leer más

La documentación completa está en GitHub, en siete idiomas: <https://github.com/sv1btl/PhantomSDR-Plus/tree/main/docs>

| Capítulo | Trata de |
|---|---|
| [Guía de instalación](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/INSTALLATION.md) | requisitos, instaladores, configuración, receptores, actualización, problemas |
| [Panel de administración](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/ADMIN_PANEL_SETUP.md) | cada página del panel |
| [Guía del usuario](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/USER_GUIDE.md) | cada control de la página del receptor |
| [Decodificadores](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/DECODERS.md) | cada decodificador, sus frecuencias y ajustes |
| [RADE README](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/RADE_README.md) | FreeDV RADE V1 y V2 |
| [Varios receptores](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/MULTI_RECEIVER.md), [Dos ordenadores](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/TWO_COMPUTERS.md), [HTTPS](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/HTTPS.md) | estaciones mayores y acceso seguro |
| [Recepción en diversidad](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/RECEIVE_DIVERSITY.md), [Control del transceptor](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/RIG_CONTROL.md), [Emulación KiwiSDR](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/Aether_config.md) | escuchar con dos receptores, con su propio transceptor, con software KiwiSDR |
| [Límites de conexión](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/CONNECTION_LIMITS.md), [Thermal Guard](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/THERMAL_GUARD.md), [Servidor de estadísticas](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/sdr-stats/readme_es.md) | proteger y vigilar la estación |
| [Apéndice](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/es/Appendix.md) | cada orden en una tabla |
