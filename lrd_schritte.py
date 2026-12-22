"""Schrittansicht der LLL-Reduktion: die Lehrbuch-Fassung mit Brüchen, Gram-Schmidt bei jedem Schritt neu gerechnet, mit Spur.

Das ist die zweite Fassung neben dem ganzzahligen `lrd_lll.py` (Cohen): gleiche Ausgabe, gleiche Zahl der Vertauschungen und der Größenreduktionen
(der Test `test_schritte.py` prüft das für viele zufällige Basen), aber lesbar: jeder Schritt zeigt μ, die Gram-Schmidt-Längen und die
Lovász-Zahlen als Brüche. Außerdem die Prüfer `ist_reduziert` (Reduziertheit nach Definition) und `gitter_gleich`.

Reihenfolge je Schritt k (wie bei Cohen): erst b_k gegen b_{k−1} größenreduzieren, dann die Lovász-Bedingung prüfen; bei Erfüllung die übrigen
j = k−2 … 1 größenreduzieren und k erhöhen, sonst b_k und b_{k−1} vertauschen und k um eins senken (mindestens 2, hier 1-basiert).
Bei |μ| = 1/2 genau wird nicht gekürzt (strikte Regel: gekürzt wird nur bei |μ| > 1/2)."""

import math
from dataclasses import dataclass, field
from fractions import Fraction as F

MAX_SCHRITTE = 20000


def gram_schmidt(B):
    """Exaktes Gram-Schmidt mit Brüchen: (mu, r) mit mu[i][j] = μ_ij (j < i) und r[i] = ‖b*_i‖² (0-basiert)."""
    n = len(B)
    bs, mu, r = [], [[F(0)] * n for _ in range(n)], []
    for i in range(n):
        v = [F(x) for x in B[i]]
        for j in range(i):
            mu[i][j] = sum(F(x) * y for x, y in zip(B[i], bs[j])) / r[j]
            v = [x - mu[i][j] * y for x, y in zip(v, bs[j])]
        nr = sum(x * x for x in v)
        if nr == 0:
            raise ValueError(f"Zeile {i + 1} ist von den vorigen linear abhängig")
        bs.append(v)
        r.append(nr)
    return mu, r


def ist_reduziert(B, delta):
    """Reduziert nach Definition in Brüchen: |μ_ij| ≤ 1/2 und ‖b*_k‖² ≥ (δ − μ²_{k,k−1})·‖b*_{k−1}‖²."""
    delta = F(delta)
    mu, r = gram_schmidt(B)
    n = len(B)
    if any(abs(mu[i][j]) > F(1, 2) for i in range(n) for j in range(i)):
        return False
    return all(r[k] >= (delta - mu[k][k - 1] ** 2) * r[k - 1] for k in range(1, n))


def gitter_gleich(B1, B2):
    """Erzeugen B1 und B2 dasselbe Gitter? Jede Zeile der einen ist eine ganzzahlige Kombination der Zeilen der anderen (exakt, über die Gram-Matrix)."""
    if len(B1) != len(B2):
        return False
    return _enthalten(B1, B2) and _enthalten(B2, B1)


def _enthalten(A, B):
    """Liegen alle Zeilen von B im Gitter von A (A voller Zeilenrang)?"""
    n = len(A)
    G = [[F(sum(x * y for x, y in zip(A[i], A[j]))) for j in range(n)] for i in range(n)]
    Gi = _inverse(G)
    for row in B:
        rhs = [sum(F(x) * y for x, y in zip(A[i], row)) for i in range(n)]
        c = [sum(Gi[i][j] * rhs[j] for j in range(n)) for i in range(n)]
        if any(x.denominator != 1 for x in c):
            return False
        rec = [sum(c[i] * A[i][col] for i in range(n)) for col in range(len(row))]
        if any(a != b for a, b in zip(rec, row)):
            return False
    return True


def _inverse(M):
    n = len(M)
    A = [list(r) + [F(int(i == j)) for j in range(n)] for i, r in enumerate(M)]
    for c in range(n):
        p = next(r for r in range(c, n) if A[r][c] != 0)
        A[c], A[p] = A[p], A[c]
        pv = A[c][c]
        A[c] = [x / pv for x in A[c]]
        for r in range(n):
            if r != c and A[r][c] != 0:
                f = A[r][c]
                A[r] = [a - f * b for a, b in zip(A[r], A[c])]
    return [row[n:] for row in A]


@dataclass(frozen=True)
class Schritt:
    nr: int                  # laufende Nummer (1-basiert)
    art: str                 # "groessenreduktion" | "lovasz_ok" | "tausch"
    k: int                   # Position des betrachteten Vektors (1-basiert)
    j: int                   # nur Größenreduktion: gegen welchen Vektor (1-basiert), sonst 0
    q: int                   # nur Größenreduktion: b_k ← b_k − q·b_j, sonst 0
    mu: F                    # μ_{k,j} (Größenreduktion) bzw. μ_{k,k−1} nach der Größenreduktion (Lovász, Tausch)
    links: F                 # Lovász: ‖b*_k‖²
    rechts: F                # Lovász: (δ − μ²_{k,k−1})·‖b*_{k−1}‖²
    basis: tuple             # Basis nach dem Schritt (Tupel von Tupeln)
    vertauschungen: int      # bis hier
    reduktionen: int         # bis hier


@dataclass
class Verlauf:
    delta: F
    start: tuple
    schritte: list = field(default_factory=list)
    basis: list = field(default_factory=list)
    vertauschungen: int = 0
    reduktionen: int = 0


def lll_schritte(B, delta):
    """Lehrbuch-LLL mit Spur. Rückgabe Verlauf (Schritte, Endbasis, Zähler). δ in (1/4, 1] als Fraction, int, str oder Paar."""
    if isinstance(delta, tuple):
        delta = F(delta[0], delta[1])
    delta = F(delta)
    if not (F(1, 4) < delta <= 1):
        raise ValueError(f"δ = {delta} liegt nicht in (1/4, 1]")
    b = [[int(x) for x in row] for row in B]
    n = len(b)
    if n == 0:
        raise ValueError("leere Basis")
    gram_schmidt(b)  # prüft die lineare Unabhängigkeit
    v = Verlauf(delta=delta, start=tuple(tuple(r) for r in b))
    k = 1
    nr = 0

    def snap():
        return tuple(tuple(r) for r in b)

    def reduziere(k, j, lovasz=None):
        mu, _ = gram_schmidt(b)
        m = mu[k][j]
        if abs(m) > F(1, 2):
            q = math.floor(m + F(1, 2))
            b[k] = [x - q * y for x, y in zip(b[k], b[j])]
            v.reduktionen += 1
            v.schritte.append(Schritt(len(v.schritte) + 1, "groessenreduktion", k + 1, j + 1, int(q), m, F(0), F(0), snap(), v.vertauschungen, v.reduktionen))

    while k < n:
        nr += 1
        if nr > MAX_SCHRITTE:
            raise RuntimeError("zu viele Schritte")
        reduziere(k, k - 1)
        mu, r = gram_schmidt(b)
        links = r[k]
        rechts = (delta - mu[k][k - 1] ** 2) * r[k - 1]
        if links >= rechts:
            v.schritte.append(Schritt(len(v.schritte) + 1, "lovasz_ok", k + 1, 0, 0, mu[k][k - 1], links, rechts, snap(), v.vertauschungen, v.reduktionen))
            for j in range(k - 2, -1, -1):
                reduziere(k, j)
            k += 1
        else:
            b[k], b[k - 1] = b[k - 1], b[k]
            v.vertauschungen += 1
            v.schritte.append(Schritt(len(v.schritte) + 1, "tausch", k + 1, 0, 0, mu[k][k - 1], links, rechts, snap(), v.vertauschungen, v.reduktionen))
            k = max(k - 1, 1)
    v.basis = b
    return v
