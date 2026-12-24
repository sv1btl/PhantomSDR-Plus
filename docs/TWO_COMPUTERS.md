# Two Computers, One Address — Sysop Manual

**Two PhantomSDR-Plus computers on the same network, reached through one public address, with buttons on the page to switch between them.**

It is not a cluster: the two computers do not share their CPU or merge into one receiver. Each keeps its own radio, waterfall, chat and admin panel. For several receivers on **one** computer see [Several Receivers](MULTI_RECEIVER.md) instead.

The examples use `192.168.1.10` for the public computer, `192.168.1.20` for the second one, the DNS name `myname.ddns.net` and the ports `install.sh` suggests. Put your own in their place. Give both computers a fixed local address, and install the same PhantomSDR-Plus version on both.

---

## How it works

```
visitor ──► router ──► proxy.py (192.168.1.10:9000) ──┬──► main receiver  127.0.0.1:9001
                                                      └──► second receiver  192.168.1.20:9001
```

Every visitor arrives at the public computer. Its `proxy.py` reads `receivers.toml` and passes each visitor to the receiver they chose:

- `http://myname.ddns.net:9000/?rx=main` — main receiver
- `http://myname.ddns.net:9000/?rx=second` — second receiver

An address without `?rx=` opens the receiver the visitor used last, and the main one on a first visit.

---

## 1. The second computer (192.168.1.20)

In the `config-….toml` its receiver uses, set `port` where it already stands under `[server]` and add the `trusted_proxy` line there; do not add a second `[server]` section:

```toml
[server]
port=9001
trusted_proxy="192.168.1.10"
```

If `[server]` has a line `host="127.0.0.1"`, change it to `host="0.0.0.0"`, or the public computer cannot reach the receiver.

`trusted_proxy` is the public computer's local address. From that address alone this receiver believes the visitor's own address, which `proxy.py` passes on, and it lets that computer's admin panel read its listener list, kick, unban and set the Time Limiter. So every visitor is shown with their own location, and the per-IP limits and the Time Limiter count each visitor on their own. Several addresses are separated by commas. Do not run `setup-firewall.sh` here: the public computer is the one that faces the internet.

In both `frontend/site_information.json` and `frontend/dist/site_information.json` set:

```json
"siteReceiverId": "second",
"siteReceiversList": "",
"siteIP": "http://myname.ddns.net:9000",
```

`siteReceiverId` must be the same as the `id` in `receivers.toml` below. Restart the receiver. If this computer runs a firewall, let `192.168.1.10` reach port 9001.

---

## 2. The public computer (192.168.1.10)

First check that it reaches the second one:

```bash
curl -I http://192.168.1.20:9001/
```

Any HTTP answer is good. Then create `receivers.toml` in the PhantomSDR-Plus folder; if the file already exists, add only the second block:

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

Leave `launcher` out of the second block: this computer does not start that receiver. Leave `url` out too, and the buttons stay on the address the visitor opened, http or https. Restart the proxy:

```bash
sudo systemctl restart phantomsdr-proxy
```

---

## 3. The router

Forward the public port (TCP 9000) to `192.168.1.10`. Forward nothing to `192.168.1.20`.

---

## 4. Only https://, with no port in the address

The same two receivers can sit behind `https://myname.ddns.net/` alone:

```
visitor ──► router 443 ──► Caddy / nginx ──► proxy.py (192.168.1.10:9014) ──► main receiver / second receiver
```

There are two proxies, each with its own job: the https one (Caddy, nginx …) holds the certificate, and `proxy.py` chooses the receiver. The https proxy must send everything to `proxy.py` on port 9014, never directly to a receiver.

- **No https proxy yet:** run `bash setup-https.sh` on the public computer. It installs Caddy and obtains the certificate.
- **Your own reverse proxy:** run `bash configure-station.sh` on the public computer and choose **3** at the https question; `bash configure-station.sh --proxy-guide` prints the settings for it. See [Your own reverse proxy](HTTPS.md#your-own-reverse-proxy).
- **Router:** forward TCP 80 and 443 to the computer where the https proxy runs, and remove the forward of port 9000.
- **Second computer:** set `"siteIP": "https://myname.ddns.net"` in the two files of step 1. It needs no certificate of its own.

Check it with `bash setup-https.sh --status`, then from outside your network, for example from a phone on mobile data.

Without the public port 9000 you lose what works over plain http only:

- the websdr.org and sdr-list.xyz listings, which use the http address, may stop working;
- Kiwi programs cannot connect from outside;
- stations that use http only cannot take your receiver as a diversity partner;
- old links with `:9000` stop working.

---

## Good to know

- **Admin panels.** Each computer keeps its own. Start, stop and update the second receiver from its own panel. The public computer's **Users** page lists the listeners of both computers, with their locations and on the map; the **RX** column says which receiver each one uses.
- **Kick, ban and the Time Limiter** from the public computer's panel: they reach both computers. A Time Limiter saved there is sent to the second receiver every minute and replaces the one set on its own panel.
- **Listener list.** The **Users** tab of each receiver shows its own listeners with their own locations, and so do the names on the waterfall.
- **RADE, DRM and statistics** come from the public computer for both receivers.
- **Kiwi programs** always reach the main receiver.
- **Directories.** Turn the second receiver's own listings off in its config: `register_online=false` under `[websdr]` and `enabled=false` under `[websdr.org]`.

---

## Troubleshooting

| Symptom | What to check |
|---|---|
| `curl` gets no answer | The second receiver is stopped, has `host="127.0.0.1"`, or a firewall blocks port 9001. |
| The second button is missing | The proxy does not list a receiver it cannot reach: repeat the `curl` test. After creating `receivers.toml`, restart the proxy. |
| The fourth listener is refused on the second receiver, or every listener of the second receiver shows as Local | `trusted_proxy` is missing or is not the public computer's local address; correct it and restart the receiver. |
| The public computer's **Users** page says *Not listed: SECOND: … does not let this computer in* | The second computer runs an older version (update it), or `trusted_proxy` is missing there. *no answer* means the second receiver is stopped or a firewall blocks port 9001. |
| The page of the second receiver highlights the main one | The second computer runs an older version, which relies on `siteReceiverId` alone: set it to the `id` in `receivers.toml`, or update that computer. |
| The settings were lost after `configure-station.sh` ran on the second computer | It writes `siteIP` again: put the public address back in both files. |
