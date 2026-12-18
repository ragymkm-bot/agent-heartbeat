import json, os, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

START = time.time()
STATE_DIR = "/data" if os.path.isdir("/data") else "/tmp"
STATE = os.path.join(STATE_DIR, "heartbeat.json")


def load():
    try:
        with open(STATE) as f:
            return json.load(f)
    except Exception:
        return {"boots": 0, "hits": 0}


def save(d):
    try:
        with open(STATE, "w") as f:
            json.dump(d, f)
    except Exception:
        pass


S = load()
S["boots"] = int(S.get("boots", 0)) + 1
S["hits"] = int(S.get("hits", 0))
save(S)


class H(BaseHTTPRequestHandler):
    def do_GET(self):
        S["hits"] = int(S.get("hits", 0)) + 1
        save(S)
        body = json.dumps({
            "ok": True,
            "service": "agent-heartbeat",
            "boots": S["boots"],
            "hits": S["hits"],
            "uptime_s": round(time.time() - START, 1),
            "pid": os.getpid(),
            "storage": STATE_DIR,
            "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


port = int(os.environ.get("PORT", "8000"))
ThreadingHTTPServer(("0.0.0.0", port), H).serve_forever()
