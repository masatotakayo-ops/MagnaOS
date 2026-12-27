import re
def res(path, repl):
    s = open(path).read()
    pat = re.compile(r'^<<<<<<< .*?\n(.*?)^=======\n(.*?)^>>>>>>> [^\n]*\n', re.M | re.S)
    it = iter(repl)
    s = pat.sub(lambda m: next(it)(m[1], m[2]), s)
    open(path, "w").write(s)
res("deploy/staging/slice_service.py", [
  lambda a, b: "from aurora_slice import answer, board, brand, core, desktops, first_run, meeting, mocks, model, server, settings_api, team, verify, web, workspace\nimport keycloak, keycloak_setup\n",
  lambda a, b: a + b])
res("aurora_slice/server.py", [
  lambda a, b: '    live = (open(os.path.join(HERE, "bridge.js"), "rb").read() + b"\\n"\n            + open(os.path.join(HERE, "team.js"), "rb").read()) if bridge else b""\n    return brand.brand(head + b"\\n" + live + mark + tail)\n'])
