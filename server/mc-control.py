#!/usr/bin/env python3
"""mc-control: status and switch API for the Minecraft servers on mining-rack (for Home Assistant).

  GET  /api/status   which server runs, players, uptime, memory; no auth (LAN/tailnet only)
  POST /api/switch   {"server": "<slug>"} with "Authorization: Bearer <token>"
                     -> 202 switching; 200 with result "already running" or "refused"
                        (players online, still starting, switch busy) and a message;
                        400 unknown server, 401 bad token. Refusals are 200 so Home
                        Assistant's rest_command keeps the message.

Switching runs `mc-swap <slug>` as a transient user unit (mc-swap-job), so the owner rule
(never stop a server with players online) and the "last active" memory live in one place.
Token: ~/.config/mc-control/token (created on first start, mode 600).
Runs as user unit mc-control.service, port 8098. Stdlib only.
"""
import hmac, json, os, re, secrets, subprocess, threading, time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("MC_CONTROL_PORT", "8098"))
HOME = os.path.expanduser("~")
MC_SWAP = os.path.join(HOME, ".local/bin/mc-swap")
ACTIVE_FILE = os.path.join(HOME, ".local/state/mc-swap/active")
TOKEN_FILE = os.path.join(HOME, ".config/mc-control/token")
WORLD_ENV = os.path.join(HOME, "Podman/mc-worlds/current.env")
SERVERS = {
    "brass-line": {"name": "The Brass Line", "game": "Forge 1.20.1 · Create survival", "icon": "mdi:train"},
    "brass-workshop": {"name": "The Brass Workshop", "game": "Forge 1.20.1 · Create creative", "icon": "mdi:hammer-wrench"},
    "cobblemon": {"name": "Cobble Crew", "game": "Fabric 1.21.1 · Cobblemon", "icon": "mdi:pokeball"},
    "cobbleverse": {"name": "Cobbleverse Crew", "game": "Fabric 1.21.1 · COBBLEVERSE creative", "icon": "mdi:pokemon-go"},
}
CACHE_SECONDS = 10
_cache = {"at": 0.0, "data": None}
_lock = threading.Lock()


def run(*cmd, timeout=15):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, p.stdout.strip()
    except (subprocess.TimeoutExpired, OSError):
        return -1, ""


def unit_state(slug):
    return run("systemctl", "--user", "is-active", f"minecraft-{slug}.service")[1] or "unknown"


def players(slug):
    """(online, max, [names]) or None when RCON doesn't answer yet (server still starting)."""
    code, out = run("podman", "exec", f"minecraft-{slug}", "rcon-cli", "list")
    m = re.search(r"There are (\d+) of a max of (\d+) players online:?(.*)", re.sub(r"\x1b\[[0-9;]*m|§.", "", out))
    if code != 0 or not m:
        return None
    names = [n.strip() for n in m.group(3).split(",") if n.strip()]
    return int(m.group(1)), int(m.group(2)), names


def container_info(slug):
    info = {}
    code, out = run("podman", "inspect", "-f", "{{.State.StartedAt}}", f"minecraft-{slug}")
    if code == 0 and out:
        m = re.match(r"(\d{4}-\d\d-\d\d) (\d\d:\d\d:\d\d)(\.\d+)? ([+-]\d{4})", out)
        if m:
            ts = datetime.strptime(f"{m.group(1)} {m.group(2)} {m.group(4)}", "%Y-%m-%d %H:%M:%S %z")
            info["started_at"] = ts.astimezone(timezone.utc).isoformat()
    code, out = run("podman", "stats", "--no-stream", "--format", "json", f"minecraft-{slug}")
    if code == 0 and out:
        try:
            s = json.loads(out)[0]
            mem = s.get("mem_usage") or s.get("MemUsage", "")
            num = re.match(r"([\d.]+)\s*([kMG]i?B|B)", str(mem))
            if num:
                f = {"B": 1 / 2**20, "kB": 1 / 1024, "KiB": 1 / 1024, "MB": 1, "MiB": 1, "GB": 1024, "GiB": 1024}.get(num.group(2), 1)
                info["memory_mb"] = round(float(num.group(1)) * f)
            cpu = str(s.get("cpu_percent") or s.get("CPU", "")).rstrip("%")
            info["cpu_percent"] = round(float(cpu), 1) if cpu else None
        except (ValueError, IndexError, KeyError):
            pass
    return info


def world(slug):
    if slug == "brass-line":
        try:
            env = dict(l.strip().split("=", 1) for l in open(WORLD_ENV) if "=" in l)
            return env.get("LEVEL")
        except OSError:
            return None
    return {"brass-workshop": "TheCreative", "cobblemon": "world", "cobbleverse": "world"}.get(slug)


def last_active():
    try:
        slug, when = open(ACTIVE_FILE).read().split()[:2]
        return slug, when
    except (OSError, ValueError):
        return "cobblemon", None


def switching():
    return run("systemctl", "--user", "is-active", "mc-swap-job.service")[1] in ("active", "activating")


def status():
    with _lock:
        if _cache["data"] and time.time() - _cache["at"] < CACHE_SECONDS:
            return _cache["data"]
        servers, active = [], None
        for slug, meta in SERVERS.items():
            state = unit_state(slug)
            servers.append({"slug": slug, **meta, "state": state})
            if state in ("active", "activating", "deactivating") and active is None:
                active = slug
        last, last_when = last_active()
        data = {"generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "active": active, "active_name": SERVERS[active]["name"] if active else None,
                "game": SERVERS[active]["game"] if active else None,
                "icon": SERVERS[active]["icon"] if active else "mdi:minecraft",
                "world": world(active) if active else None,
                "ready": False, "players_online": None, "players_max": None, "players": [],
                "started_at": None, "memory_mb": None, "cpu_percent": None,
                "last_active": last, "last_switch": last_when, "switching": switching(),
                "servers": servers}
        if active:
            p = players(active)
            if p:
                data.update(ready=True, players_online=p[0], players_max=p[1], players=p[2])
            data.update(container_info(active))
        _cache.update(at=time.time(), data=data)
        return data


def token():
    os.makedirs(os.path.dirname(TOKEN_FILE), exist_ok=True)
    if not os.path.exists(TOKEN_FILE):
        fd = os.open(TOKEN_FILE, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        os.write(fd, (secrets.token_urlsafe(32) + "\n").encode())
        os.close(fd)
    return open(TOKEN_FILE).read().strip()


TOKEN = token()


class Handler(BaseHTTPRequestHandler):
    server_version = "mc-control/1"

    def send(self, code, body):
        raw = json.dumps(body, indent=1).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path.rstrip("/") in ("/api/status", ""):
            return self.send(200, status())
        if self.path == "/health":
            return self.send(200, {"ok": True})
        self.send(404, {"error": "not found"})

    def do_POST(self):
        if self.path.rstrip("/") != "/api/switch":
            return self.send(404, {"error": "not found"})
        auth = self.headers.get("Authorization", "")
        if not hmac.compare_digest(auth.encode(), f"Bearer {TOKEN}".encode()):
            return self.send(401, {"error": "bad token"})
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0)) or 0) or b"{}")
        except ValueError:
            return self.send(400, {"error": "body must be JSON"})
        target = str(body.get("server", ""))
        if target not in SERVERS:
            return self.send(400, {"error": f"unknown server '{target}'", "servers": list(SERVERS)})
        if switching():
            return self.send(200, {"result": "refused", "error": "a switch is already running", "message": "A switch is already running. Wait a minute."})
        _cache["data"] = None
        cur = status()
        if cur["active"] == target:
            return self.send(200, {"result": "already running", "message": f"{SERVERS[target]['name']} is already running."})
        if cur["active"]:
            p = players(cur["active"])
            if p is None:
                return self.send(200, {"result": "refused", "error": "player count unknown", "message": f"{cur['active_name']} is still starting (no RCON yet). Try again in a minute."})
            if p[0] > 0:
                return self.send(200, {"result": "refused", "error": "players online", "players": p[2],
                                       "message": f"{cur['active_name']} has {p[0]} player(s) online ({', '.join(p[2])}). Not switching."})
        code, out = run("systemd-run", "--user", "--collect", "--quiet", "--unit=mc-swap-job", MC_SWAP, target)
        if code != 0:
            return self.send(500, {"error": "could not start mc-swap", "output": out})
        _cache["data"] = None
        self.send(202, {"result": "switching", "message": f"Switching to {SERVERS[target]['name']}. It takes 1-2 minutes to be joinable."})

    def log_message(self, fmt, *args):
        if not self.path.startswith("/api/status"):
            super().log_message(fmt, *args)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
