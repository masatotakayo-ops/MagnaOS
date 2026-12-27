# The unchanged base server on the Mock realm (no Docker): ask, approve nothing, watch what the page says about J1.
import sys,json,threading,time,subprocess,os
sys.path.insert(0,sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../r022/we0c1/master'))
from aurora_slice.server import make
from aurora_slice.core import load_story
s=load_story(); import tempfile
srv=make(0,s,tempfile.mkdtemp()); threading.Thread(target=srv.serve_forever,daemon=True).start()
url='http://127.0.0.1:%d'%srv.server_port
print(subprocess.run(['node',os.path.join(os.path.dirname(os.path.abspath(__file__)),'drift.js'),url,srv.realm.token(s['person']['id'],now=time.time()),s['request']],capture_output=True,text=True,timeout=250).stdout)
print('server job states at the end:',{j:o.state for j,o in srv.app.jobs.items()},'open decisions:',list(srv.app.board.decide))
srv.shutdown()
