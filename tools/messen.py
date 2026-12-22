"""Messläufe der Demo (einmal gerechnet, Rohausgabe nach `tools/roh.json`, `tools/aggregieren.py` macht daraus `lrd_eingefroren.json`; `lrd_eingefroren.py --check` rechnet eine kleine Auswahl neu und vergleicht).

Aufruf (Test-venv, aus dem Demo-Ordner):  python -X utf8 -B tools/messen.py <lauf> [Argumente] < /dev/null
Läufe:
  schranke [n ...]   Schranke gegen Messung: Familien Q, D, Z, P, δ in {1/2, 3/4, 9/10, 99/100, 1}, λ₁ durch Aufzählung (Seeds ab 10 200 000)
  spektral           Spektraltest: vier Generatoren in t = 3 … 8 und 200 zufällige Multiplikatoren (m = 2³¹), δ = 3/4 und 99/100
  gesucht            gesuchte Basen (Bergsteigen) für n = 3, 4, 5 und δ = 3/4, 99/100
  zweid              Zwei Dimensionen: alle 2x2-Basen mit Einträgen in [-6, 6] und 20 000 Zufallsbasen
  gleitkomma         Gleitkomma-Reiter (einfache Fassung gegen Wiederholung der Größenreduktion)
Jeder Lauf schreibt seinen Abschnitt in `tools/roh.json` (Schlüssel = Lauf), alte Abschnitte bleiben, und die Rohausgabe nach `tools/ausgabe_<lauf>.txt`.
"""

import json
import statistics
import sys
import time
from fractions import Fraction as F
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL))

import lrd_enum as E  # noqa: E402
import lrd_evaluation as V  # noqa: E402
import lrd_gleitkomma as G  # noqa: E402
import lrd_instanz as I  # noqa: E402
import lrd_lll as L  # noqa: E402
import lrd_schritte as S  # noqa: E402
from lrd_rng import SplitMix64  # noqa: E402

DATEI = WURZEL / "tools" / "roh.json"
DELTAS = ((1, 2), (3, 4), (9, 10), (99, 100), (1, 1))
LIMIT = 3_000_000
ANZAHL = {5: 40, 10: 40, 15: 30, 20: 24, 25: 16, 30: 16}  # Instanzen je Familie und Dimension (Q und D gepoolt: 80, 80, 60, 48, 32, 32)


def laden():
    return json.loads(DATEI.read_text(encoding="utf-8")) if DATEI.exists() else {}


def speichern(schluessel, wert):
    d = laden()
    d[schluessel] = wert
    DATEI.write_text(json.dumps(d, indent=1, ensure_ascii=False, sort_keys=True), encoding="utf-8")


def lambda2(B):
    """λ₁² exakt durch Aufzählung auf der LLL(99/100)-Basis (sinkender Radius); None bei Abbruch am Limit."""
    R = L.lll(B, (99, 100)).basis
    e = E.aufzaehlen(R, modus="loes", limit=LIMIT)
    return (None, e.knoten) if e.abgebrochen else (int(e.bester[1]), e.knoten)


def messe_zelle(familie, n, anzahl, serie=0, log=print):
    zeilen = []
    for nr in range(anzahl):
        B = I.instanz(familie, n, I.seed_mess(serie, familie, n, nr))
        lam, knoten = lambda2(B)
        if lam is None:
            zeilen.append({"nr": nr, "abbruch": True})
            continue
        rec = {"nr": nr, "lam2": lam, "knoten": knoten, "delta": {}}
        for dl in DELTAS:
            e = L.lll(B, dl)
            b1 = sum(x * x for x in e.basis[0])
            rec["delta"]["%d/%d" % dl] = {"b1": b1, "vert": e.vertauschungen, "red": e.reduktionen}
        rec["det"] = I.determinante(familie, n)
        zeilen.append(rec)
    return zeilen


def lauf_schranke(argv):
    ns = [int(a) for a in argv] or list(ANZAHL)
    out = laden().get("schranke", {})
    for n in ns:
        for fam in I.FAMILIEN:
            t0 = time.time()
            z = messe_zelle(fam, n, ANZAHL[n])
            out["%s/%d" % (fam, n)] = z
            ab = sum(1 for r in z if r.get("abbruch"))
            print(f"n={n} {fam}: {len(z)} Instanzen, {ab} Abbrüche, {time.time() - t0:.1f} s", flush=True)
            speichern("schranke", out)


GENERATOREN = (("RANDU", 65539, 1 << 31), ("a = 1 664 525, m = 2^32", 1664525, 1 << 32), ("MINSTD", 16807, (1 << 31) - 1),
               ("a = 6 364 136 223 846 793 005, m = 2^64", 6364136223846793005, 1 << 64))


def nu2_wahr(B):
    R = L.lll(B, (99, 100)).basis
    e = E.aufzaehlen(R, modus="loes", limit=LIMIT)
    return None if e.abgebrochen else int(e.bester[1])


def lauf_spektral(argv):
    out = {"generatoren": {}, "multiplikatoren": {}}
    for name, a, m in GENERATOREN:
        zeile = {}
        for t in range(3, 9):
            B = I.spektral_basis(a, m, t)
            r75, r99 = L.lll(B, (3, 4)), L.lll(B, (99, 100))
            zeile[t] = {"lll75": sum(x * x for x in r75.basis[0]), "lll99": sum(x * x for x in r99.basis[0]), "wahr": nu2_wahr(B),
                        "vert75": r75.vertauschungen, "vert99": r99.vertauschungen}
            print(name, t, zeile[t], flush=True)
        out["generatoren"][name] = zeile
    for t in (3, 5, 8, 10):
        z = {"gefunden75": 0, "gefunden99": 0, "max75": 0.0, "max99": 0.0, "anzahl": 200, "abbruch": 0}
        for k in range(200):
            B = I.spektral_basis(I.zufallsmultiplikator(k), 1 << 31, t)
            w = nu2_wahr(B)
            if w is None:
                z["abbruch"] += 1
                continue
            for dl, key in (((3, 4), "75"), ((99, 100), "99")):
                b1 = sum(x * x for x in L.lll(B, dl).basis[0])
                z["gefunden" + key] += b1 == w
                z["max" + key] = max(z["max" + key], V.verhaeltnis(b1, w))
        print("Multiplikatoren t =", t, z, flush=True)
        out["multiplikatoren"][str(t)] = z
    speichern("spektral", out)


def ist_reduziert_schnell(B, dl):
    """Reduziert nach Definition genau dann, wenn LLL die Basis nicht ändert (kein Tausch, keine Größenreduktion)."""
    try:
        e = L.lll(B, dl)
    except L.BasisAbhaengig:
        return False
    return e.vertauschungen == 0 and e.reduktionen == 0


def verhaeltnis2(B):
    e = E.aufzaehlen(B, modus="loes")
    return F(sum(x * x for x in B[0])) / e.bester[1]


def bergsteigen(n, dl, rng, zuege, hoch=15):
    """Suche nach einer δ-reduzierten Basis mit großem (‖b₁‖/λ₁)²: Einträge ändern oder ein Vielfaches einer Zeile addieren, nur reduzierte Basen annehmen."""
    while True:
        B = [[rng.below(2 * hoch + 1) - hoch for _ in range(n)] for _ in range(n)]
        try:
            B = L.lll(B, dl).basis
        except L.BasisAbhaengig:
            continue
        if max(abs(x) for r in B for x in r) <= 2 * hoch:
            break
    f = verhaeltnis2(B)
    for _ in range(zuege):
        C = [r[:] for r in B]
        if rng.below(3):
            i, j = rng.below(n), rng.below(n)
            C[i][j] += rng.below(7) - 3
        else:
            i, j = rng.below(n), rng.below(n)
            if i == j:
                continue
            c = rng.below(3) - 1
            C[i] = [x + c * y for x, y in zip(C[i], C[j])]
        if C == B or max(abs(x) for r in C for x in r) > 2 * hoch or not ist_reduziert_schnell(C, dl):
            continue
        g = verhaeltnis2(C)
        if g >= f:
            B, f = C, g
    return B, f


def lauf_gesucht(argv):
    out = {}
    for n in (3, 4, 5):
        for dl in ((3, 4), (99, 100)):
            beste = (F(0), None)
            for neustart in range(12):
                rng = SplitMix64(MESS_SERIE_GESUCHT + n * 1000 + dl[0] * 10 + neustart)
                B, f = bergsteigen(n, dl, rng, 4000)
                if f > beste[0]:
                    beste = (f, B)
            f, B = beste
            sch = V.schranke(F(*dl), n)
            r = float(f) ** 0.5
            out["%d/%d/%d" % (n, dl[0], dl[1])] = {"basis": B, "verhaeltnis2": [f.numerator, f.denominator], "verhaeltnis": r, "schranke": sch, "anteil": r / sch}
            print(n, dl, B, f, round(r, 4), round(sch, 4), round(r / sch, 3), flush=True)
    speichern("gesucht", out)


MESS_SERIE_GESUCHT = 10_200_000 + 90_000
ZELLEN_GLEITKOMMA = (
    ("float64", 6, (56, 68, 70, 72, 76, 80, 100, 130, 150, 170)),
    ("float64", 10, (62, 64, 80, 100)),
    ("float64", 3, (110, 130)),
    ("decimal24", 6, (92, 104, 108, 130)),
)


def lauf_gleitkomma(argv):
    out = {}
    for art, t, bs in ZELLEN_GLEITKOMMA:
        for b in bs:
            basen = [I.generator_basis_bits(t, b, I.seed_gleitkomma(t, b, nr)) for nr in range(20)]
            z = {}
            for wdh in (False, True):
                t0 = time.time()
                ok, term = G.zaehle_reduziert(basen, art, wdh)
                z["wdh" if wdh else "einfach"] = {"reduziert": ok, "terminiert": term}
                print(art, "t=%d b=%d" % (t, b), "wiederholt" if wdh else "einfach", ok, term, round(time.time() - t0, 1), "s", flush=True)
            out["%s/%d/%d" % (art, t, b)] = z
    speichern("gleitkomma", out)


def lauf_zweid(argv):
    """Zwei Dimensionen: alle unabhängigen 2×2-Basen mit Einträgen in [−6, 6] und 20 000 Zufallsbasen bis 10⁴; λ₁ durch Aufzählung."""
    def lauf(basen):
        z = {"basen": 0, "laenger_75": 0, "laenger_99": 0, "laenger_1": 0, "max_75": F(0), "max_99": F(0), "max_1": F(0), "lagrange_gleich_1": 0}
        for B in basen:
            try:
                R = L.lll(B, (1, 1)).basis
            except L.BasisAbhaengig:
                continue
            lam = int(E.aufzaehlen(R, modus="loes").bester[1])
            z["basen"] += 1
            for dl, key in (((3, 4), "75"), ((99, 100), "99"), ((1, 1), "1")):
                b1 = sum(x * x for x in L.lll(B, dl).basis[0])
                z["laenger_" + key] += b1 > lam
                z["max_" + key] = max(z["max_" + key], F(b1, lam))
            z["lagrange_gleich_1"] += sum(x * x for x in R[0]) == lam
        for key in ("75", "99", "1"):
            z["max_" + key] = [z["max_" + key].numerator, z["max_" + key].denominator]
        return z
    alle = [[[a, b], [c, d]] for a in range(-6, 7) for b in range(-6, 7) for c in range(-6, 7) for d in range(-6, 7)]
    rng = SplitMix64(MESS_SERIE_GESUCHT + 500)
    zufall = [[[rng.below(20001) - 10000 for _ in range(2)] for _ in range(2)] for _ in range(20000)]
    out = {"klein": lauf(alle), "zufall": lauf(zufall)}
    print(out, flush=True)
    speichern("zweid", out)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    lauf = sys.argv[1]
    {"schranke": lauf_schranke, "spektral": lauf_spektral, "gesucht": lauf_gesucht, "gleitkomma": lauf_gleitkomma, "zweid": lauf_zweid}[lauf](sys.argv[2:])


if __name__ == "__main__":
    main()
