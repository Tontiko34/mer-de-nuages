"""
Construit la page de validation des photos (docs/validation/index.html), pensée pour le téléphone.

Contenu :
  * les images douteuses soumises à vérification (etiquetage/verification_*.json) ;
  * les 14 derniers jours (Puy de Dôme et Mont-Dore, au lever), en commençant par les jours d'alerte.
Les images déjà validées par Maxime (source « maxime ») n'y figurent plus.
Les réponses sont envoyées en ouvrant une « issue » GitHub pré-remplie ; le workflow validation.yml
les enregistre dans etiquetage/etiquettes.csv.
"""
import csv
import datetime as dt
import glob
import html
import json
import os
import shutil

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ETQ = os.path.join(RACINE, "etiquetage")
SORTIE = os.path.join(RACINE, "docs", "validation")
DEPOT = "Tontiko34/mer-de-nuages"


def charger():
    etiquettes = {}
    if os.path.exists(os.path.join(ETQ, "etiquettes.csv")):
        for r in csv.DictReader(open(os.path.join(ETQ, "etiquettes.csv"), encoding="utf-8")):
            etiquettes[(r["date"], r["camera"], r["moment"])] = r
    images = {}
    for r in csv.DictReader(open(os.path.join(ETQ, "images.csv"), encoding="utf-8")):
        if r["fichier"]:
            images[(r["date"], r["camera"], r["moment"])] = r
    try:
        etat = json.load(open(os.path.join(RACINE, "etat_alertes.json"), encoding="utf-8"))
    except (OSError, ValueError):
        etat = {}
    return etiquettes, images, etat


def elements(jours_recents=14):
    etiquettes, images, etat = charger()
    vus, liste = set(), []

    def ajouter(cle, raison):
        if cle in vus or cle not in images:
            return
        e = etiquettes.get(cle)
        if e and e.get("source") == "maxime":
            return
        vus.add(cle)
        liste.append({"date": cle[0], "camera": cle[1], "moment": cle[2], "fichier": images[cle]["fichier"],
                      "heure": images[cle]["heure_locale"], "propose": e["classe"] if e else "",
                      "raison": raison})

    aujourdhui = dt.date.today()
    jours = [(aujourdhui - dt.timedelta(days=k)).isoformat() for k in range(jours_recents)]
    alertes = {k.split(":")[1]: v for k, v in etat.items() if k.startswith("mer:")}
    for d in sorted(jours, key=lambda d: (d in alertes, d), reverse=True):
        for cam in ("pdd", "montdore", "superbesse"):
            raison = f"alerte mer de nuages (score {alertes[d]})" if d in alertes else "jour récent"
            ajouter((d, cam, "lever"), raison)
    for f in sorted(glob.glob(os.path.join(ETQ, "verification_*.json"))):
        for _, d, _classe in json.load(open(f, encoding="utf-8")):
            ajouter((d, "pdd", "lever"), "à vérifier")
    return liste


def generer():
    liste = elements()
    if os.path.isdir(SORTIE):
        shutil.rmtree(SORTIE)
    os.makedirs(os.path.join(SORTIE, "img"), exist_ok=True)
    for el in liste:
        nom = f"{el['camera']}_{el['date']}_{el['moment']}.jpg"
        shutil.copy(os.path.join(ETQ, el["fichier"]), os.path.join(SORTIE, "img", nom))
        el["img"] = "img/" + nom
        del el["fichier"]
    donnees = json.dumps(liste, ensure_ascii=False)
    page = PAGE.replace("__DONNEES__", donnees).replace("__DEPOT__", DEPOT)
    with open(os.path.join(SORTIE, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)
    print(f"Page de validation : {len(liste)} photos")


PAGE = r"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Valider les photos – mer de nuages</title>
<style>
:root { --fond:#f6f7f9; --carte:#fff; --texte:#1d2733; --doux:#6b7785; --ligne:#e3e7ec; --accent:#2a78c2; }
@media (prefers-color-scheme: dark) { :root { --fond:#14181d; --carte:#1d232a; --texte:#e6ebf0; --doux:#93a0ad; --ligne:#2c343d; --accent:#5aa2e6; } }
* { box-sizing:border-box; }
body { margin:0; font:16px/1.4 system-ui,-apple-system,Segoe UI,Roboto,sans-serif; background:var(--fond); color:var(--texte); padding-bottom:90px; }
header { padding:14px 14px 4px; } h1 { font-size:1.25rem; margin:0 0 4px; } .doux { color:var(--doux); font-size:.9rem; }
.carte { background:var(--carte); border:1px solid var(--ligne); border-radius:14px; margin:12px; overflow:hidden; }
.carte img { width:100%; display:block; background:#000; }
.info { padding:8px 12px 2px; display:flex; justify-content:space-between; gap:8px; flex-wrap:wrap; }
.info b { font-size:1rem; } .raison { font-size:.8rem; color:var(--doux); }
.boutons { display:grid; grid-template-columns:repeat(2,1fr); gap:6px; padding:8px 10px 12px; }
.boutons button { font-size:.95rem; padding:11px 4px; border-radius:10px; border:1.5px solid var(--ligne); background:var(--fond); color:var(--texte); }
.boutons button.choisi { border-color:var(--accent); background:var(--accent); color:#fff; font-weight:600; }
.boutons button.propose:not(.choisi) { border-style:dashed; border-color:var(--accent); }
.barre { position:fixed; left:0; right:0; bottom:0; background:var(--carte); border-top:1px solid var(--ligne); padding:10px 12px calc(10px + env(safe-area-inset-bottom)); display:flex; gap:10px; align-items:center; }
.barre button { flex:1; font-size:1.05rem; padding:13px; border-radius:12px; border:0; background:var(--accent); color:#fff; font-weight:600; }
.barre button:disabled { opacity:.45; }
.filtre { margin:6px 12px; display:flex; gap:6px; flex-wrap:wrap; }
.filtre button { font-size:.85rem; padding:6px 10px; border-radius:20px; border:1px solid var(--ligne); background:var(--carte); color:var(--texte); }
.filtre button.on { background:var(--accent); color:#fff; border-color:var(--accent); }
.vide { text-align:center; padding:40px 20px; color:var(--doux); }
</style></head><body>
<header><h1>Valider les photos</h1>
<div class="doux">Pour chaque photo, touche ce que tu vois sous le sommet (en pointillés : ma proposition, touche-la pour la confirmer). Les nuages au-dessus ne comptent pas : ciel couvert en altitude mais vallée visible = « Pas de mer, vallée visible ». Puis « Envoyer » (une page GitHub s'ouvre : touche « Submit new issue »).</div></header>
<div class="filtre" id="filtre"></div>
<main id="liste"></main>
<div class="barre"><span class="doux" id="compte">0 réponse</span><button id="envoyer" disabled>Envoyer</button></div>
<script>
const DONNEES = __DONNEES__;
const CLASSES = [["M","☁️ Mer de nuages"],["P","Mer partielle"],["N","Sommet dans le nuage"],["D","Pas de mer, vallée visible"],["I","Illisible"]];
const NOMS_CAM = {pdd:"Puy de Dôme", montdore:"Mont-Dore sommet", superbesse:"Super-Besse haut"};
const JOURS = ["dim.","lun.","mar.","mer.","jeu.","ven.","sam."];
let choix = {};
try { choix = JSON.parse(localStorage.getItem("validation") || "{}"); } catch(e) {}
const params = new URLSearchParams(location.search);
let filtre = params.get("jour") ? "jour" : "tout";
const cle = el => `${el.date};${el.camera};${el.moment}`;
function sauver(){ try { localStorage.setItem("validation", JSON.stringify(choix)); } catch(e) {} majBarre(); }
function majBarre(){ const n = Object.keys(choix).filter(k => DONNEES.some(el => cle(el)===k)).length;
  document.getElementById("compte").textContent = n + (n>1?" réponses":" réponse");
  document.getElementById("envoyer").disabled = n===0; }
function visibles(){ return DONNEES.filter(el => filtre==="tout" || (filtre==="jour" && el.date===params.get("jour"))
   || (filtre==="alertes" && el.raison.startsWith("alerte")) || (filtre==="verif" && el.raison==="à vérifier")); }
function dessiner(){
  const f = document.getElementById("filtre"); f.innerHTML = "";
  const opts = [["tout","Tout"],["alertes","Jours d'alerte"],["verif","À vérifier"]]; if (params.get("jour")) opts.unshift(["jour","Ce jour"]);
  for (const [k,l] of opts){ const b=document.createElement("button"); b.textContent=l; if(k===filtre) b.className="on"; b.onclick=()=>{filtre=k; dessiner();}; f.appendChild(b); }
  const L = document.getElementById("liste"); L.innerHTML = "";
  const v = visibles();
  if (!v.length){ L.innerHTML = '<div class="vide">Rien à valider ici 👍</div>'; return; }
  for (const el of v){
    const d = new Date(el.date+"T12:00");
    const c = document.createElement("section"); c.className="carte";
    c.innerHTML = `<img loading="lazy" src="${el.img}" alt="">
      <div class="info"><b>${JOURS[d.getDay()]} ${el.date.slice(8)}/${el.date.slice(5,7)}/${el.date.slice(2,4)} · ${el.heure}</b>
      <span class="raison">${NOMS_CAM[el.camera]} · ${el.raison}</span></div><div class="boutons"></div>`;
    const B = c.querySelector(".boutons");
    for (const [k,l] of CLASSES){
      const b=document.createElement("button"); b.textContent=l;
      const val = k;
      if (k===el.propose) b.classList.add("propose");
      if (choix[cle(el)]===val) b.classList.add("choisi");
      b.onclick=()=>{ if (choix[cle(el)]===val) delete choix[cle(el)]; else choix[cle(el)]=val; sauver(); dessiner(); };
      B.appendChild(b);
    }
    L.appendChild(c);
  }
}
document.getElementById("envoyer").onclick = () => {
  const lignes = Object.entries(choix).filter(([k]) => DONNEES.some(el => cle(el)===k)).map(([k,v]) => k+";"+v);
  const corps = "Réponses de validation (ne pas modifier) :\n```\n" + lignes.join("\n") + "\n```";
  const url = "https://github.com/__DEPOT__/issues/new?title=" + encodeURIComponent("Validation webcams") + "&body=" + encodeURIComponent(corps);
  location.href = url;
};
majBarre(); dessiner();
</script></body></html>
"""

if __name__ == "__main__":
    generer()
