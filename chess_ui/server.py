import http.server
import json
import os
import subprocess
import sys
import threading
import webbrowser

PORT = 8765
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SF_PATH = os.path.join(BASE_DIR, "..", "stockfish-windows-x86-64-avx2.exe")

class StockfishEngine:
    def __init__(self, path):
        self.lock = threading.Lock()
        if not os.path.exists(path):
            raise FileNotFoundError(f"Stockfish not found at {path}")
        self.proc = subprocess.Popen(
            [path],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            bufsize=1
        )
        self._send("uci")
        self._wait("uciok")
        self._send("isready")
        self._wait("readyok")
        print("✅ Stockfish 17.1 AVX2 Engine initialized successfully!")

    def _send(self, cmd):
        self.proc.stdin.write(cmd + "\n")
        self.proc.stdin.flush()

    def _wait(self, token):
        while True:
            line = self.proc.stdout.readline()
            if not line:
                break
            if token in line:
                return line.strip()

    def get_best_move(self, fen, depth=15):
        with self.lock:
            self._send(f"position fen {fen}")
            self._send(f"go depth {depth}")
            cp = None
            mate = None
            pv = ""
            nodes = None
            nps = None
            while True:
                line = self.proc.stdout.readline()
                if not line:
                    break
                line = line.strip()
                if line.startswith("info"):
                    parts = line.split()
                    if "score" in parts:
                        s_idx = parts.index("score")
                        if parts[s_idx + 1] == "cp":
                            try:
                                cp = int(parts[s_idx + 2])
                            except (ValueError, IndexError):
                                pass
                        elif parts[s_idx + 1] == "mate":
                            try:
                                mate = int(parts[s_idx + 2])
                            except (ValueError, IndexError):
                                pass
                    if "pv" in parts:
                        pv_idx = parts.index("pv")
                        pv = " ".join(parts[pv_idx + 1:])
                    if "nodes" in parts:
                        try:
                            nodes = int(parts[parts.index("nodes") + 1])
                        except (ValueError, IndexError):
                            pass
                    if "nps" in parts:
                        try:
                            nps = int(parts[parts.index("nps") + 1])
                        except (ValueError, IndexError):
                            pass
                if line.startswith("bestmove"):
                    parts = line.split()
                    move = parts[1] if len(parts) > 1 else "(none)"
                    return {
                        "move": move,
                        "cp": cp,
                        "mate": mate,
                        "pv": pv,
                        "nodes": nodes,
                        "nps": nps
                    }

try:
    engine = StockfishEngine(SF_PATH)
except Exception as e:
    print(f"❌ Error starting Stockfish: {e}")
    sys.exit(1)

class ChessRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        if self.path == "/api/status":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            resp = {
                "status": "ok",
                "engine": "Stockfish 17.1 AVX2",
                "active": True
            }
            self.wfile.write(json.dumps(resp).encode("utf-8"))
            return
        super().do_GET()

    def do_POST(self):
        if self.path == "/move" or self.path == "/api/move":
            try:
                content_len = int(self.headers.get("Content-Length", 0))
                body = self.rfile.read(content_len)
                data = json.loads(body.decode("utf-8"))
                fen = data.get("fen", "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1")
                depth = int(data.get("depth", 15))

                res = engine.get_best_move(fen, depth=depth)
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps(res).encode("utf-8"))
            except Exception as e:
                self.send_response(500)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode("utf-8"))
            return
        self.send_response(404)
        self.end_headers()

    def log_message(self, format, *args):
        # Clean logging
        msg = format % args
        if "POST /move" in msg or "api/status" in msg:
            return
        sys.stderr.write(f"[{self.log_date_time_string()}] {msg}\n")

def run():
    server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), ChessRequestHandler)
    url = f"http://localhost:{PORT}"
    print(f"\n=======================================================")
    print(f"♟  Stockfish 17.1 Web Interface is Running!")
    print(f"👉 Local URL: {url}")
    print(f"=======================================================\n")
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping server...")
        if engine and engine.proc:
            engine.proc.terminate()
        server.server_close()

if __name__ == "__main__":
    run()
