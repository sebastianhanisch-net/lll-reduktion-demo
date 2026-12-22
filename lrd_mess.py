"""Messkern: eine Instanz mit LLL für mehrere δ messen, λ₁ durch Aufzählung bestimmen, Zellen (Familie, n) verdichten.

Wird von der App (Experiment 2, live), von den Messläufen unter `tools/` und von den Tests benutzt, damit überall dieselbe Rechnung steht.
**Wahrheit** für λ₁² ist die Aufzählung (`lrd_enum.py`, sinkender Radius) auf der LLL(99/100)-Basis, nicht die LLL-Ausgabe selbst."""

import statistics
from fractions import Fraction as F

import lrd_enum as E
import lrd_evaluation as V
import lrd_instanz as I
import lrd_lll as L

DELTAS = ((1, 2), (3, 4), (9, 10), (99, 100), (1, 1))
DELTA_KEYS = tuple("%d/%d" % d for d in DELTAS)
LIMIT = 3_000_000   # Aufzählungsknoten, danach „Abbruch“ (die Instanz geht dann nicht in die Statistik)


def lambda2(B, limit=LIMIT):
    """(λ₁², Knoten) exakt durch Aufzählung auf der LLL(99/100)-Basis; (None, Knoten) bei Abbruch am Limit."""
    R = L.lll(B, (99, 100)).basis
    e = E.aufzaehlen(R, modus="loes", limit=limit)
    return (None, e.knoten) if e.abgebrochen else (int(e.bester[1]), e.knoten)


def messe_instanz(B, deltas=DELTAS, limit=LIMIT):
    """Eine Instanz: {"lam2", "knoten", "delta": {"p/q": {"b1", "vert", "red"}}} oder {"abbruch": True}."""
    lam, knoten = lambda2(B, limit)
    if lam is None:
        return {"abbruch": True}
    rec = {"lam2": lam, "knoten": knoten, "delta": {}}
    for dl in deltas:
        e = L.lll(B, dl)
        rec["delta"]["%d/%d" % tuple(dl)] = {"b1": sum(x * x for x in e.basis[0]), "vert": e.vertauschungen, "red": e.reduktionen}
    return rec


def messe_zelle(familie, n, anzahl, serie=0, deltas=DELTAS, limit=LIMIT):
    """`anzahl` Instanzen der Familie in Dimension n mit den Mess-Seeds der Serie (siehe `lrd_instanz.seed_mess`)."""
    zeilen = []
    for nr in range(anzahl):
        rec = messe_instanz(I.instanz(familie, n, I.seed_mess(serie, familie, n, nr)), deltas, limit)
        rec["nr"] = nr
        if not rec.get("abbruch"):
            rec["det"] = I.determinante(familie, n)
        zeilen.append(rec)
    return zeilen


def kennzahlen(zeilen, dkey, n):
    """Kennzahlen einer Zelle (Familie, n, δ) aus den Zeilen von `messe_zelle`."""
    ok = [r for r in zeilen if not r.get("abbruch")]
    rat = [V.verhaeltnis(r["delta"][dkey]["b1"], r["lam2"]) for r in ok]
    vert = [r["delta"][dkey]["vert"] for r in ok]
    herm = [V.hermite_faktor(r["delta"][dkey]["b1"], r["det"], n) for r in ok]
    d = F(*(int(x) for x in dkey.split("/")))
    return {
        "instanzen": len(ok), "abbrueche": len(zeilen) - len(ok), "max": max(rat), "mittel": statistics.fmean(rat), "median": statistics.median(rat),
        "gleich": sum(1 for r in ok if r["delta"][dkey]["b1"] == r["lam2"]), "vert_median": statistics.median(vert),
        "hermite_min": min(herm), "hermite_max": max(herm), "schranke": V.schranke(d, n),
    }
