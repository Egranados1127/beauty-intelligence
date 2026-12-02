"""Servidor Web Ligero para Portal PWA en Puerto 3000.
Fuente Única de Verdad: SPEC.md (TASK-36, TASK-48).
"""
import http.server
import socketserver
import os
import sys
from pathlib import Path

PORT = int(os.getenv("WEB_PORT", "3000"))
WEB_DIR = Path(__file__).resolve().parent / "public"

class CustomHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB_DIR), **kwargs)

    def end_headers(self):
        # Deshabilitar caché agresivo para desarrollo y permitir Wasm
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        super().end_headers()

def main():
    if not WEB_DIR.exists():
        print(f"[ERROR] No se encontro el directorio publico en {WEB_DIR}")
        sys.exit(1)
        
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("", PORT), CustomHandler) as httpd:
        print(f"===============================================================================")
        print(f" [PORTAL WEB / PWA INICIADO EXITOSAMENTE]")
        print(f" URL Local: http://localhost:{PORT}")
        print(f" Directorio: {WEB_DIR}")
        print(f"===============================================================================")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nDeteniendo servidor web de forma segura...")
            httpd.server_close()

if __name__ == "__main__":
    main()
