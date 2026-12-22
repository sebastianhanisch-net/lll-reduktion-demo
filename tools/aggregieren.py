"""Verdichtet die Rohmessung `tools/roh.json` zu `lrd_eingefroren.json` (die kleine Datei, die die App liest).

Aufruf (Test-venv, aus dem Demo-Ordner):  python -X utf8 -B tools/aggregieren.py < /dev/null
Die Ausgabe ist deterministisch: gleiche Rohdaten, gleiche Datei."""

import json
import statistics
import sys
from fractions import Fraction as F
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL))

import lrd_evaluation as V  # noqa: E402

DELTAS = ("1/2", "3/4", "9/10", "99/100", "1/1")
NS = (5, 10, 15, 20, 25, 30)


def verh(b1, lam2):
    return V.verhaeltnis(b1, lam2)


def zelle(zeilen, dkey, n):
    """Kennzahlen einer Zelle (Familie, n, δ)."""
    ok = [r for r in zeilen if not r.get("abbruch")]
    rat = [verh(r["delta"][dkey]["b1"], r["lam2"]) for r in ok]
    vert = [r["delta"][dkey]["vert"] for r in ok]
    herm = [V.hermite_faktor(r["delta"][dkey]["b1"], r["det"], n) for r in ok]
    d = F(*(int(x) for x in dkey.split("/")))
    return {
        "instanzen": len(ok), "abbrueche": len(zeilen) - len(ok), "max": max(rat), "mittel": statistics.fmean(rat), "median": statistics.median(rat),
        "gleich": sum(1 for r in ok if r["delta"][dkey]["b1"] == r["lam2"]), "vert_median": statistics.median(vert),
        "hermite_min": min(herm), "hermite_max": max(herm), "schranke": V.schranke(d, n),
    }


def main():
    roh = json.loads((WURZEL / "tools" / "roh.json").read_text(encoding="utf-8"))
    aus = {}
    if "schranke" in roh:
        s = roh["schranke"]
        zellen = {}
        gepoolt = {}
        for n in NS:
            for dk in DELTAS:
                for fam in ("Q", "D", "Z", "P"):
                    zellen[f"{fam}/{n}/{dk}"] = zelle(s[f"{fam}/{n}"], dk, n)
                qd = s[f"Q/{n}"] + s[f"D/{n}"]
                gepoolt[f"{n}/{dk}"] = zelle(qd, dk, n)
        # δ = 1 gegen δ = 99/100: Kosten (Median der Vertauschungen) und größtes Verhältnis in allen 24 Zellen (4 Familien × 6 n)
        kosten = [zellen[f"{f}/{n}/1/1"]["vert_median"] / zellen[f"{f}/{n}/99/100"]["vert_median"] for f in ("Q", "D", "Z", "P") for n in NS]
        groesser = [(f, n) for f in ("Q", "D", "Z", "P") for n in NS if zellen[f"{f}/{n}/1/1"]["max"] > zellen[f"{f}/{n}/99/100"]["max"] + 1e-12]
        aus["schranke"] = {"zellen": zellen, "gepoolt": gepoolt, "delta1_kosten_max": max(kosten), "delta1_kosten_zellen": len(kosten),
                           "delta1_groesseres_max": [list(x) for x in groesser]}
        # Aufzählungsknoten für λ₁ je Zelle (Median), nur zur Einordnung der Rechenzeit
        aus["schranke"]["knoten_median"] = {k: statistics.median(r["knoten"] for r in v if not r.get("abbruch")) for k, v in s.items()}
        aus["schranke"]["abbrueche"] = sum(1 for v in s.values() for r in v if r.get("abbruch"))
    for k in ("spektral", "gesucht", "gleitkomma", "zweid"):
        if k in roh:
            aus[k] = roh[k]
    (WURZEL / "lrd_eingefroren.json").write_text(json.dumps(aus, indent=1, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    print("lrd_eingefroren.json geschrieben:", ", ".join(sorted(aus)))


if __name__ == "__main__":
    main()
