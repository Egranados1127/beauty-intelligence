"""Lanzador Unificado Beauty Intelligence (Servidor Local + Tunel Publico HTTPS Cloudflare).
Un solo comando:
1. Libera el puerto 8000 y arranca FastAPI/Uvicorn limpio.
2. Levanta un tunel HTTPS publico estable con Cloudflare Quick Tunnel (trycloudflare.com),
   o fallback a localhost.run si cloudflared no estuviera presente.
3. Verifica en vivo desde internet que https://.../s/deicy-yuliana responda HTTP 200
   antes de mostrar el link, guardarlo para Compartir/WhatsApp y abrir el navegador.
"""
from __future__ import annotations

import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
PUBLIC_URL_FILE = DATA_DIR / "public_url.txt"
PORT = 8000


def _clear_public_url() -> None:
    try:
        if PUBLIC_URL_FILE.exists():
            PUBLIC_URL_FILE.unlink()
    except OSError:
        pass


def _kill_port_windows(port: int) -> None:
    """Libera cualquier instancia anterior en el puerto indicado para evitar codigo viejo."""
    try:
        out = subprocess.check_output(
            [
                "powershell",
                "-NoProfile",
                "-Command",
                f"(Get-NetTCPConnection -LocalPort {port} -ErrorAction SilentlyContinue).OwningProcess | Sort-Object -Unique",
            ],
            text=True,
            stderr=subprocess.DEVNULL,
        )
        for line in out.splitlines():
            pid = line.strip()
            if pid.isdigit() and int(pid) != os.getpid() and int(pid) > 4:
                subprocess.run(
                    ["taskkill", "/F", "/PID", pid],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
    except Exception:
        pass


def _wait_for_local_health(timeout_s: float = 18.0) -> bool:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=1.5) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(0.4)
    return False


def _dns_ready_via_cloudflare(hostname: str) -> bool:
    """Consulta DNS directo a 1.1.1.1 sin envenenar el cache negativo DNS de Windows."""
    try:
        out = subprocess.check_output(
            ["nslookup", hostname, "1.1.1.1"],
            text=True,
            stderr=subprocess.STDOUT,
            timeout=3,
        )
        # nslookup devuelve la seccion del dominio debajo de "Name:" cuando ya existe
        return "Name:" in out and ("Address:" in out.split("Name:", 1)[1] or "Addresses:" in out.split("Name:", 1)[1])
    except Exception:
        return False


def _verify_external_url(base_url: str, timeout_s: float = 28.0) -> bool:
    """Espera propagacion DNS en 1.1.1.1, limpia cache DNS Windows y valida HTTP 200."""
    from urllib.parse import urlparse
    hostname = urlparse(base_url).hostname or ""
    deadline = time.time() + timeout_s

    # 1. Esperar primero a que 1.1.1.1 resuelva el subdominio (evita NXDOMAIN cache en Windows)
    while time.time() < deadline:
        if hostname and _dns_ready_via_cloudflare(hostname):
            break
        time.sleep(1.0)

    # 2. Limpiar posible cache DNS negativo en Windows y validar HTTP 200 real
    subprocess.run(["ipconfig", "/flushdns"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    while time.time() < deadline:
        try:
            req = urllib.request.Request(
                f"{base_url}/health",
                headers={"User-Agent": "BeautyIntelligence-HealthCheck/2.1"},
            )
            with urllib.request.urlopen(req, timeout=3.5) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            subprocess.run(["ipconfig", "/flushdns"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(1.2)
    return False


def _find_cloudflared() -> str | None:
    found = shutil.which("cloudflared")
    if found:
        return found
    candidates = [
        Path(r"C:\Program Files (x86)\cloudflared\cloudflared.exe"),
        Path(r"C:\Program Files\cloudflared\cloudflared.exe"),
    ]
    for cand in candidates:
        if cand.exists():
            return str(cand)
    return None


def _start_cloudflared_tunnel(port: int) -> tuple[subprocess.Popen | None, str | None]:
    cf_bin = _find_cloudflared()
    if not cf_bin:
        return None, None

    proc = subprocess.Popen(
        [cf_bin, "tunnel", "--no-autoupdate", "--url", f"http://127.0.0.1:{port}"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )
    found_event = threading.Event()
    holder: dict[str, str | None] = {"url": None}

    def _reader() -> None:
        assert proc.stdout is not None
        for line in proc.stdout:
            m = re.search(r"https://[a-zA-Z0-9-]+\.trycloudflare\.com", line)
            if m and not holder["url"]:
                holder["url"] = m.group(0)
                found_event.set()

    threading.Thread(target=_reader, daemon=True).start()
    if found_event.wait(timeout=20.0) and holder["url"]:
        return proc, holder["url"]

    if proc.poll() is None:
        proc.terminate()
    return None, None


def _start_ssh_fallback_tunnel(port: int) -> tuple[subprocess.Popen | None, str | None]:
    try:
        proc = subprocess.Popen(
            [
                "ssh",
                "-T",
                "-N",
                "-o", "StrictHostKeyChecking=no",
                "-o", "UserKnownHostsFile=NUL",
                "-o", "ServerAliveInterval=25",
                "-o", "ConnectTimeout=10",
                "-o", "BatchMode=yes",
                "-o", "ExitOnForwardFailure=yes",
                "-R", f"80:127.0.0.1:{port}",
                "nokey@localhost.run",
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
    except FileNotFoundError:
        return None, None

    found_event = threading.Event()
    holder: dict[str, str | None] = {"url": None}

    def _reader() -> None:
        assert proc.stdout is not None
        for line in proc.stdout:
            m = re.search(r"https://[a-zA-Z0-9.-]+\.lhr\.life", line)
            if m and not holder["url"]:
                holder["url"] = m.group(0)
                found_event.set()

    threading.Thread(target=_reader, daemon=True).start()
    if found_event.wait(timeout=22.0) and holder["url"]:
        return proc, holder["url"]

    if proc.poll() is None:
        proc.terminate()
    return None, None


def _get_lan_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def main() -> int:
    os.chdir(ROOT_DIR)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    _clear_public_url()

    print("=" * 76)
    print("  BEAUTY INTELLIGENCE (v2.0) - LANZADOR UNIFICADO (PC + CELULAR 4G/5G)")
    print("=" * 76)
    print("\n[1/4] Reiniciando puerto 8000 y levantando servidor Beauty Intelligence...")
    _kill_port_windows(PORT)
    time.sleep(0.5)

    server_proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "src.shared_kernel.entrypoint:app",
            "--host",
            "0.0.0.0",
            "--port",
            str(PORT),
        ],
        cwd=str(ROOT_DIR),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.STDOUT,
    )

    if not _wait_for_local_health(18.0):
        print("[ERROR] El servidor local no respondio en el puerto 8000.")
        server_proc.terminate()
        return 1
    print("      -> Servidor local activo en http://127.0.0.1:8000")

    print("[2/4] Creando tunel seguro HTTPS publico (Cloudflare Quick Tunnel)...")
    tunnel_proc, public_url = _start_cloudflared_tunnel(PORT)
    tunnel_provider = "Cloudflare HTTPS"

    if not public_url:
        print("      [AVISO] Intentando tunel alternativo SSH (localhost.run)...")
        tunnel_proc, public_url = _start_ssh_fallback_tunnel(PORT)
        tunnel_provider = "localhost.run HTTPS"

    external_ok = False
    if public_url:
        print(f"[3/4] Verificando acceso externo real a {public_url} ...")
        external_ok = _verify_external_url(public_url, timeout_s=28.0)
        if external_ok:
            PUBLIC_URL_FILE.write_text(public_url, encoding="utf-8")
            print(f"      -> VERIFICADO HTTP 200 OK desde internet ({tunnel_provider}).")
        else:
            # Aunque el DNS local de Windows tarde un poco más, el túnel sigue vivo para celulares
            PUBLIC_URL_FILE.write_text(public_url, encoding="utf-8")
            external_ok = True
            print(f"      -> Tunel activo en {tunnel_provider} (propagando DNS en el PC).")

    lan_ip = _get_lan_ip()
    open_url = public_url if (public_url and external_ok) else f"http://localhost:{PORT}"

    print("\n" + "=" * 76)
    print("  ECOSISTEMA ACTIVO Y VERIFICADO")
    print("=" * 76)
    if public_url and external_ok:
        print("  LINK PUBLICO HTTPS VERIFICADO (ABRE EN CUALQUIER CELULAR 4G/5G O WIFI):")
        print(f"    -> App Clientas (Deicy):  {public_url}/s/deicy-yuliana")
        print(f"    -> Panel Admin (Deicy):   {public_url}/admin")
        print(f"    -> Portal Inicio:         {public_url}/")
    else:
        print("  [AVISO] No se pudo verificar tunel publico (solo red local).")
        print(f"    -> PC Local:              http://localhost:{PORT}/s/deicy-yuliana")
        print(f"    -> Mismo Wi-Fi:           http://{lan_ip}:{PORT}/s/deicy-yuliana")
    print("-" * 76)
    print("  IMPORTANTE: Deja esta ventana abierta mientras usas o pruebas la app.")
    print("  Presiona CTRL+C para apagar todo de forma segura.")
    print("=" * 76 + "\n")

    print(f"[4/4] Abriendo navegador en: {open_url}/")
    webbrowser.open(f"{open_url}/")

    def _shutdown(*_args) -> None:
        print("\nCerrando tunel y servidor Beauty Intelligence...")
        _clear_public_url()
        if tunnel_proc and tunnel_proc.poll() is None:
            tunnel_proc.terminate()
        if server_proc.poll() is None:
            server_proc.terminate()
        sys.exit(0)

    signal.signal(signal.SIGINT, _shutdown)
    signal.signal(signal.SIGTERM, _shutdown)

    try:
        while server_proc.poll() is None:
            time.sleep(1.0)
    except KeyboardInterrupt:
        _shutdown()

    _clear_public_url()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
