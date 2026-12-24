# Dos ordenadores, una dirección — Manual del sysop

**Dos ordenadores PhantomSDR-Plus en la misma red, accesibles por una sola dirección pública, con botones en la página para pasar de uno a otro.**

No es un clúster: los dos ordenadores no comparten el procesador ni se funden en un solo receptor. Cada uno conserva su propia radio, cascada, chat y panel de administración. Para varios receptores en **un** ordenador vea [Varios receptores](MULTI_RECEIVER.md).

Los ejemplos usan `192.168.1.10` para el ordenador público, `192.168.1.20` para el segundo, el nombre DNS `myname.ddns.net` y los puertos que propone `install.sh`. Ponga los suyos en su lugar. Dé a ambos ordenadores una dirección local fija e instale la misma versión de PhantomSDR-Plus en los dos.

---

## Cómo funciona

```
visitante ──► router ──► proxy.py (192.168.1.10:9000) ──┬──► receptor principal  127.0.0.1:9001
                                                        └──► segundo receptor  192.168.1.20:9001
```

Todos los visitantes llegan al ordenador público. Su `proxy.py` lee `receivers.toml` y pasa a cada visitante al receptor que ha elegido:

- `http://myname.ddns.net:9000/?rx=main` — receptor principal
- `http://myname.ddns.net:9000/?rx=second` — segundo receptor

Una dirección sin `?rx=` abre el último receptor que usó el visitante y, en la primera visita, el principal.

---

## 1. El segundo ordenador (192.168.1.20)

En el `config-….toml` que usa su receptor, ponga `port` donde ya está bajo `[server]` y añada allí la línea `trusted_proxy`; no añada una segunda sección `[server]`:

```toml
[server]
port=9001
trusted_proxy="192.168.1.10"
```

Si en `[server]` hay una línea `host="127.0.0.1"`, cámbiela por `host="0.0.0.0"`; si no, el ordenador público no puede llegar al receptor.

`trusted_proxy` es la dirección local del ordenador público. Solo desde esa dirección este receptor cree la dirección propia del visitante, que `proxy.py` transmite, y solo al panel de administración de ese ordenador le permite leer su lista de oyentes, expulsar, levantar bloqueos y fijar el Time Limiter. Así cada visitante aparece con su propia ubicación, y los límites por IP y el Time Limiter cuentan a cada visitante por separado. Varias direcciones se separan con comas. No ejecute aquí `setup-firewall.sh`: el que da a internet es el ordenador público.

Tanto en `frontend/site_information.json` como en `frontend/dist/site_information.json` ponga:

```json
"siteReceiverId": "second",
"siteReceiversList": "",
"siteIP": "http://myname.ddns.net:9000",
```

`siteReceiverId` debe ser igual al `id` de `receivers.toml`, más abajo. Reinicie el receptor. Si este ordenador tiene un cortafuegos, permita que `192.168.1.10` llegue al puerto 9001.

---

## 2. El ordenador público (192.168.1.10)

Compruebe primero que llega al segundo:

```bash
curl -I http://192.168.1.20:9001/
```

Cualquier respuesta HTTP es buena. Después cree `receivers.toml` en la carpeta PhantomSDR-Plus; si el archivo ya existe, añada solo el segundo bloque:

```toml
[[receiver]]
id = "main"
name = "HF"
port = 9001
default = true

[[receiver]]
id = "second"
name = "VHF"
host = "192.168.1.20"
port = 9001
```

No ponga `launcher` en el segundo bloque: este ordenador no arranca ese receptor. Tampoco ponga `url`, y los botones se quedarán en la dirección que abrió el visitante, http o https. Reinicie el proxy:

```bash
sudo systemctl restart phantomsdr-proxy
```

---

## 3. El router

Redirija el puerto público (TCP 9000) a `192.168.1.10`. No redirija nada a `192.168.1.20`.

---

## 4. Solo https://, sin puerto en la dirección

Los mismos dos receptores pueden estar solo detrás de `https://myname.ddns.net/`:

```
visitante ──► router 443 ──► Caddy / nginx ──► proxy.py (192.168.1.10:9014) ──► receptor principal / segundo receptor
```

Hay dos proxies, cada uno con su tarea: el de https (Caddy, nginx …) guarda el certificado y `proxy.py` elige el receptor. El proxy https debe enviarlo todo a `proxy.py`, en el puerto 9014, nunca directamente a un receptor.

- **Aún no tiene proxy https:** ejecute `bash setup-https.sh` en el ordenador público. Instala Caddy y obtiene el certificado.
- **Su propio proxy inverso:** ejecute `bash configure-station.sh` en el ordenador público y elija **3** en la pregunta de https; `bash configure-station.sh --proxy-guide` muestra los ajustes necesarios. Vea [Su propio proxy inverso](HTTPS.md#su-propio-proxy-inverso).
- **Router:** redirija TCP 80 y 443 al ordenador donde funciona el proxy https y quite la redirección del puerto 9000.
- **Segundo ordenador:** ponga `"siteIP": "https://myname.ddns.net"` en los dos archivos del paso 1. No necesita certificado propio.

Compruébelo con `bash setup-https.sh --status` y después desde fuera de su red, por ejemplo con un teléfono usando datos móviles.

Sin el puerto público 9000 se pierde lo que solo funciona por http:

- las entradas de websdr.org y sdr-list.xyz usan la dirección http y pueden dejar de funcionar;
- los programas Kiwi no pueden conectarse desde fuera;
- las estaciones que solo usan http no pueden tomar su receptor como pareja de diversidad;
- los enlaces antiguos con `:9000` dejan de funcionar.

---

## Conviene saber

- **Paneles de administración.** Cada ordenador conserva el suyo. Inicie, detenga y actualice el segundo receptor desde su propio panel. La página **Users** del ordenador público lista a los oyentes de ambos ordenadores, con sus ubicaciones y en el mapa; la columna **RX** indica qué receptor usa cada uno.
- **Expulsar, bloquear y el Time Limiter** desde el panel del ordenador público: llegan a ambos ordenadores. Un Time Limiter guardado allí se envía cada minuto al segundo receptor y sustituye al fijado en su propio panel.
- **Lista de oyentes.** La pestaña **Users** de cada receptor muestra a sus propios oyentes con sus propias ubicaciones, y lo mismo los nombres sobre la cascada.
- **RADE, DRM y estadísticas** vienen del ordenador público para los dos receptores.
- **Los programas Kiwi** llegan siempre al receptor principal.
- **Directorios.** Desactive las entradas propias del segundo receptor en su configuración: `register_online=false` en `[websdr]` y `enabled=false` en `[websdr.org]`.

---

## Solución de problemas

| Síntoma | Qué comprobar |
|---|---|
| `curl` no recibe respuesta | El segundo receptor está parado, tiene `host="127.0.0.1"` o un cortafuegos bloquea el puerto 9001. |
| Falta el segundo botón | El proxy no muestra un receptor al que no llega: repita la prueba con `curl`. Tras crear `receivers.toml`, reinicie el proxy. |
| El cuarto oyente es rechazado en el segundo receptor, o todos los oyentes del segundo receptor aparecen como Local | Falta `trusted_proxy` o no es la dirección local del ordenador público; corríjalo y reinicie el receptor. |
| La página **Users** del ordenador público dice *Not listed: SECOND: … does not let this computer in* | El segundo ordenador tiene una versión anterior (actualícelo), o allí falta `trusted_proxy`. *no answer* significa que el segundo receptor está detenido o que un cortafuegos bloquea el puerto 9001. |
| La página del segundo receptor resalta el principal | El segundo ordenador tiene una versión anterior, que depende solo de `siteReceiverId`: póngale el `id` de `receivers.toml` o actualice ese ordenador. |
| Los ajustes se perdieron tras ejecutar `configure-station.sh` en el segundo ordenador | Vuelve a escribir `siteIP`: ponga de nuevo la dirección pública en los dos archivos. |
