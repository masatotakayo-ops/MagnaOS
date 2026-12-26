p=open('build.py').read()
new='''check('covered proofs')
# c001 round 4: desktop agent row, tool lists read from source and Freefall MCP run with a mock client
R['deskagent']['status']='partial'
R['deskagent']['comp']='Freefall (MCP, brain to client envelope) + Skyfall (MCP) + AURORA device bridge'
R['deskagent'][head[3]]='Freefall MCP, 9 tools: observe, run_task, task_status, tasks, act, point, decide, stop, set_mode. Skyfall MCP over stdio, 9 tools: look, click, type, press, scroll, drag, open, screenshot, stop'
R['deskagent']['note']=('Run here: a Freefall MCP act call reached a mock desktop client through the brain (dry run). Skyfall has a callable MCP interface (source only, not run here: needs macOS on Apple silicon), correcting the earlier row. '
 'Missing, AURORA service: a device bridge on each computer, because Skyfall takes calls only from the same user over a Unix socket; one brain per person with authentication in front, because a hand-started brain accepts a client with no credential and refuses MCP when two connect; '
 'and a check that the client is connected, because with none the MCP server silently opens a session on the brain host.')
R['deskagent']['ev']=''
addref('deskagent','toolcheck.txt','spike.txt','skyfall/swift/Sources/SkyfallSession/AgentRelay.swift:160','skyfall/swift/Sources/SkyfallSession/AgentLink.swift:217',
 'freefall/src/freefall/mcp/__init__.py:146','freefall/src/freefall/mcp/__init__.py:119','freefall/src/freefall/server/__init__.py:148','freefall/src/freefall/server/__init__.py:206','freefall/protocol/freefall-protocol.v1.json:68')
check('c001 desktop agent')'''
a=p.index("check('covered proofs')"); p=p[:a]+new+p[a+len("check('covered proofs')"):]
p=p.replace("| Freefall protocol test | {da} | sh proofs.sh |","| Freefall protocol test | {da} | sh proofs.sh |\n| Freefall MCP tools against its own brain and a mock client (c001) | act reaches the client; two clients refused; no client means a session on the brain host | spike.py, saved spike.txt |")
p=p.replace('(round 3, merged)','(round 4)')
open('build.py','w').write(p)
