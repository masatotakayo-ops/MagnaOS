# which cloned-HEAD routes cited by each matrix row exist in the published release (from out/census.tsv)
import re,csv,sys
cen={}
for r in csv.DictReader(open(sys.argv[2]),delimiter="\t"): cen["AgentVerse-OS/"+r["source"]]=(r["path"],r["release"])
cols=None
print("id\tstatus\tcited_routes\tin_release\tabsent\tabsent_paths")
for l in open(sys.argv[1]):
    c=[x.strip() for x in l.split("|")]
    if len(c)<8 or c[2] not in("covered","partial","missing"): continue
    hit=sorted({m for m in re.findall(r"AgentVerse-OS/(?:cloudd/src/api|agents/src/main)\.rs:\d+",l) if m in cen})
    if not hit: continue
    ab=[cen[h][0] for h in hit if cen[h][1]=="absent"]
    print(c[1],c[2],len(hit),len(hit)-len(ab),len(ab)," ".join(ab),sep="\t")
