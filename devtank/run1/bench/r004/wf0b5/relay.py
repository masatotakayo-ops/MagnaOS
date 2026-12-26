# Device Bridge spike. Real Freefall brain on a non-loopback address ("the server"), a 15-line TCP relay on 127.0.0.1
# ("the person's device"), and a real session.create through it. Model provider is Freefall's offline fake.
import asyncio,json,os,socket,subprocess,sys,time
from websockets.asyncio.client import connect
IP=sys.argv[1]
def free(h):
    s=socket.socket(); s.bind((h,0)); p=s.getsockname()[1]; s.close(); return p
async def pipe(r,w):
    try:
        while b:=await r.read(65536): w.write(b); await w.drain()
    finally: w.close()
async def main():
    bp,rp=free(IP),free('127.0.0.1')
    brain=subprocess.Popen([sys.executable,'-B','-m','freefall','serve','--host',IP,'--port',str(bp),'--provider','fake:demo'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    try:
        for _ in range(100):
            try: socket.create_connection((IP,bp),0.2).close(); break
            except OSError: time.sleep(0.2)
        async def handle(cr,cw):
            sr,sw=await asyncio.open_connection(IP,bp)
            await asyncio.gather(pipe(cr,sw),pipe(sr,cw),return_exceptions=True)
        relay=await asyncio.start_server(handle,'127.0.0.1',rp)
        url=f'ws://127.0.0.1:{rp}/v1/session'
        print('server brain',f'ws://{IP}:{bp}/v1/session'); print('device url  ',url)
        async with connect(url) as ws:
            await ws.send(json.dumps({'type':'session.create','data':{'modes':['dry-run'],'mode':'dry-run','displays':[]}}))
            m=json.loads(await asyncio.wait_for(ws.recv(),10))
        print('reply through relay:',m['type'],'(no owner proof, no password, no TLS was asked)')
        relay.close()
        return bp,rp
    finally:
        brain.terminate(); brain.wait(10)
bp,rp=asyncio.run(main())
subprocess.run([sys.executable,'-B','loopback.py',f'ws://{IP}:{bp}/v1/session',f'ws://127.0.0.1:{rp}/v1/session',f'wss://brain.example.com/v1/session'],check=True)
