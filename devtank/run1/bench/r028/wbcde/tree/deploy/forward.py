"""forward.py <ip> <command>: 127.0.0.1 -> the slice (the stack publishes no host port), then the command with BASE."""
import os, socket, subprocess, sys, threading
s = socket.create_server(("127.0.0.1", 0))
def pipe(a, b):
    try:
        while data := a.recv(65536):
            b.sendall(data)
    except OSError:
        pass
    finally:
        b.close()
def serve():
    while True:
        a = s.accept()[0]
        b = socket.create_connection((sys.argv[1], 8765))
        threading.Thread(target=pipe, args=(a, b), daemon=True).start()
        threading.Thread(target=pipe, args=(b, a), daemon=True).start()
threading.Thread(target=serve, daemon=True).start()
sys.exit(subprocess.run(sys.argv[2:], env=dict(os.environ, BASE="http://127.0.0.1:%d" % s.getsockname()[1])).returncode)
