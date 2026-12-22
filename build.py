#!/usr/bin/env python3
"""Baut index.html für den Schnee-Finder neu.

Holt die aktuellen Pistenmeldungen (skiresort.com) und die Schneeprognosen
(Open-Meteo-Ensemble) für alle Gebiete aus resorts.json und schreibt die Daten
in template.html. Nur Python-Standardbibliothek, kein pip install nötig.

    python3 build.py
"""
import datetime
import html
import json
import re
import statistics as st
import time
import unicodedata
import urllib.request
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Berlin")
UA = {"User-Agent": "Mozilla/5.0 (Schnee-Finder; Hobbyprojekt)"}
LAENDER = ["austria", "switzerland", "germany", "italy", "france", "slovenia", "czech-republic",
           "poland", "slovakia", "sweden", "norway", "finland", "spain", "andorra"]
SKIRESORT = "https://www.skiresort.com/en/snow-reports/"
ENSEMBLE = "https://ensemble-api.open-meteo.com/v1/ensemble"


def get(url, timeout=60):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "ignore")


def norm(s):
    return unicodedata.normalize("NFC", s.replace("\u200b", "")).lower()


def zahlen(s):
    return [float(x) for x in re.findall(r"[\d.]+", s or "")]


# ---------- Pistenmeldungen ----------

def meldungen():
    out = []
    for land in LAENDER:
        for seite in range(1, 10):
            url = SKIRESORT + land + ("/" if seite == 1 else f"/page/{seite}/") + "sorted/open-lifts/"
            try:
                h = get(url)
            except Exception as e:
                print("  Fehler", url, e)
                break
            bloecke = h.split("panel panel-default resort-list-item")[1:]
            for b in bloecke:
                m = re.search(r'<a class="h3" href="([^"]+)">([^<]+)</a>', b)
                if not m:
                    continue
                f = lambda k: (re.search(r'data-live-field="%s">([^<]*)<' % k, b) or [None, ""])[1].strip()
                el = re.findall(r'cm (?:top|base) </span> <span class="add-info">\s*\((\d+) m\)', b)
                out.append(dict(url=m.group(1), name=html.unescape(m.group(2).strip()), lift=f("liftLabel"),
                                slope=f("slopeLabel"), top=f("snowTop"), base=f("snowBase"), el=el))
            print(f"  {land} Seite {seite}: {len(bloecke)}")
            time.sleep(1)
            if len(bloecke) < 50:
                break
    return out


def details(url):
    try:
        h = get(url)
    except Exception:
        return {}
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", h, flags=re.S)
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))
    g = lambda p: (re.search(p, t) or [None, ""])[1].strip()
    return dict(q=g(r"Snow quality: (.*?) (?:Last snowfall|View snow history)"),
                last=g(r"Last snowfall: (\d+ \w+ \d{4})"), upd=g(r"Updated on: (\d+ \w+ \d{4})"))


# ---------- Prognose ----------

def mittel(D, var):
    keys = [k for k in D if k == var or k.startswith(var + "_member")]
    res = []
    for i in range(len(D["time"])):
        v = [D[k][i] for k in keys if D[k][i] is not None]
        res.append(round(st.mean(v), 1) if v else None)
    return res


def prognosen(R):
    q = dict(latitude=",".join(f"{r['lat']:.3f}" for r in R), longitude=",".join(f"{r['lon']:.3f}" for r in R),
             elevation=",".join(str(r["hoehe"]) for r in R), timezone="Europe/Berlin")
    qs = lambda extra: ENSEMBLE + "?" + "&".join(f"{k}={v}" for k, v in {**q, **extra}.items())
    E = json.loads(get(qs(dict(models="ecmwf_ifs025", daily="snowfall_sum,temperature_2m_max,temperature_2m_min,rain_sum",
                               hourly="snow_depth", past_days=7, forecast_days=15)), 300))
    G = json.loads(get(qs(dict(models="gfs05", daily="snowfall_sum", forecast_days=35)), 300))
    return E, G


# ---------- Zusammenbauen ----------

def main():
    R = json.load(open("resorts.json", encoding="utf-8"))
    print("Pistenmeldungen …")
    S = meldungen()
    print("Prognosen …")
    E, G = prognosen(R)
    jetzt = datetime.datetime.now(TZ)
    cache, daten = {}, []
    for r, e, g in zip(R, E, G):
        k = norm(r["suche"])
        treffer = sorted([s for s in S if k in norm(s["name"])], key=lambda s: len(s["name"]))
        rep = None
        if treffer:
            m = treffer[0]
            if m["url"] not in cache:
                cache[m["url"]] = details(m["url"])
                time.sleep(0.8)
            d = cache[m["url"]]
            L, P = zahlen(m["lift"]), zahlen(m["slope"])
            rep = dict(name=m["name"].replace("\u200b", ""), url=m["url"], lo=int(L[0]) if L else None,
                       lt=int(L[1]) if len(L) > 1 else None, so=P[0] if P else None, st=P[1] if len(P) > 1 else None,
                       top=int(m["top"]) if m["top"].isdigit() else None, base=int(m["base"]) if m["base"].isdigit() else None,
                       eltop=int(m["el"][0]) if m["el"] else None, elbase=int(m["el"][1]) if len(m["el"]) > 1 else None,
                       q=d.get("q", ""), last=d.get("last", ""), upd=d.get("upd", ""))
        else:
            print("  keine Meldung gefunden für", r["name"])
        D, H, GD = e["daily"], e["hourly"], g["daily"]
        stunde = jetzt.strftime("%Y-%m-%dT%H:00")
        hi = H["time"].index(stunde) if stunde in H["time"] else 7 * 24
        tag = jetzt.strftime("%Y-%m-%d")
        ti = D["time"].index(tag) if tag in D["time"] else 7
        tiefe = mittel(H, "snow_depth")
        gk = [k for k in GD if k.startswith("snowfall_sum")]
        wk = []
        for w in range(5):
            pro = [sum(x or 0 for x in GD[k][w * 7:w * 7 + 7]) for k in gk]
            wk.append([GD["time"][w * 7], round(st.mean(pro), 1), round(sum(p > 10 for p in pro) / len(pro), 2)])
        daten.append(dict(n=r["name"], cc=r["land"], lat=r["lat"], lon=r["lon"], el=r["hoehe"], t0=D["time"][0], ti=ti,
                          sn=mittel(D, "snowfall_sum"), tx=mittel(D, "temperature_2m_max"), tn=mittel(D, "temperature_2m_min"),
                          rn=mittel(D, "rain_sum"), depth=round((tiefe[hi] or 0) * 100),
                          depth15=round((tiefe[-12] or 0) * 100), wk=wk, rep=rep))
    js = 'const STAND="%s";\nconst DATA=%s;\n' % (jetzt.strftime("%d.%m.%Y, %H:%M"),
                                                  json.dumps(daten, ensure_ascii=False, separators=(",", ":")))
    t = open("template.html", encoding="utf-8").read()
    open("index.html", "w", encoding="utf-8").write(t.replace("/*DATA*/", js))
    print("index.html geschrieben:", len(daten), "Gebiete,", sum(1 for d in daten if d["rep"]), "mit Meldung")


if __name__ == "__main__":
    main()
