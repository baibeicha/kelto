"""Exercise Consul KV and service discovery on an isolated Compose network."""
import json
import socket
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.request import ProxyHandler, Request, build_opener

CONSUL = "http://consul:8500/v1"
HTTP = build_opener(ProxyHandler({}))


def request(url, payload=None, method=None):
    data = None if payload is None else json.dumps(payload).encode()
    req = Request(url, data=data, method=method,
                  headers={"Content-Type": "application/json"})
    with HTTP.open(req, timeout=3) as response:
        return response.read()


class Probe(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/ready":
            return self.send_error(404)
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ready")


def verify(base, address, port):
    name = "kelto-probe-" + uuid.uuid4().hex
    key = base + "/kv/kelto/smoke/" + name
    config = {"probe": name}
    try:
        if request(key, config, "PUT").strip() != b"true":
            raise RuntimeError("KV write failed")
        if json.loads(request(key + "?raw")) != config:
            raise RuntimeError("KV round trip failed")
        registration = {
            "Name": name, "ID": name, "Address": address, "Port": port,
            "Check": {"HTTP": f"http://{address}:{port}/ready",
                      "Interval": "2s", "Timeout": "1s",
                      "DeregisterCriticalServiceAfter": "1m"},
        }
        try:
            request(base + "/agent/service/register", registration, "PUT")
            deadline = time.monotonic() + 30
            while time.monotonic() < deadline:
                rows = json.loads(request(base + "/health/service/" + name + "?passing=true"))
                for row in rows:
                    service = row["Service"]
                    host, target = service["Address"], service["Port"]
                    if (service["ID"], host, target) != (name, address, port):
                        raise RuntimeError("Unexpected endpoint")
                    if request(f"http://{host}:{target}/ready") != b"ready":
                        raise RuntimeError("Direct call failed")
                    return
                time.sleep(1)
            raise TimeoutError("No passing endpoint within 30 seconds")
        finally:
            request(base + "/agent/service/deregister/" + name, method="PUT")
    finally:
        request(key, method="DELETE")


if __name__ == "__main__":
    with ThreadingHTTPServer(("0.0.0.0", 0), Probe) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            verify(CONSUL, socket.gethostbyname(socket.gethostname()), server.server_port)
        finally:
            server.shutdown()
    print("PASS: KV, registration, health discovery, direct HTTP and cleanup")
