"""Unabhängiger Rechenweg für die Tests (DEMO-PLAYBOOK §12): Brüche statt ganzer Zahlen, Lehrbuch-LLL mit neu gerechnetem Gram-Schmidt,
Kastenaufzählung über die Inverse (Cauchy-Schwarz), Knotenzählung nach der Definition über die Projektion. Importiert nichts aus der Demo.

Herkunft: die Hilfen des Handbeispiel-Skripts `gitter-planung/handbeispiele_02.py` und `handbeispiele_03.py` (dort gegen die Pläne geprüft)."""

import itertools
import math
from fractions import Fraction as F


def dot(u, v):
    return sum(a * b for a, b in zip(u, v))


def gs(B):
    """Exaktes Gram-Schmidt: (mu, ‖b*‖², b*)."""
    n = len(B)
    Bs, mu, nr = [], [[F(0)] * n for _ in range(n)], []
    for i in range(n):
        v = [F(x) for x in B[i]]
        for j in range(i):
            mu[i][j] = sum(F(x) * y for x, y in zip(B[i], Bs[j])) / nr[j]
            v = [x - mu[i][j] * y for x, y in zip(v, Bs[j])]
        Bs.append(v)
        nr.append(sum(x * x for x in v))
    return mu, nr, Bs


def is_reduced(B, delta):
    """Reduziert nach Definition: |mu| ≤ 1/2 und ‖b*_k‖² ≥ (δ − mu²_{k,k−1})·‖b*_{k−1}‖²."""
    mu, nr, _ = gs(B)
    n = len(B)
    if any(abs(mu[i][j]) > F(1, 2) for i in range(n) for j in range(i)):
        return False
    return all(nr[k] >= (delta - mu[k][k - 1] ** 2) * nr[k - 1] for k in range(1, n))


def is_size_reduced(B):
    mu, _, _ = gs(B)
    n = len(B)
    return all(abs(mu[i][j]) <= F(1, 2) for i in range(n) for j in range(i))


def lll_text(B, delta, trace=None):
    """Lehrbuch-LLL mit Brüchen, Gram-Schmidt bei jedem Schritt neu. Reihenfolge wie bei Cohen: erst (k, k−1) größenreduzieren, Lovász prüfen;
    bei Erfüllung die übrigen j. Rückgabe (Basis, Vertauschungen, Größenreduktionen)."""
    B = [list(r) for r in B]
    n = len(B)
    k, sw, rd = 1, 0, 0

    def red(k, j):
        nonlocal rd
        mu, _, _ = gs(B)
        q = math.floor(mu[k][j] + F(1, 2)) if abs(mu[k][j]) > F(1, 2) else 0
        if q:
            B[k] = [x - q * y for x, y in zip(B[k], B[j])]
            rd += 1
            if trace is not None:
                trace.append(("red", k + 1, j + 1, int(q)))

    while k < n:
        red(k, k - 1)
        mu, nr, _ = gs(B)
        if nr[k] >= (delta - mu[k][k - 1] ** 2) * nr[k - 1]:
            for j in range(k - 2, -1, -1):
                red(k, j)
            k += 1
        else:
            B[k], B[k - 1] = B[k - 1], B[k]
            sw += 1
            if trace is not None:
                trace.append(("swap", k + 1))
            k = max(k - 1, 1)
    return B, sw, rd


def inverse(B):
    n = len(B)
    M = [[F(B[i][j]) for j in range(n)] + [F(int(i == j)) for j in range(n)] for i in range(n)]
    for c in range(n):
        piv = next(r for r in range(c, n) if M[r][c] != 0)
        M[c], M[piv] = M[piv], M[c]
        pv = M[c][c]
        M[c] = [x / pv for x in M[c]]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c]
                M[r] = [a - f * b for a, b in zip(M[r], M[c])]
    return [row[n:] for row in M]


def det(B):
    n = len(B)
    M = [[F(x) for x in r] for r in B]
    d = F(1)
    for c in range(n):
        piv = next((r for r in range(c, n) if M[r][c] != 0), None)
        if piv is None:
            return F(0)
        if piv != c:
            M[c], M[piv] = M[piv], M[c]
            d = -d
        d *= M[c][c]
        for r in range(c + 1, n):
            f = M[r][c] / M[c][c]
            M[r] = [a - f * b for a, b in zip(M[r], M[c])]
    return d


def transform_ok(Bnew, Bold):
    """Bnew = T·Bold mit ganzzahligem T und det T = ±1 (gleiches Gitter); nur für quadratische Basen."""
    Bi = inverse(Bold)
    n = len(Bold)
    T = [[sum(F(Bnew[i][k]) * Bi[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
    return all(x.denominator == 1 for r in T for x in r) and abs(det(T)) == 1


def lagrange(b1, b2):
    """Lagrange/Gauß-Reduktion in 2D (ganzzahlig): |b1| ≤ |b2|, |mu| ≤ 1/2."""
    n1, n2 = dot(b1, b1), dot(b2, b2)
    while True:
        if n1 > n2:
            b1, b2, n1, n2 = b2, b1, n2, n1
        m = (2 * dot(b1, b2) + n1) // (2 * n1)
        if m == 0:
            return b1, b2
        b2 = [x - m * y for x, y in zip(b2, b1)]
        n2 = dot(b2, b2)


def points_within(B, R2, target=None):
    """Alle Gitterpunkte x·B (x ganzzahlig) mit Abstand² ≤ R2 zum Ziel (None = Nullpunkt, dann auch x = 0), über einen Koeffizientenkasten
    aus der Inversen: x = v·B⁻¹, |x_i − t_i| ≤ R·sqrt(Σ_j (B⁻¹)_ji²) (Cauchy-Schwarz). Nur quadratische Basen. Rückgabe {x: Abstand²}."""
    n = len(B)
    Bi = inverse(B)
    if target is None:
        T = [F(0)] * n
    else:
        T = [F(t) for t in target]
    x0 = [sum(T[c] * Bi[c][i] for c in range(n)) for i in range(n)]
    rng = []
    for i in range(n):
        s = sum(Bi[j][i] ** 2 for j in range(n))
        w = math.isqrt(math.ceil(F(R2) * s)) + 1
        rng.append(range(math.floor(x0[i]) - w, math.ceil(x0[i]) + w + 1))
    out = {}
    for x in itertools.product(*rng):
        v = [sum(x[r] * B[r][c] for r in range(n)) for c in range(n)]
        d2 = sum((F(v[c]) - T[c]) ** 2 for c in range(n))
        if d2 <= R2:
            out[x] = d2
    return out


def tree_counts_by_definition(B, R2, target=None):
    """Knoten je Ebene nach der Definition: Ebene k = Teilvektoren (x_k … x_{n−1}) mit |π_k(Σ x_i b_i − t)|² ≤ R2, π_k = Projektion auf das
    orthogonale Komplement von b_0 … b_{k−1}. Ohne Ziel nur die obere Hälfte (erste von oben nichtverschwindende Koordinate > 0), der
    Nullteilvektor zählt mit. Rückgabe Liste je Ebene (Index 0 = Blätter). Quadratische Basen."""
    n = len(B)
    _, r, bs = gs(B)
    m = len(B[0])
    T = [F(0)] * m if target is None else [F(t) for t in target]

    def proj(v, k):
        v = [F(c) for c in v]
        for j in range(k):
            f = sum(v[c] * bs[j][c] for c in range(m)) / r[j]
            v = [v[c] - f * bs[j][c] for c in range(m)]
        return v

    counts = []
    for k in range(n):
        pb = [proj(B[i], k) for i in range(k, n)]
        pt = proj(T, k)
        dim = len(pb)
        g = [[sum(pb[i][c] * pb[j][c] for c in range(m)) for j in range(dim)] for i in range(dim)]
        gi = inverse(g)
        rhs = [sum(pb[i][c] * pt[c] for c in range(m)) for i in range(dim)]
        x0 = [sum(gi[i][j] * rhs[j] for j in range(dim)) for i in range(dim)]
        rngs = []
        for j in range(dim):
            w = math.isqrt(math.ceil(F(R2) * gi[j][j])) + 1
            rngs.append(range(math.floor(x0[j]) - w, math.ceil(x0[j]) + w + 1))
        cnt = 0
        for xs in itertools.product(*rngs):
            if target is None:
                first = next((c for c in xs[::-1] if c != 0), 0)
                if first < 0:
                    continue
            v = [sum(xs[i] * pb[i][c] for i in range(dim)) - pt[c] for c in range(m)]
            if sum(c * c for c in v) <= R2:
                cnt += 1
        counts.append(cnt)
    return counts


def lcg_dual(a, m, t):
    """Basis des dualen Gitters eines Kongruenzgenerators: (m, 0, …), (−aⁱ mod m, …, 1 an Stelle i, …), erste Spalte zentriert."""
    B = [[m] + [0] * (t - 1)]
    for i in range(1, t):
        row = [(-pow(a, i, m)) % m] + [0] * (t - 1)
        row[i] = 1
        B.append(row)
    out = [B[0]]
    for r in B[1:]:
        r = r[:]
        x = r[0] % m
        r[0] = x - m if x > m // 2 else x
        out.append(r)
    return out


def dual_basis(a, m, t):
    """Wie lcg_dual, aber die erste Spalte nicht zentriert: (−aⁱ mod m) in 0 … m−1 (so zählt Handbeispiel 3 der Linie)."""
    B = [[m] + [0] * (t - 1)]
    for i in range(1, t):
        row = [(-pow(a, i, m)) % m] + [0] * (t - 1)
        row[i] = 1
        B.append(row)
    return B


def obere_haelfte(x):
    """Erste von oben (höchster Index) nichtverschwindende Koordinate positiv; der Nullvektor zählt nicht."""
    for c in reversed(x):
        if c != 0:
            return c > 0
    return False
