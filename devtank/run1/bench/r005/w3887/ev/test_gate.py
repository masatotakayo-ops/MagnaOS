import licence_gate as g
def v(lic, mode, dist=False, mod=False):
    return g.judge(dict(licence=lic, mode=mode, distributed=dist, modified=mod))[1]
cases = [                                   # planted cases that separate the designs
 (v('AGPL-3.0','linked'),'BLOCK'), (v('AGPL-3.0','service'),'OK'),
 (v('AGPL-3.0','service',mod=True),'DUTY'), (v('AGPL-3.0','service',dist=True),'DUTY'),
 (v('GPL-3.0','linked',True),'BLOCK'), (v('MPL-2.0','linked',True,True),'DUTY'),
 (v('EPL-2.0 OR GPL-3.0','linked',True),'DUTY'), (v('MIT AND GPL-2.0','linked'),'BLOCK'),
 (v('LicenseRef-SustainableUse','host'),'OK'), (v('LicenseRef-SustainableUse','service',True),'BLOCK'),
 (v('','host'),'BLOCK'), (v('NOASSERTION','service'),'BLOCK'),
 (v('Apache-2.0 AND LicenseRef-LiveKit-Model','linked',True),'DUTY'),
]
bad=[(i,got,want) for i,(got,want) in enumerate(cases) if got!=want]
print(f"{len(cases)-len(bad)}/{len(cases)} pass", bad); raise SystemExit(bool(bad))
