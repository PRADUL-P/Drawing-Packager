import os
import sys
import json
import subprocess
import webbrowser
from http.server import HTTPServer, SimpleHTTPRequestHandler

HOST = "127.0.0.1"
PORT = 8765
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class DemoHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def _send_json(self, code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self):
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        return json.loads(raw.decode("utf-8"))

    def do_GET(self):
        if self.path == "/" or self.path == "":
            self.path = "/database_demo.html"
        return super().do_GET()

    def do_POST(self):
        try:
            data = self._read_json()

            if self.path == "/api/create_info":
                folder = os.path.normpath(data.get("path", "").strip())
                client = data.get("client", "").strip()
                project = data.get("project", "").strip()
                if not folder:
                    return self._send_json(400, {"ok": False, "error": "Folder path is empty."})

                os.makedirs(folder, exist_ok=True)
                info_path = os.path.join(folder, "info.txt")
                with open(info_path, "w", encoding="utf-8") as f:
                    f.write(f"Client: {client}\nProject: {project}\n")
                return self._send_json(200, {"ok": True, "info_path": info_path})

            if self.path == "/api/open_folder":
                folder = os.path.normpath(data.get("path", "").strip())
                if not folder:
                    return self._send_json(400, {"ok": False, "error": "Folder path is empty."})
                os.makedirs(folder, exist_ok=True)
                os.startfile(folder)
                return self._send_json(200, {"ok": True, "opened": folder})

            if self.path == "/api/launch_exe":
                raw_folder = data.get("path", "").strip()
                folder = os.path.normpath(raw_folder) if raw_folder else ""
                custom_exe = data.get("exe_path", "").strip()

                if folder:
                    try:
                        os.makedirs(folder, exist_ok=True)
                    except Exception:
                        pass

                downloads_dir = os.path.join(os.path.expanduser("~"), "Downloads")
                exe_candidates = [
                    os.path.join(BASE_DIR, "LUDARP Drawing Packager.exe"),
                    r"E:\Drawing packer\LUDARP Drawing Packager.exe",
                ]
                if custom_exe:
                    exe_candidates.insert(0, os.path.normpath(custom_exe))
                exe_candidates.extend([
                    os.path.join(BASE_DIR, "LUDARP.Drawing.Packager.exe"),
                    os.path.join(downloads_dir, "LUDARP Drawing Packager.exe"),
                    os.path.join(downloads_dir, "LUDARP.Drawing.Packager.exe"),
                ])
                exe_path = next((p for p in exe_candidates if p and os.path.exists(p)), None)
                py_path = os.path.join(BASE_DIR, "app.py")

                args = [folder] if (folder and os.path.isdir(folder)) else []
                if exe_path:
                    if exe_path.lower().endswith(".py"):
                        subprocess.Popen([sys.executable, exe_path] + args, cwd=os.path.dirname(exe_path))
                    else:
                        subprocess.Popen([exe_path] + args, cwd=os.path.dirname(exe_path))
                    launched = exe_path
                elif os.path.exists(py_path):
                    subprocess.Popen([sys.executable, py_path] + args, cwd=BASE_DIR)
                    launched = py_path
                else:
                    return self._send_json(404, {"ok": False, "error": "LUDARP Drawing Packager.exe or app.py not found."})
                return self._send_json(200, {"ok": True, "launched": launched, "folder": folder})

            return self._send_json(404, {"ok": False, "error": "Unknown endpoint"})
        except Exception as e:
            return self._send_json(500, {"ok": False, "error": str(e)})

    def log_message(self, format, *args):
        pass


def main():
    server = HTTPServer((HOST, PORT), DemoHandler)
    url = f"http://{HOST}:{PORT}/database_demo.html"
    print(f"LUDARP Project Database running at {url}")
    print("Press Ctrl+C to stop.")
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
