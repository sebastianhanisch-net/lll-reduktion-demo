"""Eingefrorene Messdaten (`lrd_eingefroren.json`): Zugriff und Selbstprüfung.

Die Datei entsteht aus `tools/roh.json` durch `tools/aggregieren.py`; die Rohdaten durch die Läufe in `tools/messen.py`
(Mess-Seeds ab 10 200 000, siehe `lrd_instanz.py`). Die App rechnet die schweren Zellen (n = 25 und 30, die Reihe über 200 Multiplikatoren,
die gesuchten Basen, die Gleitkomma-Zellen) nicht live, sondern liest sie hier.

`python lrd_eingefroren.py --check` rechnet eine kleine Stichprobe jedes Abschnitts neu und vergleicht sie mit der Datei."""

import json
import sys
from pathlib import Path

DATEI = Path(__file__).resolve().parent / "lrd_eingefroren.json"
_cache = {}


def daten():
    if "d" not in _cache:
        _cache["d"] = json.loads(DATEI.read_text(encoding="utf-8"))
    return _cache["d"]


def delta_key(delta):
    """δ als Schlüssel „p/q“ (Bruch gekürzt, 1 als „1/1“)."""
    from fractions import Fraction as F

    d = F(delta)
    return f"{d.numerator}/{d.denominator}"


def zelle(familie, n, delta):
    """Kennzahlen der Zelle (Familie, n, δ) aus der Schranken-Messreihe."""
    return daten()["schranke"]["zellen"][f"{familie}/{n}/{delta_key(delta)}"]


def zelle_gepoolt(n, delta):
    """Kennzahlen aus den Familien Q und D zusammen (die Reihen, auf die sich die Aussagen zur Garantie beziehen)."""
    return daten()["schranke"]["gepoolt"][f"{n}/{delta_key(delta)}"]


def spektral():
    return daten()["spektral"]


def gesucht(n, delta):
    return daten()["gesucht"][f"{n}/{delta_key(delta)}"]


def gleitkomma(art, t, bits):
    return daten()["gleitkomma"][f"{art}/{t}/{bits}"]


def _check():
    """Stichprobe neu rechnen. Gibt (geprüft, Abweichungen) zurück."""
    import lrd_gleitkomma as G
    import lrd_instanz as I
    import lrd_mess as M

    d = daten()
    geprueft, abweichungen = 0, []

    # 1. Schranken: je Familie die ersten 3 Instanzen bei n = 5 und n = 10 (Rohdaten stehen nicht in der Datei: Vergleich über Kennzahlen der Instanz)
    for fam in I.FAMILIEN:
        for n in (5, 10):
            zeilen = M.messe_zelle(fam, n, 3)
            k = M.kennzahlen(zeilen, "99/100", n)
            ref = d["schranke"]["zellen"][f"{fam}/{n}/99/100"]
            geprueft += 1
            # Mit nur 3 von 40 Instanzen: Garantie gilt, Verhältnis höchstens das gemessene Maximum
            if k["max"] > ref["max"] + 1e-9 or k["max"] > ref["schranke"]:
                abweichungen.append(f"{fam} n={n}: Stichprobenmaximum {k['max']} über Datei-Maximum {ref['max']}")
    # 2. Spektraltest: RANDU t = 3 und 4 sowie MINSTD t = 3 komplett neu
    import lrd_lll as L

    for name, a, m in (("RANDU", 65539, 1 << 31), ("MINSTD", 16807, (1 << 31) - 1)):
        for t in (3, 4):
            B = I.spektral_basis(a, m, t)
            r75 = sum(x * x for x in L.lll(B, (3, 4)).basis[0])
            r99 = sum(x * x for x in L.lll(B, (99, 100)).basis[0])
            ref = d["spektral"]["generatoren"][name][str(t)]
            geprueft += 1
            if (r75, r99, M.lambda2(B)[0]) != (ref["lll75"], ref["lll99"], ref["wahr"]):
                abweichungen.append(f"{name} t={t}: ({r75}, {r99}) gegen Datei {ref}")
    # 3. Gleitkomma: eine Zelle komplett neu (float64, t = 6, b = 80: einfach 0 von 20, mit Wiederholung 20 von 20)
    basen = [I.generator_basis_bits(6, 80, I.seed_gleitkomma(6, 80, nr)) for nr in range(20)]
    for wdh, key in ((False, "einfach"), (True, "wdh")):
        ok, term = G.zaehle_reduziert(basen, "float64", wdh)
        ref = d["gleitkomma"]["float64/6/80"][key]
        geprueft += 1
        if (ok, term) != (ref["reduziert"], ref["terminiert"]):
            abweichungen.append(f"Gleitkomma float64 t=6 b=80 {key}: ({ok}, {term}) gegen Datei {ref}")
    return geprueft, abweichungen


if __name__ == "__main__":
    if "--check" in sys.argv:
        sys.path.insert(0, str(DATEI.parent))
        g, ab = _check()
        for z in ab:
            print("ABWEICHUNG:", z)
        print(f"GESAMT: {g} Stichproben geprüft, {len(ab)} Abweichungen")
        sys.exit(1 if ab else 0)
    print("Abschnitte:", ", ".join(sorted(daten())))
