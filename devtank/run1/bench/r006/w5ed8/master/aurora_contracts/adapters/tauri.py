from urllib.parse import urlsplit
from .. import need


def may_load(url, server_host):
    """The shell loads the company server over TLS and nothing else."""
    u = urlsplit(url)
    need(u.scheme == "https" and u.hostname == server_host, "origin refused")
    return url
