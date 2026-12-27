"""The one way AURORA asks a model. One setting names the address (AURORA_MODEL_URL): the stand-in
here, Ollama on the Mac, the AgentVerse model gate on the server. A cloud address takes only open and
internal data, and nothing while air-gapped."""
import json, os, urllib.request
from aurora_contracts import permissions as perm

def chosen():
    """The workspace's model choice, empty for the deployment default. The service points this at the holder."""
    return ""

class Model:
    def __init__(self, url=None, name=None, cloud=False, airgapped=lambda: False, ledger=None):
        self.url = (url or os.environ.get("AURORA_MODEL_URL", "")).rstrip("/")
        self.name = name or chosen() or os.environ.get("AURORA_MODEL") or "stand-in"
        self.cloud, self.airgapped, self.ledger = cloud, airgapped, ledger

    def generate(self, p, desktop, prompt, data_class="internal"):
        return self.reply(p, desktop, prompt, data_class)["response"]

    def reply(self, p, desktop, prompt, data_class="internal"):
        """The model service's whole report, so a caller can see whether it says it is done."""
        perm.check(p, "read", desktop, data_class=data_class)
        if not self.url:
            raise perm.Refused("no model address is set")
        if self.cloud and self.airgapped():
            raise perm.Refused("air-gapped: the cloud model is off")
        if self.cloud and perm.rank(data_class) > perm.CLASSES.index("internal"):
            raise perm.Refused("classified data does not go to a cloud model")
        if self.ledger:
            self.ledger.emit("admin.action", p.id, desktop, data={"cat": "model", "act": "asked", "obj": self.name})
        body = json.dumps({"model": self.name, "prompt": prompt, "stream": False}).encode()
        with urllib.request.urlopen(urllib.request.Request(self.url + "/api/generate", body,
                                    {"Content-Type": "application/json"}), timeout=120) as r:
            return json.load(r)
