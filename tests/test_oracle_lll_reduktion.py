"""Orakel-Test lll-reduktion-demo: die Kernroutinen gegen einen unabhängigen Rechenweg in Brüchen (`oracle_gitter.py`).

Orakel 1: Reduziertheit nach Definition in Brüchen, exaktes Gram-Schmidt mit neu gerechneter Orthogonalisierung, Gleichheit der Gitter über die
Determinante der Transformation (±1). Orakel 2: Lehrbuch-LLL in Brüchen (`oracle_gitter.lll_text`) gegen die ganzzahlige Fassung `lrd_lll.py`.
Orakel 3: Kastenaufzählung über die Inverse gegen `lrd_enum.py`. Die eigentliche Breite steht in `test_lll.py` und `test_enum.py`; hier die
Zusammenfassung über feste Zufallsstände (range(40)), die das Orakel-Werkzeug als Orakel-Test erkennt."""

import random
from fractions import Fraction as F

import lrd_enum as E
import lrd_lll as L
import oracle_gitter as O

DELTAS = [(1, 2), (3, 4), (9, 10), (99, 100), (1, 1)]


def _basis(rng, n, hoch):
    while True:
        B = [[rng.randint(-hoch, hoch) for _ in range(n)] for _ in range(n)]
        if O.det(B) != 0:
            return B


def test_lll_ausgabe_ist_reduziert_gleiches_gitter_und_gleich_dem_lehrbuch():
    rng = random.Random(2024)
    for seed in range(40):
        n = 2 + seed % 4
        B = _basis(rng, n, 25)
        dl = DELTAS[seed % len(DELTAS)]
        e = L.lll(B, dl)
        d = F(*dl)
        assert O.is_reduced(e.basis, d), (B, dl)
        assert O.transform_ok(e.basis, B), (B, dl)
        # Lehrbuch in Brüchen: gleiche Ausgabe, gleiche Zähler (die zweite Fassung ist nach Cohen die gleiche Rechnung)
        basis, sw, rd = O.lll_text(B, d)
        assert (basis, sw, rd) == (e.basis, e.vertauschungen, e.reduktionen), (B, dl)


def test_aufzaehlung_findet_den_kuerzesten_vektor_wie_das_orakel():
    rng = random.Random(7)
    for seed in range(40):
        n = 2 + seed % 2
        B = _basis(rng, n, 12)
        R2 = int(E.aufzaehlen(B, modus="loes").bester[1])
        punkte = O.points_within(B, R2)
        kleinste = min(d2 for x, d2 in punkte.items() if any(x))
        assert kleinste == R2, (B, R2, kleinste)
