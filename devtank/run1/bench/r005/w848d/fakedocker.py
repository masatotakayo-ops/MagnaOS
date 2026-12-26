# Stand-in for the Docker socket: cloudd refuses to start without one. Answers [] for lists, 404 otherwise; logs requests.
import socketserver,http.server,sys
class H(http.server.BaseHTTPRequestHandler):
    protocol_version="HTTP/1.1"
    def address_string(self): return "unix"
    def do(self):
        n=int(self.headers.get("content-length") or 0); self.rfile.read(n)
        lst=self.path.split("?")[0].endswith(("/containers/json","/networks"))
        body=b"[]" if lst else b'{"message":"no docker on this bench"}'
        self.send_response(200 if lst else 404); self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
    do_GET=do_POST=do_PUT=do_DELETE=do_HEAD=do
class S(socketserver.ThreadingMixIn,socketserver.UnixStreamServer): daemon_threads=True
S(sys.argv[1],H).serve_forever()
