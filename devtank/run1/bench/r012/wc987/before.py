"""The unrepaired E0064 server, same calls with no token. Run from a folder holding its packages."""
import http.client, json, threading
from aurora_slice.server import make
s = make(0, mockup="mockup.html")
threading.Thread(target=s.serve_forever, daemon=True).start()
def call(method, path, body=None):
    c = http.client.HTTPConnection("127.0.0.1", s.server_port, timeout=10)
    c.request(method, path, body and json.dumps(body), {"Content-Type": "application/json"})
    r = c.getresponse(); return r.status, r.read()
print("POST /ask no token", call("POST", "/ask", {"text": "x"})[0], "job", s.app.bridge and s.app.bridge.job.id)
status, body = call("GET", "/state")
item = json.loads(body)["open"][0]
print("GET /state no token", status, len(body), "bytes")
print("POST /decide no token", call("POST", "/decide", {"id": item, "decision": "approve"})[0], "sent", len(s.app.worker.outbox))
s.shutdown()
