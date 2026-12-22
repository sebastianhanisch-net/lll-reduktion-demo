"""LLL-Kern (`lrd_lll.py`): Orakel ist die Lehrbuch-Fassung mit Brüchen (`oracle_gitter.lll_text`), die Reduziertheit wird nach Definition in Brüchen geprüft."""

import random
from fractions import Fraction as F

import pytest

import lrd_lll as L
import oracle_gitter as O

DELTAS = [(1, 2), (3, 4), (9, 10), (99, 100), (1, 1)]


def zufallsbasis(rng, n, hoch, m=None):
    """Zufällige ganzzahlige Basis (n Zeilen in Z^m), linear unabhängig (geprüft über die Gram-Schmidt-Längen in Brüchen)."""
    m = m or n
    while True:
        B = [[rng.randint(-hoch, hoch) for _ in range(m)] for _ in range(n)]
        if all(x > 0 for x in O.gs(B)[1]):
            return B


def test_handbeispiel_a_zaehler_und_ausgabe():
    """Handbeispiel A (von Hand): (1,1,1), (−1,0,2), (3,5,6), δ = 3/4: 2 Vertauschungen, 3 Größenreduktionen, Ausgabe (0,1,0), (1,0,1), (−1,0,2)."""
    B = [[1, 1, 1], [-1, 0, 2], [3, 5, 6]]
    e = L.lll(B, (3, 4))
    assert e.basis == [[0, 1, 0], [1, 0, 1], [-1, 0, 2]]
    assert (e.vertauschungen, e.reduktionen) == (2, 3)
    assert B == [[1, 1, 1], [-1, 0, 2], [3, 5, 6]]  # Eingabe unverändert


def test_gleich_der_lehrbuchfassung_mit_bruechen():
    """Basis, Vertauschungen und Größenreduktionen sind für zufällige Basen (n ≤ 6) und fünf δ gleich der Lehrbuch-Fassung."""
    rng = random.Random(7)
    for n, hoch, anzahl in ((2, 60, 12), (3, 40, 12), (4, 25, 10), (5, 15, 6), (6, 9, 3)):
        for _ in range(anzahl):
            B = zufallsbasis(rng, n, hoch)
            for dl in DELTAS:
                e = L.lll(B, dl)
                tb, ts, tr = O.lll_text(B, F(*dl))
                assert (e.basis, e.vertauschungen, e.reduktionen) == (tb, ts, tr), (B, dl)


@pytest.mark.parametrize("dl", DELTAS)
def test_ausgabe_reduziert_und_gleiches_gitter(dl):
    """Ausgabe nach Definition reduziert (Brüche), Determinante gleich, ganzzahlige Transformation mit Determinante ±1 (200 Basen, n ≤ 8 verteilt)."""
    rng = random.Random(11 + dl[0])
    for n, anzahl in ((2, 60), (3, 50), (4, 40), (5, 25), (6, 15), (8, 10)):
        for _ in range(anzahl):
            B = zufallsbasis(rng, n, 30 if n <= 4 else 12)
            e = L.lll(B, dl)
            assert O.is_reduced(e.basis, F(*dl)), (B, dl)
            assert abs(O.det(e.basis)) == abs(O.det(B))
            assert O.transform_ok(e.basis, B)


def test_zeilen_mit_mehr_spalten_als_zeilen():
    """Basen in höherer Dimension (n Zeilen in Z^m, m > n): reduziert, und beide Fassungen stimmen überein."""
    rng = random.Random(5)
    for n, m in ((2, 4), (3, 5), (4, 6)):
        for _ in range(10):
            B = zufallsbasis(rng, n, 20, m)
            for dl in ((3, 4), (99, 100)):
                e = L.lll(B, dl)
                assert O.is_reduced(e.basis, F(*dl))
                assert (e.basis, e.vertauschungen, e.reduktionen) == O.lll_text(B, F(*dl))


def test_jede_vertauschung_senkt_die_gram_determinante_um_den_faktor_delta():
    """Potenzialargument: bei jeder Vertauschung gilt d_neu < δ·d_alt (ganzzahlig, ohne Brüche geprüft: q·d_neu < p·d_alt), und die Zahl der Einträge ist die Zahl der Vertauschungen."""
    rng = random.Random(3)
    for n in (3, 5, 7):
        for _ in range(8):
            B = zufallsbasis(rng, n, 30)
            for p, q in DELTAS:
                v = []
                e = L.lll(B, (p, q), verlauf=v)
                assert len(v) == e.vertauschungen
                assert all(q * dn < p * da for _, da, dn in v)


def test_zwei_dimensionen_delta_eins_ist_lagrange():
    """In 2D liefert δ = 1 denselben kürzesten Vektor wie die Lagrange-Gauß-Reduktion (alle 2×2-Basen mit Einträgen in [−4, 4], mit det ≠ 0)."""
    anzahl = 0
    for a in range(-4, 5):
        for b in range(-4, 5):
            for c in range(-4, 5):
                for d in range(-4, 5):
                    if a * d - b * c == 0:
                        continue
                    anzahl += 1
                    x, y = O.lagrange([a, b], [c, d])
                    ziel = min(O.dot(x, x), O.dot(y, y))
                    r = L.lll([[a, b], [c, d]], (1, 1)).basis
                    assert O.dot(r[0], r[0]) == ziel
    assert anzahl > 5000


def test_zwei_dimensionen_verhaeltnis_hoechstens_4_drittel():
    """δ = 3/4: (‖b₁‖/λ₁)² ≤ 4/3 für jede 2×2-Basis (Einträge in [−5, 5]); die Schranke 2^(n−1) = 2 wird in 2D nicht erreicht."""
    groesstes = F(1)
    for a in range(-5, 6):
        for b in range(-5, 6):
            for c in range(-5, 6):
                for d in range(-5, 6):
                    if a * d - b * c == 0:
                        continue
                    x, y = O.lagrange([a, b], [c, d])
                    lam = min(O.dot(x, x), O.dot(y, y))
                    r = L.lll([[a, b], [c, d]], (3, 4)).basis
                    groesstes = max(groesstes, F(O.dot(r[0], r[0]), lam))
    assert groesstes <= F(4, 3)
    assert groesstes > F(5, 4)  # und die Schranke 4/3 ist nahezu scharf (größter Wert in diesem Bereich 45/34 = 1,3235)


def test_rand_faelle_n1_n2_schon_reduziert_und_halber_betrag():
    """n = 1; schon reduzierte Basis bleibt unverändert (0 Vertauschungen, 0 Größenreduktionen); |μ| = 1/2 genau wird nicht gekürzt (Handbeispiel B)."""
    e = L.lll([[5, 0, 0]], (3, 4))
    assert e.basis == [[5, 0, 0]] and (e.vertauschungen, e.reduktionen) == (0, 0)
    B = [[200, 0], [100, 142]]  # μ21 = 1/2 genau, ‖b2*‖² = 20164 ≥ (3/4 − 1/4)·40000
    e = L.lll(B, (3, 4))
    assert e.basis == B and (e.vertauschungen, e.reduktionen) == (0, 0)
    assert O.is_reduced(B, F(3, 4)) and not O.is_reduced(B, F(1))
    e = L.lll(B, (1, 1))
    assert O.dot(e.basis[0], e.basis[0]) == 30164 and e.vertauschungen >= 1
    ident = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    assert L.lll(ident, (99, 100)) == L.LLLErgebnis(ident, 0, 0)


def test_negative_eintraege_und_vorzeichen():
    """Negative Einträge: Ergebnis ist reduziert und gleich der Lehrbuch-Fassung; eine Basis und ihr Negatives haben dieselbe Zähler."""
    B = [[-7, 3, -2], [4, -9, 5], [-1, 6, -8]]
    for dl in ((3, 4), (99, 100)):
        e = L.lll(B, dl)
        assert (e.basis, e.vertauschungen, e.reduktionen) == O.lll_text(B, F(*dl))
        e2 = L.lll([[-x for x in r] for r in B], dl)
        assert (e2.vertauschungen, e2.reduktionen) == (e.vertauschungen, e.reduktionen)


def test_abhaengige_zeilen_und_nullzeile():
    """Lineare Abhängigkeit und Nullzeile (an jeder Stelle) werden als BasisAbhaengig gemeldet, nicht als falsches Ergebnis."""
    for B in ([[0, 0]], [[1, 2], [2, 4]], [[1, 0, 0], [0, 0, 0], [0, 0, 1]], [[1, 0], [0, 1], [1, 1]], [[1, 2, 3], [4, 5, 6], [7, 8, 9]]):
        with pytest.raises(L.BasisAbhaengig):
            L.lll(B, (3, 4))
    with pytest.raises(ValueError):
        L.lll([], (3, 4))


@pytest.mark.parametrize("schlecht", [(1, 4), (1, 5), 0, (6, 5), 2, "1/4", F(1, 4)])
def test_delta_ausserhalb_des_bereichs_wird_abgelehnt(schlecht):
    """δ ≤ 1/4 und δ > 1 werden abgelehnt (die Definition verlangt δ in (1/4, 1])."""
    with pytest.raises(ValueError):
        L.lll([[1, 0], [0, 1]], schlecht)


def test_delta_schreibweisen_und_grenze_eins():
    """δ als Paar, Bruch, Zeichenkette oder float (0,75) gibt dasselbe; δ = 1 ist erlaubt."""
    B = [[1, 1, 1], [-1, 0, 2], [3, 5, 6]]
    ref = L.lll(B, (3, 4))
    for dl in (F(3, 4), "3/4", 0.75, (6, 8)):
        assert L.lll(B, dl) == ref
    assert L.delta_paar(1) == (1, 1) and L.delta_paar("99/100") == (99, 100)
    assert O.is_reduced(L.lll(B, 1).basis, F(1))


def test_groessenreduktion_allein():
    """Nur Größenreduktion: |μ| ≤ 1/2, gleiches Gitter, gleiche b* (Gram-Schmidt-Längen), Reihenfolge der Zeilen bleibt; nach LLL nichts mehr zu tun."""
    rng = random.Random(21)
    for n in (2, 3, 5):
        for _ in range(15):
            B = zufallsbasis(rng, n, 40)
            R = L.groessenreduktion(B)
            assert O.is_size_reduced(R)
            assert O.transform_ok(R, B)
            assert O.gs(R)[1] == O.gs(B)[1]
            assert L.groessenreduktion(R) == R
            red = L.lll(B, (3, 4)).basis
            assert L.groessenreduktion(red) == red
    with pytest.raises(L.BasisAbhaengig):
        L.groessenreduktion([[1, 2], [2, 4]])


def test_generatorgitter_zaehler_der_handbeispiele():
    """Handbeispiel D: RANDU, a = 1 664 525 (m = 2³²), MINSTD in t = 3: 4, 15 und 12 Vertauschungen, kürzester Vektor ‖b₁‖² = 118, 2 322 494, 408 197 (δ = 3/4 und 99/100)."""
    faelle = [(65539, 1 << 31, 118, 4), (1664525, 1 << 32, 2322494, 15), (16807, (1 << 31) - 1, 408197, 12)]
    for a, m, nu2, vert in faelle:
        B = O.lcg_dual(a, m, 3)
        for dl in ((3, 4), (99, 100)):
            e = L.lll(B, dl)
            assert O.dot(e.basis[0], e.basis[0]) == nu2
            assert e.vertauschungen == vert
            assert O.is_reduced(e.basis, F(*dl))
