"""Instanzen der Demo: die vier Gitterfamilien (Q, D, Z, P), das duale Gitter eines Kongruenzgenerators (Spektraltest) und die Voreinstellungsbasen.

Alles erfunden und ganzzahlig, gewürfelt nur mit SplitMix64 (`lrd_rng.py`). **Gitter** = Menge aller ganzzahligen Kombinationen der Zeilen einer Basis.
Eine Basis ist eine Liste von Zeilen (Listen ganzer Zahlen).

* **Q**: zufälliges q-näres Gitter mit q = 65521, k = ⌊n/2⌋, Basis in Hermite-Form: Zeilen [q·I_k | 0] und [H | I_{n−k}], H zufällig modulo q. Determinante q^k.
* **D**: dasselbe mit q = 257.
* **Z**: Zⁿ in zufällig unimodular verdrehter Basis (Gegenfall: der kürzeste Vektor ist ein Einheitsvektor).
* **P**: q-näres Gitter mit q = 1021 und eingepflanztem kurzem Vektor aus {−1, 0, 1} (Gegenfall).
"""

from lrd_rng import SplitMix64

Q_GROSS, Q_KLEIN, Q_PLANT = 65521, 257, 1021
FAMILIEN = ("Q", "D", "Z", "P")
FAMILIEN_NAMEN = {
    "Q": "Q: q-näres Gitter, q = 65521",
    "D": "D: q-näres Gitter, q = 257",
    "Z": "Z: Zⁿ, zufällig verdreht (Gegenfall)",
    "P": "P: q = 1021 mit eingepflanztem kurzem Vektor (Gegenfall)",
}
MESS_BASIS = 10_200_000  # Mess-Seeds dieses Stücks (ZUSCHNITT §8.2: 10 000 000 + 100 000·k mit k = 2)


def seed_mess(serie, familie, n, nr):
    """Eindeutiger Mess-Seed: serie 0 bis 4 (je 20 000), Familie (je 5 000), n bis 40 (je 100), Instanz nr < 100."""
    return MESS_BASIS + serie * 20_000 + FAMILIEN.index(familie) * 5_000 + n * 100 + nr


def seed_gleitkomma(t, bits, nr):
    """Mess-Seed der Gleitkomma-Zellen (Serie 3 und 4 des Stücks): t in {3, 6, 10}, bits ≤ 180, nr < 50."""
    return MESS_BASIS + 70_000 + {3: 0, 6: 9_000, 10: 18_000}[t] + bits * 50 + nr


def seed_multiplikator(k):
    """Mess-Seed des k-ten zufälligen Multiplikators (Serie 1 des Stücks, k < 1000)."""
    return MESS_BASIS + 20_000 + k


def zufallsmultiplikator(k, m=1 << 31):
    """Der k-te zufällige ungerade Multiplikator (a ≥ 3) modulo m."""
    return (SplitMix64(seed_multiplikator(k)).below(m - 3) | 1) + 2


def qary_basis(n, k, q, rng):
    """q-näres Gitter in Hermite-Form: k Zeilen q·e_i, dazu n−k Zeilen (H_i | e_{k+i}) mit zufälligem H modulo q."""
    B = []
    for i in range(k):
        row = [0] * n
        row[i] = q
        B.append(row)
    for i in range(n - k):
        row = [rng.below(q) for _ in range(k)] + [0] * (n - k)
        row[k + i] = 1
        B.append(row)
    return B


def planted_basis(n, k, q, rng):
    """q-näres Gitter mit eingepflanztem kurzem Vektor s (Einträge −1, 0, 1, mit s₂[0] = 1): s liegt im Gitter."""
    m = n - k
    s2 = [1] + [rng.below(3) - 1 for _ in range(m - 1)]
    s1 = [rng.below(3) - 1 for _ in range(k)]
    H = [[rng.below(q) for _ in range(k)] for _ in range(m)]
    for j in range(k):
        acc = sum(s2[i] * H[i][j] for i in range(1, m))
        H[0][j] = (s1[j] - acc) % q
    B = []
    for i in range(k):
        row = [0] * n
        row[i] = q
        B.append(row)
    for i in range(m):
        row = H[i][:] + [0] * m
        row[k + i] = 1
        B.append(row)
    return B


def verdrehen(B, rng, ops, mult=2):
    """Zufällige unimodulare Zeilenoperationen (ein Vielfaches einer Zeile zu einer anderen addieren, gelegentlich vertauschen)."""
    B = [r[:] for r in B]
    n = len(B)
    for _ in range(ops):
        i = rng.below(n)
        j = rng.below(n)
        if i == j:
            continue
        c = rng.below(2 * mult + 1) - mult
        if c == 0:
            c = 1
        B[i] = [x + c * y for x, y in zip(B[i], B[j])]
        if rng.below(4) == 0:
            B[i], B[j] = B[j], B[i]
    return B


def einheitsbasis(n):
    return [[1 if i == j else 0 for j in range(n)] for i in range(n)]


def determinante(familie, n):
    """|Determinante| der Basis der Familie (bekannt aus dem Bau: q^k bzw. 1)."""
    k = n // 2
    return {"Q": Q_GROSS ** k, "D": Q_KLEIN ** k, "Z": 1, "P": Q_PLANT ** k}[familie]


def instanz(familie, n, seed):
    """Basis der Familie in Dimension n (n ≥ 2) aus dem Zufalls-Seed `seed`."""
    if familie not in FAMILIEN:
        raise ValueError(f"unbekannte Familie {familie!r}")
    if n < 2:
        raise ValueError("n muss mindestens 2 sein")
    rng = SplitMix64(seed)
    k = n // 2
    if familie == "Q":
        return qary_basis(n, k, Q_GROSS, rng)
    if familie == "D":
        return qary_basis(n, k, Q_KLEIN, rng)
    if familie == "P":
        return planted_basis(n, k, Q_PLANT, rng)
    return verdrehen(einheitsbasis(n), rng, 6 * n)


def spektral_basis(a, m, t):
    """Basis des dualen Gitters L*_t(a, m) = {s : s₁ + s₂·a + … + s_t·a^(t−1) ≡ 0 (mod m)}: (m, 0, …), (−aⁱ mod m, …, 1 an Stelle i+1, …),
    erste Spalte auf den Bereich (−m/2, m/2] zentriert. Determinante m. ν_t² = ‖kürzester Vektor‖² (Spektraltest)."""
    if t < 2:
        raise ValueError("t muss mindestens 2 sein")
    B = [[m] + [0] * (t - 1)]
    for i in range(1, t):
        x = (-pow(a, i, m)) % m
        row = [x - m if x > m // 2 else x] + [0] * (t - 1)
        row[i] = 1
        B.append(row)
    return B


def generator_basis_bits(t, bits, seed):
    """Spektraltest-Gitter eines zufälligen ungeraden Multiplikators a modulo 2^bits (für den Gleitkomma-Reiter)."""
    m = 1 << bits
    a = (SplitMix64(seed).below(m - 3) | 1) + 2
    return spektral_basis(a, m, t)


# --- Voreinstellungsbasen (von Hand nachgerechnet, siehe README und tests/test_handbeispiele.py) ---------------------------------------
BASIS_A = [[1, 1, 1], [-1, 0, 2], [3, 5, 6]]                  # 3D, δ = 3/4: 2 Vertauschungen, 3 Größenreduktionen
BASIS_B = [[200, 0], [100, 142]]                                # 2D: schon reduziert (δ = 3/4), aber nicht kürzester Vektor
BASIS_G = [[12, -12, -10], [-6, 15, -6], [9, 9, 0]]            # 3D: schon reduziert (δ = 3/4), b₁ 1,55-mal zu lang
RANDU = (65539, 1 << 31)
