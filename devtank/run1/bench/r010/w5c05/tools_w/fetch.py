#!/usr/bin/env python3
"""Snapshot of each candidate (size capped at 30 MB, nothing is executed). python3 -I fetch.py OUTDIR"""
import sys, io, tarfile, pathlib, subprocess, json, hashlib
REPOS = """ZerosAndOnesLLC/rIDM zexahq/better-auth-starter suitenumerique/docs nyblnet/bento NVIDIA/Nomos aashish254/agentvault
bergercookie/syncall DouglasdeMoura/chroncal LikhithSP/MacOS-Web-Simulator shamisen-dev/gemini-mcp-hub wyattjoh/claude-code-notification
Laplace-bit/dsh-bell-notify reg-viz/reg-cli Visual-Regression-Tracker/Visual-Regression-Tracker fazlerocks/jevmail
Rajat25022005/Intelligent-Mail-Assistant microsoft/teams-sdk screenappai/meeting-bot jamesstringer90/appsandbox
alfredfrancis/ai-chatbot-framework fdaneluzzi/voice-assist-improver sandraschi/resonite-mcp championkazekagemold/wallpaper-engine-free
isshiki-works/wallpaper-engine-baker thomaspoignant/go-feature-flag Ryware/nona-config SimplerDevelopment/SimplerDevelopment Simbaorz/zhizhi""".split()
out = pathlib.Path(sys.argv[1])
for r in REPOS:
    d = out / r.replace("/", "__")
    if d.exists(): continue
    p = subprocess.run("curl -sS -f -m 60 https://codeload.github.com/%s/tar.gz/HEAD | head -c 31457281" % r, shell=True, capture_output=True)
    b = p.stdout
    if len(b) > 31457280 or not b:
        print(r, "TOO LARGE or failed", len(b), p.stderr[:100]); continue
    d.mkdir(parents=True)
    with tarfile.open(fileobj=io.BytesIO(b), mode="r:gz") as t:
        commit = t.pax_headers.get("comment", "?")
        t.extractall(d, members=[m for m in t.getmembers() if m.isfile()], filter="data")
    (d / "COMMIT").write_text(commit + "\n")
    print(r, commit, len(b))
