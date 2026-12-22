"""Schrittansicht (`lrd_schritte.py`) gegen den ganzzahligen Kern (`lrd_lll.py`) und die Prüfer."""

import random
from fractions import Fraction as F

import pytest

import lrd_lll as L
import lrd_schritte as S
import oracle_gitter as O

DELTAS = [(1, 2), (3, 4), (9, 10), (99, 100), (1, 1)]


def zufallsbasis(rng, n, hoch):
    while True:
        B = [[rng.randint(-hoch, hoch) for _ in range(n)] for _ in range(n)]
        if O.det(B) != 0:
            return B


def test_beide_fassungen_gleich():
    """Zweite Fassung (Brüche, Gram-Schmidt je Schritt neu) und ganzzahlige Fassung: gleiche Basis, gleiche Vertauschungen, gleiche Größenreduktionen (200 Basen, n ≤ 5)."""
    rng = random.Random(31)
    anzahl = 0
    for n, hoch, k in ((2, 60, 70), (3, 30, 60), (4, 20, 40), (5, 10, 30)):
        for _ in range(k):
            B = zufallsbasis(rng, n, hoch)
            dl = DELTAS[anzahl % len(DELTAS)]
            anzahl += 1
            v = S.lll_schritte(B, dl)
            e = L.lll(B, dl)
            assert (v.basis, v.vertauschungen, v.reduktionen) == (e.basis, e.vertauschungen, e.reduktionen), (B, dl)
    assert anzahl == 200


def test_spur_ist_widerspruchsfrei():
    """Jede Zeile der Spur: Vertauschung nur bei verletzter Lovász-Zahl (links < rechts), „lovasz_ok“ nur bei links ≥ rechts; Zähler wachsen um 1; die Spur endet mit der Endbasis."""
    rng = random.Random(5)
    for _ in range(25):
        B = zufallsbasis(rng, 3, 15)
        v = S.lll_schritte(B, F(3, 4))
        vert = red = 0
        for s in v.schritte:
            if s.art == "tausch":
                assert s.links < s.rechts
                vert += 1
            elif s.art == "lovasz_ok":
                assert s.links >= s.rechts
            else:
                assert s.q != 0 and abs(s.mu) > F(1, 2)
                red += 1
            assert (s.vertauschungen, s.reduktionen) == (vert, red)
        assert (vert, red) == (v.vertauschungen, v.reduktionen)
        assert [list(r) for r in v.schritte[-1].basis] == v.basis if v.schritte else v.basis == B


def test_ist_reduziert_nach_definition():
    """Handbeispiel B (|μ| = 1/2 genau) ist für δ = 3/4 reduziert, für δ = 1 nicht; jede Verletzung einzeln: |μ| > 1/2 und Lovász."""
    assert S.ist_reduziert([[200, 0], [100, 142]], F(3, 4)) and not S.ist_reduziert([[200, 0], [100, 142]], 1)
    assert not S.ist_reduziert([[1, 0], [3, 1]], F(3, 4))                 # μ21 = 3 > 1/2
    assert not S.ist_reduziert([[10, 0], [0, 1]], F(3, 4))                # Lovász: 1 < 3/4·100
    assert S.ist_reduziert([[1, 0], [0, 1]], F(1)) and S.ist_reduziert([[3]], F(1))
    with pytest.raises(ValueError):
        S.ist_reduziert([[1, 2], [2, 4]], F(3, 4))


def test_gitter_gleich():
    """Gleiches Gitter: unimodulare Umformung ja, Teilgitter und Obergitter nein, andere Zeilenzahl nein, auch in höherer Dimension."""
    B = [[1, 1, 1], [-1, 0, 2], [3, 5, 6]]
    R = L.lll(B, (3, 4)).basis
    assert S.gitter_gleich(B, R) and S.gitter_gleich(R, B)
    assert not S.gitter_gleich(B, [[2, 2, 2], [-1, 0, 2], [3, 5, 6]])       # Teilgitter
    assert not S.gitter_gleich([[2, 0], [0, 2]], [[1, 0], [0, 2]])          # Obergitter
    assert not S.gitter_gleich([[1, 0]], [[1, 0], [0, 1]])
    assert S.gitter_gleich([[1, 2, 0], [0, 1, 3]], [[1, 3, 3], [0, 1, 3]])      # zwei Zeilen in Z³: erste Zeile + zweite, zweite unverändert
    assert not S.gitter_gleich([[1, 2, 0], [0, 1, 3]], [[1, 3, 3], [-1, -1, 3]])  # Determinante der Umformung 2: Teilgitter vom Index 2


def test_delta_pruefung_und_randfaelle():
    for schlecht in (F(1, 4), 0, F(11, 10), (1, 5)):
        with pytest.raises(ValueError):
            S.lll_schritte([[1, 0], [0, 1]], schlecht)
    with pytest.raises(ValueError):
        S.lll_schritte([], F(3, 4))
    with pytest.raises(ValueError):
        S.lll_schritte([[1, 2], [2, 4]], F(3, 4))
    v = S.lll_schritte([[7]], F(3, 4))
    assert v.basis == [[7]] and v.schritte == [] and (v.vertauschungen, v.reduktionen) == (0, 0)
    v = S.lll_schritte([[200, 0], [100, 142]], F(3, 4))   # schon reduziert, |μ| = 1/2 genau: nur ein lovasz_ok, keine Kürzung
    assert [s.art for s in v.schritte] == ["lovasz_ok"] and v.basis == [[200, 0], [100, 142]]
