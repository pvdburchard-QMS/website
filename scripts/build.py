#!/usr/bin/env python3
"""Baut die QMS-Website.

Kopiert den Ordner site/ nach _site/ und erzeugt dabei aus den Dateien in
data/ automatisch:
  - die Logo-Galerie auf Netzwerk.html
  - die Mitgliederliste auf Mitgliederliste.html
  - die Einzelpersonen auf beiden Seiten
  - die News-Kacheln auf der Startseite (index.html)

Aufruf:  python3 scripts/build.py
"""
import copy
import math
import re
import shutil
import sys
from pathlib import Path

import yaml
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "site"
OUT = ROOT / "_site"
DATA = ROOT / "data"

LOGOS_PRO_GRUPPE = 16   # höchstens so viele Logos pro Karussell-Folie bzw. Block
NEWS_AUF_STARTSEITE = 3

fehler = []


def sortkey(name):
    s = name.casefold()
    for a, b in (("ä", "a"), ("ö", "o"), ("ü", "u"), ("ß", "ss")):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9 ]", "", s)


def bildgroesse(datei):
    """Breite/Höhe eines Bildes (für Nicepage data-image-*)."""
    p = SRC / "images" / datei
    if not p.exists():
        fehler.append(f"Bild fehlt: site/images/{datei}")
        return 400, 150
    if p.suffix.lower() == ".svg":
        t = p.read_text(errors="ignore")[:3000]
        vb = re.search(r'viewBox="[\d.\-]+[ ,]+[\d.\-]+[ ,]+([\d.]+)[ ,]+([\d.]+)"', t)
        if vb:
            return round(float(vb.group(1))), round(float(vb.group(2)))
        return 400, 150
    try:
        from PIL import Image
        with Image.open(p) as im:
            return im.size
    except Exception:
        return 400, 150


def lade(page):
    return BeautifulSoup((OUT / page).read_text(encoding="utf-8"), "html.parser")


def speichere(page, soup):
    (OUT / page).write_text(str(soup), encoding="utf-8")


def logo_item(vorlage, name, datei, website=None):
    item = copy.copy(vorlage)
    img = item.find("img")
    b, h = bildgroesse(datei)
    img["data-src"] = f"images/{datei}"
    img["alt"] = f"Logo {name}"
    img["title"] = name
    img["data-image-width"] = str(b)
    img["data-image-height"] = str(h)
    for k in ("src", "srcset", "data-srcset"):
        img.attrs.pop(k, None)
    if website:
        if not re.match(r"https?://", website):
            fehler.append(f"Website von {name} muss mit https:// beginnen: {website}")
        a = BeautifulSoup("", "html.parser").new_tag(
            "a", href=website, target="_blank", rel="noopener",
            title=f"Website von {name} öffnen")
        a["aria-label"] = f"{name} (Website, öffnet in neuem Tab)"
        a["style"] = "display:block"
        img["title"] = f"{name} – Website öffnen"
        img.wrap(a)
    return item


def gruppen(liste):
    """Gleichmäßig auf möglichst wenige Gruppen verteilen."""
    n = max(1, math.ceil(len(liste) / LOGOS_PRO_GRUPPE))
    basis, rest = divmod(len(liste), n)
    out, i = [], 0
    for g in range(n):
        k = basis + (1 if g < rest else 0)
        out.append(liste[i:i + k])
        i += k
    return out


def bereich(chunk):
    a = sortkey(chunk[0]["name"])[:1].upper()
    z = sortkey(chunk[-1]["name"])[:1].upper()
    return f"Mitglieder {a} " if a == z else f"Mitglieder {a} bis {z} "


def fuelle_repeater(repeater, items_neu):
    for alt in repeater.find_all(class_="u-repeater-item", recursive=False):
        alt.decompose()
    for it in items_neu:
        repeater.append(it)


def person_items(repeater, personen):
    items = repeater.find_all(class_="u-repeater-item", recursive=False)
    vorlage = next(i for i in items if "u-hidden-block" not in i.get("class", []))
    neu = []
    for p in personen:
        it = copy.copy(vorlage)
        par = it.find("p")
        par.clear()
        par.append(p["name"])
        if p.get("zusatz"):
            par.append(BeautifulSoup("<br/>", "html.parser"))
            par.append(p["zusatz"])
        neu.append(it)
    fuelle_repeater(repeater, neu)


def baue_netzwerk(orgs, personen):
    soup = lade("Netzwerk.html")
    car = soup.find(id="carousel-bbaf")
    inner = car.find(class_="u-carousel-inner")
    folien = inner.find_all(class_="u-carousel-item", recursive=False)
    teile = gruppen(orgs)
    while len(folien) < len(teile):
        neu = copy.copy(folien[-1])
        folien[-1].insert_after(neu)
        folien.append(neu)
    for f in folien[len(teile):]:
        f.decompose()
    folien = folien[:len(teile)]
    for i, (folie, chunk) in enumerate(zip(folien, teile)):
        cls = [c for c in folie["class"] if c != "u-active"]
        folie["class"] = (["u-active"] if i == 0 else []) + cls
        folie.find("h4").string = bereich(chunk)
        rep = folie.find(class_="u-repeater")
        vorlage = rep.find(class_="u-repeater-item")
        fuelle_repeater(rep, [logo_item(vorlage, o["name"], o.get("logo_netzwerk") or o["logo"], o.get("website")) for o in chunk])
    # Punkte unter dem Karussell
    ol = car.find("ol", class_="u-carousel-indicators")
    lis = ol.find_all("li")
    vorlage = copy.copy(lis[-1])
    for li in lis:
        li.decompose()
    for i in range(len(teile)):
        li = copy.copy(vorlage)
        li["data-u-slide-to"] = str(i)
        cls = [c for c in li["class"] if c != "u-active"]
        li["class"] = (["u-active"] if i == 0 else []) + cls
        ol.append(li)
    person_items(soup.find(id="a5-einzelpersonen").find(class_="u-repeater"), personen)
    speichere("Netzwerk.html", soup)


def baue_mitgliederliste(orgs, personen):
    soup = lade("Mitgliederliste.html")
    sec = soup.find(id="b2-orga")
    listen = sec.find_all(class_="u-list")
    teile = gruppen(orgs)
    while len(listen) < len(teile):
        neu = copy.copy(listen[-1])
        listen[-1].insert_after(neu)
        listen.append(neu)
    for l in listen[len(teile):]:
        l.decompose()
    for liste, chunk in zip(listen, teile):
        rep = liste.find(class_="u-repeater")
        vorlage = rep.find(class_="u-repeater-item")
        fuelle_repeater(rep, [logo_item(vorlage, o["name"], o["logo"], o.get("website")) for o in chunk])
    person_items(soup.find(id="c-persons").find(class_="u-repeater"), personen)
    speichere("Mitgliederliste.html", soup)


def baue_news(news):
    soup = lade("index.html")
    rep = soup.find(id="c-news").find(class_="u-repeater")
    items = rep.find_all(class_="u-repeater-item", recursive=False)
    neu = []
    for i, n in enumerate(news[:NEWS_AUF_STARTSEITE]):
        it = copy.copy(items[min(i, len(items) - 1)])
        img = it.find("img")
        img["data-src"] = f"images/{n['bild']}"
        img["alt"] = n.get("bild_alt", n["titel"])
        img["title"] = n.get("bild_alt", n["titel"])
        bildgroesse(n["bild"])
        h3 = it.find("h3")
        h3.clear()
        h3.append(n["titel"])
        p = it.find("p")
        btn_cls = (p.find("a") or {}).get("class") if p.find("a") else None
        p.clear()
        for j, absatz in enumerate(str(n["text"]).strip().split("\n\n")):
            if j:
                p.append(BeautifulSoup("<br/><br/>", "html.parser"))
            p.append(" ".join(absatz.split()))
        if n.get("link"):
            p.append(BeautifulSoup("<br/><br/>", "html.parser"))
            a = soup.new_tag("a", href=n["link"])
            a["class"] = btn_cls or ["u-btn", "u-button-link", "u-button-style", "u-none", "u-text-palette-1-base"]
            if n["link"].lower().endswith(".pdf") or n["link"].startswith("http"):
                a["target"] = "_blank"
            a.string = "→ " + n.get("link_text", "Weiterlesen")
            p.append(a)
        neu.append(it)
    fuelle_repeater(rep, neu)
    speichere("index.html", soup)


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC, OUT)
    m = yaml.safe_load((DATA / "mitglieder.yml").read_text(encoding="utf-8"))
    orgs = sorted(m["unternehmen"], key=lambda o: sortkey(o["name"]))
    personen = sorted(m["personen"], key=lambda p: sortkey(p["name"]))
    news = yaml.safe_load((DATA / "news.yml").read_text(encoding="utf-8"))["news"]
    baue_netzwerk(orgs, personen)
    baue_mitgliederliste(orgs, personen)
    baue_news(news)
    print(f"{len(orgs)} Unternehmen, {len(personen)} Personen, {min(len(news), NEWS_AUF_STARTSEITE)} News auf der Startseite")
    if fehler:
        print("\nFEHLER:\n  " + "\n  ".join(fehler))
        sys.exit(1)


if __name__ == "__main__":
    main()
