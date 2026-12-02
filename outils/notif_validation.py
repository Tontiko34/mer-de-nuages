"""
Après un jour d'alerte « mer de nuages », envoie une notification avec la photo de la webcam du
Puy de Dôme ce matin-là et un lien vers la page de validation. Une seule fois par jour d'alerte.
"""
import csv, datetime as dt, json, os, urllib.request
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEPOT = "Tontiko34/mer-de-nuages"
PAGE = "https://tontiko34.github.io/mer-de-nuages/validation/"
topic = os.environ.get("NTFY_TOPIC")
f_etat = os.path.join(RACINE, "etat_alertes.json")
etat = json.load(open(f_etat, encoding="utf-8")) if os.path.exists(f_etat) else {}
images = {(r["date"], r["camera"], r["moment"]): r for r in
          csv.DictReader(open(os.path.join(RACINE, "etiquetage", "images.csv"), encoding="utf-8")) if r["fichier"]}
aujourdhui = dt.date.today()


def reponse(d, classe):
    """Lien qui ouvre une issue GitHub pré-remplie : il suffit de toucher « Submit new issue »."""
    from urllib.parse import quote
    corps = f"Réponse depuis la notification (ne pas modifier) :\n```\n{d};pdd;lever;{classe}\n```"
    return (f"https://github.com/{DEPOT}/issues/new?title={quote('Validation webcams')}"
            f"&body={quote(corps)}")
for k in (0, 1, 2):
    d = (aujourdhui - dt.timedelta(days=k)).isoformat()
    if f"mer:{d}" not in etat or f"verif:{d}" in etat:
        continue
    img = images.get((d, "pdd", "lever"))
    if not img:
        continue
    jour = dt.date.fromisoformat(d)
    quand = "ce matin" if k == 0 else ("hier matin" if k == 1 else f"le {jour.day:02d}/{jour.month:02d}")
    corps = {
        "topic": topic,
        "title": "📷 C'était une mer de nuages ?",
        "message": (f"Une mer de nuages était annoncée {quand} (score {etat[f'mer:{d}']}). "
                    f"Voici le Puy de Dôme à {img['heure_locale']}. Réponds avec un bouton (puis « Submit new issue » sur GitHub), ou touche la notification pour voir la photo en grand."),
        "tags": ["camera"],
        "priority": 2,
        "attach": f"https://raw.githubusercontent.com/{DEPOT}/main/etiquetage/{img['fichier']}",
        "filename": f"puy-de-dome-{d}.jpg",
        "click": f"{PAGE}?jour={d}",
        "actions": [{"action": "view", "label": lib, "url": reponse(d, cl)}
                    for lib, cl in (("✅ Oui", "M"), ("❌ Non", "X"), ("🤔 Partielle", "P"))],
    }
    if topic:
        req = urllib.request.Request("https://ntfy.sh/", data=json.dumps(corps).encode("utf-8"),
                                     headers={"Content-Type": "application/json"}, method="POST")
        urllib.request.urlopen(req, timeout=30).read()
        etat[f"verif:{d}"] = 1
        print(f"Notification de validation envoyée pour le {d}")
        break   # une seule notification par calcul ; les autres jours restent sur la page
json.dump(etat, open(f_etat, "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
