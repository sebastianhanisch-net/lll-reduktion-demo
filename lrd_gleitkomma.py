"""Gleitkomma-LLL für den Reiter „Gleitkomma“: Lehrbuch-LLL (δ = 3/4), Gram-Schmidt in float64 oder `Decimal` nach jeder Änderung neu gerechnet,
die Basis selbst bleibt ganzzahlig. Gemessen wird **nur diese Fassung** (nicht „Gleitkomma“ überhaupt).

Zwei Fassungen:
* **einfach** (`wiederholen=False`): je Schritt ein Größenreduktionsdurchgang (j = k−1 … 1), dann die Lovász-Prüfung.
* **mit Wiederholung** (`wiederholen=True`): den Durchgang wiederholen, bis keine Größenreduktion mehr anfällt (höchstens `maxpass` Durchgänge).
Sonst ist alles gleich. Ob das Ergebnis reduziert ist, prüft `lrd_schritte.ist_reduziert` exakt in Brüchen."""

import decimal
from fractions import Fraction as F

from lrd_schritte import ist_reduziert

DELTA = F(3, 4)


def zahlenart(name):
    """„float64“ oder „decimal<stellen>“ (z. B. „decimal24“) → (Rechenzahl-Fabrik, Kontext oder None)."""
    if name == "float64":
        return float, None
    if name.startswith("decimal"):
        ctx = decimal.Context(prec=int(name[len("decimal"):]))
        return (lambda x: ctx.create_decimal(x)), ctx
    raise ValueError(f"unbekannte Zahlenart {name!r}")


def lll_num(B, art="float64", wiederholen=False, maxit=300000, maxpass=40):
    """Rückgabe (Basis, terminiert). `terminiert` ist False, wenn `maxit` Schritte überschritten wurden (dann ist die Basis ein Zwischenstand)."""
    mk, ctx = zahlenart(art)
    if ctx is None:
        return _lll(B, mk, wiederholen, maxit, maxpass)
    with decimal.localcontext(ctx):
        return _lll(B, mk, wiederholen, maxit, maxpass)


def _lll(B, mk, wiederholen, maxit, maxpass):
    B = [[int(x) for x in r] for r in B]
    n = len(B)
    delta = mk(3) / mk(4)

    def gsn():
        Bf = [[mk(x) for x in r] for r in B]
        Bs, mu, nr = [], [[mk(0)] * n for _ in range(n)], []
        for i in range(n):
            v = Bf[i][:]
            for j in range(i):
                dd = sum((x * y for x, y in zip(Bf[i], Bs[j])), mk(0))
                mu[i][j] = dd / nr[j] if nr[j] != 0 else mk(0)
                v = [x - mu[i][j] * y for x, y in zip(v, Bs[j])]
            Bs.append(v)
            nr.append(sum((x * x for x in v), mk(0)))
        return mu, nr

    k, it = 1, 0
    mu, nr = gsn()
    while k < n:
        it += 1
        if it > maxit:
            return B, False
        for _ in range(maxpass if wiederholen else 1):
            geaendert = False
            for j in range(k - 1, -1, -1):
                q = round(mu[k][j])
                if q != 0:
                    B[k] = [x - q * y for x, y in zip(B[k], B[j])]
                    mu, nr = gsn()
                    geaendert = True
            if not geaendert:
                break
        if nr[k] >= (delta - mu[k][k - 1] ** 2) * nr[k - 1]:
            k += 1
        else:
            B[k], B[k - 1] = B[k - 1], B[k]
            mu, nr = gsn()
            k = max(k - 1, 1)
    return B, True


def zaehle_reduziert(basen, art="float64", wiederholen=False):
    """Zahl der exakt reduzierten Ausgaben (δ = 3/4) und Zahl der terminierten Läufe über die Eingabebasen."""
    ok = term = 0
    for B in basen:
        out, t = lll_num(B, art, wiederholen)
        term += bool(t)
        ok += bool(t) and ist_reduziert(out, DELTA)
    return ok, term
