# Run inside the slice container. Keycloak through its MASTER admin (not the setup client), and the ledger.
import json, sys, urllib.parse, urllib.request
sys.path[:0] = ["/app"]
from aurora_slice.ledger import check_folder, replay
from aurora_slice.restore import table
KC = "http://keycloak:8080"
form = urllib.parse.urlencode({"grant_type": "password", "client_id": "admin-cli", "username": "admin", "password": sys.argv[1]}).encode()
tok = json.load(urllib.request.urlopen(KC + "/realms/master/protocol/openid-connect/token", form))["access_token"]
def get(p):
    return json.load(urllib.request.urlopen(urllib.request.Request(KC + "/admin/realms/aurora" + p, headers={"Authorization": "Bearer " + tok})))
users = get("/users?max=100")
print("keycloak users:", len(users))
for u in sorted(users, key=lambda u: u["username"]):
    print("  ", u["username"], "id=" + u["id"], "roles=" + str(sorted(r["name"] for r in get("/users/%s/role-mappings/realm" % u["id"]) if r["name"][0].isupper())),
          "groups=" + str(sorted(g["name"] for g in get("/users/%s/groups" % u["id"]))))
print("keycloak groups:", sorted(g["name"] for g in get("/groups")))
bad, top = check_folder("/data/_workspace")
print("workspace ledger: entries=%d problems=%s" % (len(top), bad[:1]))
print("setup record:", json.dumps(table(json.loads(json.dumps(replay(top))), "setup.record"), sort_keys=True))
print("setup finished events:", sum(e["type"] == "admin.action" and e["data"].get("cat") == "setup" for e in top))
