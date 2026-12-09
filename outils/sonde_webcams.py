import re, urllib.request, json, os
UA={"User-Agent":"alerte-mer-de-nuages (usage personnel)"}
B="https://skol-webcams-archives.s3.fr-par.scw.cloud/"
def get(u):
    with urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40) as r: return r.read().decode("utf-8","replace")
res={}
for pre in ["archives/sancy","archives/superbesse","archives/besse"]:
    t=get(f"{B}?list-type=2&prefix={pre}&delimiter=/&max-keys=1000"); res[pre]=re.findall(r"<Prefix>([^<]+)</Prefix>",t)
h=get("https://app.webcam-hd.com/sancy/superbesse-haut"); res["page"]=sorted(set(re.findall(r"panorama/([a-z0-9_\-]+)/",h)))
for p in [x for v in res.values() for x in v if "besse" in x.lower() and x.startswith("archives/")][:3]:
    for mois in ["2025/10","2025/12","2024/12","2023/12","2022/12"]:
        t=get(f"{B}?list-type=2&prefix={p}small/{mois}/&max-keys=5"); res[f"{p}small/{mois}"]=re.findall(r"<Key>([^<]+)</Key>",t)[:2]
os.makedirs("sonde",exist_ok=True); json.dump(res,open("sonde/besse.json","w"),indent=1)
