"""Enregistre les réponses d'une issue « Validation webcams » dans etiquetage/etiquettes.csv."""
import csv, os, re, sys
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(RACINE, "etiquetage", "etiquettes.csv")
corps = os.environ.get("CORPS", "")
reponses = {}
for d, cam, mom, cl in re.findall(r"(\d{4}-\d{2}-\d{2});(pdd|montdore|superbesse);(lever|matinee);([MPNDIX])", corps):
    reponses[(d, cam, mom)] = cl
lignes = list(csv.DictReader(open(F, encoding="utf-8"))) if os.path.exists(F) else []
modifiees = 0
for r in lignes:
    k = (r["date"], r["camera"], r["moment"])
    if reponses.get(k) == "X" and r["classe"] in ("N", "D"):
        reponses[k] = r["classe"]   # « pas de mer de nuages » : on garde nuage / dégagé déjà proposé
    if k in reponses:
        if r["classe"] != reponses[k]:
            modifiees += 1
        r["classe"], r["source"] = reponses.pop(k), "maxime"
for (d, cam, mom), cl in reponses.items():
    lignes.append({"date": d, "camera": cam, "moment": mom, "classe": cl, "source": "maxime"})
lignes.sort(key=lambda r: (r["camera"], r["moment"], r["date"]))
with open(F, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["date", "camera", "moment", "classe", "source"])
    w.writeheader(); w.writerows(lignes)
n = len(re.findall(r"\d{4}-\d{2}-\d{2};", corps))
bilan = (f"{n} réponse{'s' if n > 1 else ''} enregistrée{'s' if n > 1 else ''}"
         + (f", dont {modifiees} correction{'s' if modifiees > 1 else ''} de mon classement." if modifiees else "."))
print(bilan)
with open(os.environ.get("GITHUB_OUTPUT", "/dev/null"), "a") as f:
    f.write(f"bilan={bilan}\n")
