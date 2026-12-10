#!/usr/bin/env python3
"""
ALBIONE Active Docker & Spindown Control Panel (Zero-Token Native Service)
Porta: 8099 | Autenticazione: HTTP Basic | Whitelist rigida servizi
"""
import base64
import json
import os
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

PORT = int(os.environ.get("ALBIONE_CONTROL_PORT", "8099"))
AUTH_USER = os.environ.get("ALBIONE_CONTROL_USER", "vixco")
AUTH_PASS = os.environ.get("ALBIONE_CONTROL_PASS", "<SECRET_REDACTED>")

SERVICES = [
    {
        "id": "nextcloud",
        "name": "Nextcloud 34",
        "icon": "☁️",
        "desc": "Cloud famiglia, foto mobile, calendari (App + MariaDB + Redis)",
        "port": 8082,
        "proto": "http",
        "compose": "/opt/albione-docker/nextcloud/docker-compose.yml",
        "compose_services": None,  # intero stack
        "containers": ["albione-nextcloud-app", "albione-nextcloud-db", "albione-nextcloud-redis"],
    },
    {
        "id": "paperless",
        "name": "Paperless-ngx (OCR)",
        "icon": "📄",
        "desc": "Archivio PDF & OCR ita+eng (Web + PostgreSQL + Redis)",
        "port": 8010,
        "proto": "http",
        "compose": "/opt/albione-docker/paperless/docker-compose.yml",
        "compose_services": None,
        "containers": ["albione-paperless-web", "albione-paperless-db", "albione-paperless-redis"],
    },
    {
        "id": "filebrowser",
        "name": "Filebrowser (ALBIONE Cloud)",
        "icon": "📁",
        "desc": "Accesso file web multi-utente (Personale + Famiglia)",
        "port": 8080,
        "proto": "http",
        "compose": "/opt/albione-docker/docker-compose.yml",
        "compose_services": ["filebrowser"],
        "containers": ["albione-filebrowser"],
    },
    {
        "id": "syncthing",
        "name": "Syncthing",
        "icon": "🔄",
        "desc": "Sincronizzazione P2P PC e smartphone",
        "port": 8384,
        "proto": "http",
        "compose": "/opt/albione-docker/docker-compose.yml",
        "compose_services": ["syncthing"],
        "containers": ["albione-syncthing"],
    },
    {
        "id": "portainer",
        "name": "Portainer CE",
        "icon": "🐳",
        "desc": "Gestione avanzata container, log e immagini Docker",
        "port": 9443,
        "proto": "https",
        "compose": "/opt/albione-docker/docker-compose.yml",
        "compose_services": ["portainer"],
        "containers": ["albione-portainer"],
    },
    {
        "id": "uptime-kuma",
        "name": "Uptime Kuma",
        "icon": "🟢",
        "desc": "Monitoraggio uptime e latenza servizi",
        "port": 3001,
        "proto": "http",
        "compose": "/opt/albione-docker/docker-compose.yml",
        "compose_services": ["uptime-kuma"],
        "containers": ["albione-uptime-kuma"],
    },
    {
        "id": "homepage",
        "name": "Homepage Dashboard",
        "icon": "🏠",
        "desc": "Dashboard web principale su porta 3000",
        "port": 3000,
        "proto": "http",
        "compose": "/opt/albione-docker/docker-compose.yml",
        "compose_services": ["homepage"],
        "containers": ["albione-homepage"],
    },
]

SERVICE_MAP = {s["id"]: s for s in SERVICES}


def run_cmd(args, timeout=60):
    res = subprocess.run(args, capture_output=True, text=True, timeout=timeout)
    return res.returncode, res.stdout.strip(), res.stderr.strip()


def get_docker_inspect():
    rc, out, _ = run_cmd(["docker", "ps", "-a", "--format", "{{.Names}}|{{.State}}|{{.Status}}"])
    states = {}
    if rc == 0 and out:
        for line in out.splitlines():
            parts = line.split("|", 2)
            if len(parts) == 3:
                states[parts[0]] = {"state": parts[1], "status": parts[2]}
    # Stats RAM solo per i container in esecuzione
    rc2, out2, _ = run_cmd(["docker", "stats", "--no-stream", "--format", "{{.Name}}|{{.MemUsage}}|{{.CPUPerc}}"])
    stats = {}
    if rc2 == 0 and out2:
        for line in out2.splitlines():
            parts = line.split("|", 2)
            if len(parts) == 3:
                stats[parts[0]] = {"mem": parts[1].split("/")[0].strip(), "cpu": parts[2].strip()}
    return states, stats


def get_system_metrics():
    # RAM da free -m
    rc, out, _ = run_cmd(["free", "-m"])
    ram_used = ram_total = ram_avail = 0
    if rc == 0:
        for line in out.splitlines():
            if line.startswith("Mem:"):
                cols = line.split()
                ram_total = int(cols[1])
                ram_used = int(cols[2])
                ram_avail = int(cols[6])
    # Load avg
    load_avg = open("/proc/loadavg").read().split()[:3]
    # Spindown minutes
    spindown_min = 15
    try:
        for line in open("/etc/albione_spindown.conf"):
            if line.startswith("SPINDOWN_MINUTES="):
                spindown_min = int(line.split("=", 1)[1].strip())
    except Exception:
        pass
    # CPU temp dal health.json se disponibile
    cpu_temp = "N/A"
    try:
        h = json.load(open("/opt/albione-docker/homepage/config/health.json"))
        cpu_temp = h.get("cpu_temp_c", "N/A")
    except Exception:
        pass
    # Ultime 5 righe hd-idle.log
    hd_log = []
    try:
        with open("/var/log/hd-idle.log") as f:
            hd_log = [l.strip() for l in f.readlines()[-5:]]
    except Exception:
        pass
    return {
        "ram_used_mb": ram_used,
        "ram_total_mb": ram_total,
        "ram_avail_mb": ram_avail,
        "load_avg": ", ".join(load_avg),
        "cpu_temp_c": cpu_temp,
        "spindown_minutes": spindown_min,
        "hd_idle_log": hd_log,
    }


def build_status_payload():
    states, stats = get_docker_inspect()
    items = []
    running_containers = 0
    total_containers = 0
    for svc in SERVICES:
        c_list = []
        run_cnt = 0
        for cname in svc["containers"]:
            total_containers += 1
            st = states.get(cname, {"state": "stopped", "status": "Not created"})
            is_run = st["state"] == "running"
            if is_run:
                run_cnt += 1
                running_containers += 1
            c_list.append({
                "name": cname,
                "state": st["state"],
                "status": st["status"],
                "mem": stats.get(cname, {}).get("mem", "0B"),
                "cpu": stats.get(cname, {}).get("cpu", "0%"),
            })
        if run_cnt == len(svc["containers"]):
            agg = "running"
        elif run_cnt > 0:
            agg = "partial"
        else:
            agg = "stopped"
        items.append({
            "id": svc["id"],
            "name": svc["name"],
            "icon": svc["icon"],
            "desc": svc["desc"],
            "port": svc["port"],
            "proto": svc["proto"],
            "state": agg,
            "containers": c_list,
        })
    return {
        "system": get_system_metrics(),
        "summary": {"running": running_containers, "total": total_containers},
        "services": items,
    }


def control_service(svc_id, action):
    if svc_id not in SERVICE_MAP:
        return False, f"Servizio sconosciuto: {svc_id}"
    if action not in ("start", "stop", "restart"):
        return False, f"Azione non consentita: {action}"
    svc = SERVICE_MAP[svc_id]
    base_cmd = ["docker", "compose", "-f", svc["compose"]]
    if action == "start":
        cmd = base_cmd + ["up", "-d"]
    elif action == "stop":
        cmd = base_cmd + ["stop"]
    else:
        cmd = base_cmd + ["restart"]
    if svc["compose_services"]:
        cmd += svc["compose_services"]
    rc, out, err = run_cmd(cmd, timeout=90)
    if rc == 0:
        return True, f"{svc['name']}: azione '{action}' completata."
    return False, err or out or f"Errore codice {rc}"


def control_spindown(action, minutes=None):
    if action == "set":
        if minutes not in (0, 5, 10, 15, 20, 30, 60, 120):
            return False, "Valore minuti non ammesso."
        rc, out, err = run_cmd(["/usr/local/bin/albione-spindown", "set", str(minutes)], timeout=30)
        return (rc == 0), (out.splitlines()[0] if out else err)
    if action == "now":
        rc, out, err = run_cmd(["/usr/local/bin/albione-spindown", "now", "all"], timeout=30)
        return (rc == 0), (out or err)
    return False, "Azione spindown non valida"


HTML_PAGE = r"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ALBIONE Control — Gestione Attiva Docker &amp; Dischi</title>
<style>
:root{--bg:#0b0f1a;--card:#111827;--inner:#0f172a;--border:rgba(96,205,255,.18);--accent:#60cdff;--green:#10b981;--red:#ef4444;--amber:#f59e0b;--purple:#a78bfa;--text:#f1f5f9;--muted:#94a3b8}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Segoe UI',system-ui,sans-serif;background:var(--bg);color:var(--text);padding:1.5rem 1rem 3rem;min-height:100vh}
.wrap{max-width:1180px;margin:0 auto}
.header{background:var(--card);border:1px solid var(--border);border-radius:16px;padding:1.25rem 1.5rem;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:1rem;margin-bottom:1.25rem}
h1{font-size:1.55rem;color:var(--accent)}
.sub{font-size:.84rem;color:var(--muted);margin-top:.2rem}
.metrics{display:flex;flex-wrap:wrap;gap:.65rem}
.m-pill{background:var(--inner);border:1px solid var(--border);border-radius:10px;padding:.45rem .8rem;font-size:.8rem;color:var(--muted)}
.m-pill strong{color:var(--text);font-family:monospace}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));gap:1rem}
.card{background:var(--card);border:1px solid var(--border);border-radius:14px;padding:1.15rem 1.25rem;display:flex;flex-direction:column;gap:.8rem}
.card.running{border-left:4px solid var(--green)}
.card.stopped{border-left:4px solid var(--red);opacity:.88}
.card.partial{border-left:4px solid var(--amber)}
.top{display:flex;justify-content:space-between;align-items:flex-start;gap:.75rem}
.title{font-size:1.08rem;font-weight:700;display:flex;align-items:center;gap:.45rem}
.desc{font-size:.8rem;color:var(--muted);margin-top:.2rem}
.badge{font-size:.7rem;font-weight:700;padding:.22rem .6rem;border-radius:999px;text-transform:uppercase;letter-spacing:.6px;white-space:nowrap}
.badge.running{background:rgba(16,185,129,.16);color:#34d399;border:1px solid rgba(16,185,129,.4)}
.badge.stopped{background:rgba(239,68,68,.15);color:#f87171;border:1px solid rgba(239,68,68,.4)}
.badge.partial{background:rgba(245,158,11,.15);color:#fbbf24;border:1px solid rgba(245,158,11,.4)}
.c-list{background:var(--inner);border-radius:8px;padding:.55rem .7rem;font-family:monospace;font-size:.75rem;display:flex;flex-direction:column;gap:.28rem;color:var(--muted)}
.c-row{display:flex;justify-content:space-between;gap:.5rem}
.c-run{color:#34d399}.c-off{color:#f87171}
.actions{display:flex;flex-wrap:wrap;gap:.45rem;margin-top:auto}
button,.open-link{font-family:inherit;font-size:.78rem;font-weight:600;padding:.45rem .8rem;border-radius:8px;cursor:pointer;border:1px solid transparent;text-decoration:none;display:inline-flex;align-items:center;gap:.3rem;transition:.15s}
button:disabled{opacity:.45;cursor:not-allowed}
.btn-start{background:rgba(16,185,129,.16);border-color:rgba(16,185,129,.45);color:#34d399}
.btn-start:hover:not(:disabled){background:rgba(16,185,129,.28)}
.btn-stop{background:rgba(239,68,68,.16);border-color:rgba(239,68,68,.45);color:#f87171}
.btn-stop:hover:not(:disabled){background:rgba(239,68,68,.28)}
.btn-restart{background:rgba(245,158,11,.15);border-color:rgba(245,158,11,.45);color:#fbbf24}
.btn-restart:hover:not(:disabled){background:rgba(245,158,11,.28)}
.open-link{background:rgba(96,205,255,.12);border-color:rgba(96,205,255,.35);color:var(--accent);margin-left:auto}
.open-link:hover{background:rgba(96,205,255,.24)}
.spindown-box{margin-top:1.25rem;background:var(--card);border:1px solid var(--border);border-radius:14px;padding:1.15rem 1.35rem}
.sp-row{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:.8rem;margin-top:.6rem}
.sp-btn{background:var(--inner);border:1px solid var(--border);color:var(--text)}
.sp-btn.active{background:rgba(96,205,255,.2);border-color:var(--accent);color:var(--accent)}
.log-box{margin-top:.75rem;background:var(--inner);border-radius:8px;padding:.6rem .75rem;font-family:monospace;font-size:.74rem;color:var(--muted);white-space:pre-wrap}
.toast{position:fixed;bottom:1.2rem;right:1.2rem;background:#1e293b;border:1px solid var(--accent);color:var(--text);padding:.65rem 1rem;border-radius:10px;font-size:.82rem;box-shadow:0 10px 25px rgba(0,0,0,.5);display:none;z-index:99}
</style>
</head>
<body>
<div class="wrap">
  <div class="header">
    <div>
      <h1>⚡ ALBIONE Control — Gestione Attiva Docker</h1>
      <div class="sub">Accendi o spegni ogni stack con 1 clic per risparmiare RAM/CPU &bull; <a id="home-back" href="#" style="color:var(--accent)">← Torna a Homepage (:3000)</a></div>
    </div>
    <div class="metrics">
      <div class="m-pill">Container: <strong id="m-cnt">-</strong></div>
      <div class="m-pill">RAM Usata: <strong id="m-ram">-</strong></div>
      <div class="m-pill">RAM Libera: <strong id="m-avail" style="color:#34d399">-</strong></div>
      <div class="m-pill">CPU: <strong id="m-temp">-</strong></div>
      <button class="sp-btn" onclick="refresh()">↻ Aggiorna</button>
    </div>
  </div>

  <div class="grid" id="services-grid">Caricamento stato Docker...</div>

  <div class="spindown-box">
    <div class="title">💿 Regolazione Spindown Dischi Meccanici Esterni (sdb + sdc)</div>
    <div class="sp-row">
      <div style="font-size:.85rem;color:var(--muted)">Timeout attuale: <strong id="sp-val" style="color:var(--accent);font-family:monospace">-</strong> min (SSD <code>sda</code> sempre escluso)</div>
      <div style="display:flex;flex-wrap:wrap;gap:.4rem">
        <button class="sp-btn" data-m="10" onclick="setSpindown(10)">10 min</button>
        <button class="sp-btn" data-m="15" onclick="setSpindown(15)">15 min</button>
        <button class="sp-btn" data-m="20" onclick="setSpindown(20)">20 min</button>
        <button class="sp-btn" data-m="30" onclick="setSpindown(30)">30 min</button>
        <button class="sp-btn" data-m="60" onclick="setSpindown(60)">60 min</button>
        <button class="sp-btn" data-m="0" onclick="setSpindown(0)">OFF</button>
        <button class="btn-restart" onclick="spindownNow()">🌙 Standby Ora</button>
      </div>
    </div>
    <div class="log-box" id="sp-log">Caricamento log hd-idle...</div>
  </div>
</div>
<div class="toast" id="toast"></div>

<script>
const host = window.location.hostname || '100.113.80.34';
document.getElementById('home-back').href = `http://${host}:3000`;

function notify(msg, isErr=false) {
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.style.borderColor = isErr ? '#ef4444' : '#10b981';
  t.style.display = 'block';
  clearTimeout(window._t);
  window._t = setTimeout(() => t.style.display = 'none', 3500);
}

async function refresh() {
  try {
    const res = await fetch('/api/status');
    const data = await res.json();
    const sys = data.system;
    document.getElementById('m-cnt').textContent = `${data.summary.running} / ${data.summary.total}`;
    document.getElementById('m-ram').textContent = `${sys.ram_used_mb} / ${sys.ram_total_mb} MB`;
    document.getElementById('m-avail').textContent = `${sys.ram_avail_mb} MB`;
    document.getElementById('m-temp').textContent = `${sys.cpu_temp_c} °C`;
    document.getElementById('sp-val').textContent = sys.spindown_minutes === 0 ? 'DISABILITATO (0)' : sys.spindown_minutes;
    document.querySelectorAll('.sp-btn[data-m]').forEach(b => b.classList.toggle('active', Number(b.dataset.m) === sys.spindown_minutes));
    document.getElementById('sp-log').textContent = sys.hd_idle_log.length ? sys.hd_idle_log.join('\n') : '(nessun evento registrato)';

    const grid = document.getElementById('services-grid');
    grid.innerHTML = data.services.map(s => {
      const url = `${s.proto}://${host}:${s.port}`;
      const rows = s.containers.map(c => `<div class="c-row"><span class="${c.state==='running'?'c-run':'c-off'}">● ${c.name}</span><span>${c.state==='running' ? c.mem + ' · ' + c.cpu : 'STOPPED'}</span></div>`).join('');
      const isRun = s.state === 'running';
      const isOff = s.state === 'stopped';
      return `<div class="card ${s.state}">
        <div class="top">
          <div><div class="title">${s.icon} ${s.name}</div><div class="desc">${s.desc}</div></div>
          <span class="badge ${s.state}">${s.state}</span>
        </div>
        <div class="c-list">${rows}</div>
        <div class="actions">
          <button class="btn-start" ${isRun?'disabled':''} onclick="svcAction('${s.id}','start',this)">▶ Avvia</button>
          <button class="btn-stop" ${isOff?'disabled':''} onclick="svcAction('${s.id}','stop',this)">■ Spegni</button>
          <button class="btn-restart" ${isOff?'disabled':''} onclick="svcAction('${s.id}','restart',this)">↻ Riavvia</button>
          <a class="open-link" href="${url}" target="_blank">:${s.port} ↗</a>
        </div>
      </div>`;
    }).join('');
  } catch (e) {
    notify('Errore caricamento stato: ' + e.message, true);
  }
}

async function svcAction(id, action, btn) {
  btn.disabled = true;
  notify(`Esecuzione '${action}' su ${id}...`);
  try {
    const res = await fetch('/api/service', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({service: id, action: action})
    });
    const d = await res.json();
    notify(d.message, !d.ok);
  } catch (e) {
    notify('Errore: ' + e.message, true);
  }
  await refresh();
}

async function setSpindown(mins) {
  notify(`Impostazione spindown a ${mins} min...`);
  const res = await fetch('/api/spindown', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({action: 'set', minutes: mins})
  });
  const d = await res.json();
  notify(d.message, !d.ok);
  await refresh();
}

async function spindownNow() {
  notify('Invio standby immediato a sdb e sdc...');
  const res = await fetch('/api/spindown', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({action: 'now'})
  });
  const d = await res.json();
  notify(d.message, !d.ok);
  await refresh();
}

refresh();
setInterval(refresh, 15000);
</script>
</body>
</html>
"""


class ControlHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return  # silenziato per non scrivere continuamente su disco

    def _check_auth(self):
        auth = self.headers.get("Authorization", "")
        if auth.startswith("Basic "):
            try:
                decoded = base64.b64decode(auth[6:]).decode("utf-8")
                u, p = decoded.split(":", 1)
                if u == AUTH_USER and p == AUTH_PASS:
                    return True
            except Exception:
                pass
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="ALBIONE Control Panel"')
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"Autenticazione richiesta (utente: vixco).")
        return False

    def _send_json(self, code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self._check_auth():
            return
        path = urlparse(self.path).path
        if path == "/" or path == "/index.html":
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif path == "/api/status":
            self._send_json(200, build_status_payload())
        else:
            self.send_error(404)

    def do_POST(self):
        if not self._check_auth():
            return
        path = urlparse(self.path).path
        length = int(self.headers.get("Content-Length", "0"))
        try:
            body = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
        except Exception:
            self._send_json(400, {"ok": False, "message": "JSON non valido"})
            return

        if path == "/api/service":
            ok, msg = control_service(body.get("service", ""), body.get("action", ""))
            self._send_json(200 if ok else 400, {"ok": ok, "message": msg})
        elif path == "/api/spindown":
            ok, msg = control_spindown(body.get("action", ""), body.get("minutes"))
            self._send_json(200 if ok else 400, {"ok": ok, "message": msg})
        else:
            self.send_error(404)


if __name__ == "__main__":
    srv = ThreadingHTTPServer(("0.0.0.0", PORT), ControlHandler)
    srv.serve_forever()
