"""One adapter interface per adopted component."""
import importlib
NAMES = ("agentverse", "noca", "openshell", "freefall", "skyfall", "hover", "buzz", "livekit", "keycloak", "tauri")

def load(name):
    return importlib.import_module("." + name, __name__).Adapter
