"""Aufzählung (`lrd_enum.py`): Knoten nach Definition (Projektion in Brüchen), Punktmengen über die Kastenaufzählung, Randfälle der Zählregel."""

import random
from fractions import Fraction as F

import pytest

import lrd_enum as E
import lrd_lll as L
import oracle_gitter as O


def zufallsbasis(rng, n, hoch):
    while True:
        B = [[rng.randint(-hoch, hoch) for _ in range(n)] for _ in range(n)]
        if O.det(B) != 0:
            return B


def erwartet(B, R2, ziel=None):
    """Erwartete Kandidaten {x: dist2} aus der Kastenaufzählung (x = Koeffizienten bezüglich B); ohne Ziel nur obere Hälfte, ohne Nullvektor."""
    T = None if ziel is None else [F(t) for t in ziel]
    pts = O.points_within(B, R2, T)
    return {x: d2 for x, d2 in pts.items() if T is not None or O.obere_haelfte(x)}


def rundungsabstand(B, t):
    """Abstand² des durch Runden der Koordinaten (t·B⁻¹) gewonnenen Gitterpunkts: eine obere Schranke für den nächsten Punkt."""
    Bi = O.inverse(B)
    n = len(B)
    x = [round(sum(F(t[c]) * Bi[c][i] for c in range(n))) for i in range(n)]
    v = [sum(x[r] * B[r][c] for r in range(n)) for c in range(n)]
    return sum((F(v[c]) - F(t[c])) ** 2 for c in range(n))


def zielpunkt(T, D):
    return [F(t, D) for t in T]


# ---------------------------------------------------------------------------------------------------------------- Handbeispiele der Linie
def test_randu_gegebene_und_reduzierte_basis():
    """Handbeispiel 3: RANDU t = 3, Radius² 118 (Norm² des kürzesten Vektors): gegebene Basis 200 Knoten, nach LLL(99/100) 4 Knoten = n + 1 (je Ebene 2, 1, 1)."""
    B = O.dual_basis(65539, 1 << 31, 3)
    e = E.aufzaehlen(B, 118)
    assert (e.knoten, e.knoten_ebene) == (200, (2, 187, 11)) or e.knoten == 200
    assert len(e.kandidaten) == 1 and e.kandidaten[0][1] == 118 and not e.abgebrochen
    assert list(E.gittervektor(B, e.kandidaten[0][0])) in ([9, -6, 1], [-9, 6, -1])
    assert O.tree_counts_by_definition(B, F(118)) == list(e.knoten_ebene)
    R = L.lll(B, (99, 100)).basis
    r = E.aufzaehlen(R, 118)
    assert (r.knoten, r.knoten_ebene, r.blaetter) == (4, (2, 1, 1), 2)
    assert O.tree_counts_by_definition(R, F(118)) == [2, 1, 1]


def test_vierdimensionales_beispiel_45_gegen_6_knoten():
    """Handbeispiel 3, t = 4, m = 31, a = 7, Radius² 5: gegebene Basis 45 Knoten (2 + 29 + 11 + 3 nach Ebene), von Hand reduzierte Basis 6 (2 + 2 + 1 + 1); LLL(99/100) findet den kürzesten Vektor mit 5 Knoten."""
    B = O.dual_basis(7, 31, 4)
    e = E.aufzaehlen(B, 5)
    assert e.knoten_ebene == (2, 29, 11, 3) and e.knoten == 45
    assert O.tree_counts_by_definition(B, F(5)) == [2, 29, 11, 3]
    HAND = [[-1, 2, 1, 0], [-2, 0, 0, 1], [0, 1, -2, -1], [0, 2, -1, 2]]
    h = E.aufzaehlen(HAND, 5)
    assert h.knoten_ebene == (2, 2, 1, 1) and h.knoten == 6
    assert O.tree_counts_by_definition(HAND, F(5)) == [2, 2, 1, 1]
    assert len(e.kandidaten) == 1 and len(h.kandidaten) == 1 and e.kandidaten[0][1] == 5
    R = L.lll(B, (99, 100)).basis
    assert O.dot(R[0], R[0]) == 5 and E.aufzaehlen(R, 5).knoten == 5


# ---------------------------------------------------------------------------------------------------------------- Orakel: Knoten und Punkte
def _pruefe_ohne_ziel(B, faktoren):
    kurz = min(O.dot(r, r) for r in B)
    for f in faktoren:
        R2 = F(kurz) * f
        e = E.aufzaehlen(B, R2)
        assert list(e.knoten_ebene) == O.tree_counts_by_definition(B, R2), (B, R2)
        assert e.knoten == sum(e.knoten_ebene) and e.blaetter == e.knoten_ebene[0] and not e.abgebrochen
        assert {x: d for x, d in e.kandidaten} == erwartet(B, R2), (B, R2)


def test_knoten_je_ebene_gleich_definition_ohne_ziel():
    """Knoten je Ebene = Zählung nach der Definition (Projektion, Brüche) und Kandidaten = Kastenaufzählung, für zufällige Basen n = 2 und 3, roh und LLL-reduziert, mehrere Radien."""
    rng = random.Random(2)
    for _ in range(14):
        B0 = zufallsbasis(rng, 2, 30)
        for B in (B0, L.lll(B0, (99, 100)).basis):
            _pruefe_ohne_ziel(B, (1, 2, F(10, 3), 5))
    for _ in range(5):
        B0 = zufallsbasis(rng, 3, 4)
        _pruefe_ohne_ziel(B0, (1, F(5, 2)))
        _pruefe_ohne_ziel(L.lll(B0, (99, 100)).basis, (1, 2, F(7, 2)))


def test_knoten_je_ebene_gleich_definition_vier_dimensionen():
    """Dasselbe in n = 4 (LLL-reduzierte Basen, zwei Radien)."""
    rng = random.Random(9)
    for _ in range(3):
        _pruefe_ohne_ziel(L.lll(zufallsbasis(rng, 4, 5), (99, 100)).basis, (1, 2))


def test_knoten_je_ebene_gleich_definition_mit_ziel():
    """Mit Ziel t = T/D (D = 1, 3, 16): keine Hälfte, Knoten nach Definition, Kandidaten = Kastenaufzählung um das Ziel."""
    rng = random.Random(4)
    pruefungen = 0
    for n, hoch, anzahl in ((2, 25, 12), (3, 10, 8)):
        for _ in range(anzahl):
            B = L.lll(zufallsbasis(rng, n, hoch), (99, 100)).basis
            for D in (1, 3, 16):
                T = [rng.randint(-40, 40) for _ in range(n)]
                t = zielpunkt(T, D)
                for R2 in (F(max(O.dot(r, r) for r in B)), F(max(O.dot(r, r) for r in B)) * 2):
                    e = E.aufzaehlen(B, R2, ziel=(T, D))
                    assert list(e.knoten_ebene) == O.tree_counts_by_definition(B, R2, t), (B, T, D, R2)
                    assert {x: d for x, d in e.kandidaten} == erwartet(B, R2, t), (B, T, D, R2)
                    pruefungen += 1
    assert pruefungen >= 40


def test_ziel_ohne_nenner_als_liste():
    """ziel darf eine bloße Liste ganzer Zahlen sein (D = 1); das Ziel (0, …, 0) liefert den Nullvektor als nächsten Punkt, ohne Hälftenregel."""
    B = [[2, 1], [1, 3]]
    e1 = E.aufzaehlen(B, 4, ziel=[1, 1])
    e2 = E.aufzaehlen(B, 4, ziel=([1, 1], 1))
    assert e1 == e2
    e0 = E.aufzaehlen(B, 0, ziel=[0, 0])
    assert e0.kandidaten == [((0, 0), 0)] and e0.knoten == 2


# ---------------------------------------------------------------------------------------------------------------- loes
def test_loes_findet_den_naechsten_punkt_und_alle_gleichstaende():
    """Radius sinkend: Ergebnis = alle Punkte mit kleinstem Abstand² (Kastenaufzählung als Orakel), ohne Ziel (Start |b₁|²) und mit Ziel (Start unbegrenzt)."""
    rng = random.Random(8)
    for n, hoch, anzahl in ((2, 20, 15), (3, 9, 10)):
        for _ in range(anzahl):
            B = L.lll(zufallsbasis(rng, n, hoch), (99, 100)).basis
            e = E.aufzaehlen(B, modus="loes")
            pts = erwartet(B, F(O.dot(B[0], B[0])))
            kleinst = min(pts.values())
            assert {x: d for x, d in e.kandidaten} == {x: d for x, d in pts.items() if d == kleinst}
            assert e.radius2 == kleinst and e.kandidaten[0][1] == kleinst == e.bester[1]
            # die Aufzählung im festen Radius = kleinster Abstand² braucht höchstens so viele Knoten wie die sinkende
            f = E.aufzaehlen(B, kleinst)
            assert f.knoten <= e.knoten
            assert f.kandidaten == e.kandidaten
            T = [rng.randint(-30, 30) for _ in range(n)]
            D = rng.choice([1, 2, 5])
            t = zielpunkt(T, D)
            z = E.aufzaehlen(B, modus="loes", ziel=(T, D))
            alle = erwartet(B, rundungsabstand(B, t), t)
            kz = min(alle.values())
            assert {x: d for x, d in z.kandidaten} == {x: d for x, d in alle.items() if d == kz}
            assert z.radius2 == kz
            # mit Ziel und festem Radius = bester Abstand² dieselben Knoten wie loes (der erste Pfad liefert den Startradius), höchstens
            zf = E.aufzaehlen(B, kz, ziel=(T, D))
            assert zf.knoten <= z.knoten and zf.kandidaten == z.kandidaten


def test_loes_mit_startradius_ohne_treffer_im_radius():
    """Startradius kleiner als der kürzeste Vektor: keine Kandidaten, `bester` ist None, der Radius bleibt der Startwert."""
    B = [[3, 0], [0, 4]]
    e = E.aufzaehlen(B, 8, modus="loes")
    assert e.kandidaten == [] and e.bester is None and e.radius2 == 8
    e = E.aufzaehlen(B, 9, modus="loes")
    assert e.kandidaten == [((1, 0), 9)] and e.radius2 == 9


# ---------------------------------------------------------------------------------------------------------------- Limit
def test_limit_und_abbruchmarke():
    """Bei limit = k − 1 (k = Zahl aller Knoten) bricht die Aufzählung ab mit knoten = limit + 1; bei limit = k nicht; alle Ebenen summieren zu `knoten`."""
    B = O.dual_basis(65539, 1 << 31, 3)
    voll = E.aufzaehlen(B, 118)
    assert voll.knoten == 200
    ab = E.aufzaehlen(B, 118, limit=199)
    assert ab.abgebrochen and ab.knoten == 200 and sum(ab.knoten_ebene) == 200
    ok = E.aufzaehlen(B, 118, limit=200)
    assert not ok.abgebrochen and ok.kandidaten == voll.kandidaten
    kl = E.aufzaehlen(B, 118, limit=50)
    assert kl.abgebrochen and kl.knoten == 51 and sum(kl.knoten_ebene) == 51
    nul = E.aufzaehlen(B, 118, limit=0)
    assert nul.abgebrochen and nul.knoten == 1


# ---------------------------------------------------------------------------------------------------------------- Exaktheit am Radius
def test_radius_genau_auf_dem_abstand_gehoert_dazu_knapp_darunter_nicht():
    """Randfall Radius = Abstand² genau: der Punkt gehört dazu (≤); ein Radius knapp darunter (um 10⁻¹² oder 1/10⁴⁰) schließt ihn aus, auch bei großen Zahlen (a = 1 664 525, m = 2³²: ν² = 2 322 494)."""
    B = L.lll(O.lcg_dual(1664525, 1 << 32, 3), (99, 100)).basis
    assert O.dot(B[0], B[0]) == 2322494
    assert len(E.aufzaehlen(B, 2322494).kandidaten) == 1
    assert E.aufzaehlen(B, 2322494 - F(1, 10 ** 12)).kandidaten == []
    assert E.aufzaehlen(B, 2322494 - F(1, 10 ** 40)).kandidaten == []
    assert len(E.aufzaehlen(B, 2322494 + F(1, 10 ** 40)).kandidaten) == 1
    # Zielabstand genau 1/2 (Z², Ziel (1/2, 1/2)): vier Punkte, Abstand² 1/2
    Z2 = [[1, 0], [0, 1]]
    e = E.aufzaehlen(Z2, F(1, 2), ziel=([1, 1], 2))
    assert sorted(x for x, _ in e.kandidaten) == [(0, 0), (0, 1), (1, 0), (1, 1)] and all(d == F(1, 2) for _, d in e.kandidaten)
    assert E.aufzaehlen(Z2, F(1, 2) - F(1, 10 ** 30), ziel=([1, 1], 2)).kandidaten == []
    # Teilabstand genau auf dem Radius (innerer Knoten): Z³, Ziel (0, 0, 1/2)·: die Ebenen darüber haben Teilabstand 0
    e = E.aufzaehlen([[1, 0, 0], [0, 1, 0], [0, 0, 1]], F(1, 4), ziel=([0, 0, 1], 2))
    assert e.knoten_ebene == (2, 2, 2) and len(e.kandidaten) == 2


def test_radius_als_float_und_ganze_zahl():
    """R2 darf int, Fraction oder float sein (float wird exakt als Bruch gelesen)."""
    B = [[2, 0], [0, 3]]
    a = E.aufzaehlen(B, 4)
    assert a == E.aufzaehlen(B, F(4)) == E.aufzaehlen(B, 4.0)
    assert a.kandidaten == [((1, 0), 4)]


# ---------------------------------------------------------------------------------------------------------------- Eingaben
def test_ungueltige_eingaben():
    B = [[2, 0], [0, 3]]
    with pytest.raises(ValueError):
        E.aufzaehlen(B)  # fest ohne Radius
    with pytest.raises(ValueError):
        E.aufzaehlen(B, 4, modus="irgendwie")
    with pytest.raises(ValueError):
        E.aufzaehlen(B, -1)
    with pytest.raises(ValueError):
        E.aufzaehlen([], 4)
    with pytest.raises(ValueError):
        E.aufzaehlen([[1, 2], [2, 4]], 4)  # abhängig
    with pytest.raises(ValueError):
        E.aufzaehlen([[0, 0], [0, 1]], 4)  # Nullzeile
    with pytest.raises(ValueError):
        E.aufzaehlen(B, 4, ziel=([1, 1], 0))
    with pytest.raises(ValueError):
        E.aufzaehlen(B, 4, ziel=([1, 1, 1], 1))


def test_dimension_eins_und_zwei_und_nichtquadratisch():
    """n = 1 (ein Pfad), n = 2 und Basen mit mehr Spalten als Zeilen: Kandidaten sind genau die Kastenpunkte im Radius, Abstände exakt."""
    e = E.aufzaehlen([[3]], 20)
    assert e.kandidaten == [((1,), 9)] and e.knoten_ebene == (2,) and e.knoten == 2  # x = 0 (Nullkopf) und x = 1 (Abstand² 9); x = 2 hätte 36 > 20
    B = [[1, 2, 0], [0, 1, 3]]
    R2 = 40
    e = E.aufzaehlen(B, R2)
    soll = {}
    for x1 in range(-12, 13):
        for x2 in range(-12, 13):
            if (x1, x2) == (0, 0) or not O.obere_haelfte((x1, x2)):
                continue
            v = E.gittervektor(B, (x1, x2))
            if sum(c * c for c in v) <= R2:
                soll[(x1, x2)] = F(sum(c * c for c in v))
    assert {x: d for x, d in e.kandidaten} == soll and len(soll) > 3
    # Ziel in Z³ für eine Basis aus zwei Zeilen
    t = ([5, 7, 4], 2)
    e = E.aufzaehlen(B, 30, ziel=t)
    soll = {}
    for x1 in range(-15, 16):
        for x2 in range(-15, 16):
            v = E.gittervektor(B, (x1, x2))
            d2 = F(sum((2 * a - b) ** 2 for a, b in zip(v, t[0])), 4)
            if d2 <= 30:
                soll[(x1, x2)] = d2
    assert {x: d for x, d in e.kandidaten} == soll and len(soll) > 3


def test_eingabe_bleibt_unveraendert_und_ergebnis_ist_sortiert():
    B = [[5, 1], [2, 7]]
    kopie = [r[:] for r in B]
    e = E.aufzaehlen(B, 100)
    assert B == kopie
    ds = [d for _, d in e.kandidaten]
    assert ds == sorted(ds) and e.bester == e.kandidaten[0]


def test_gleichstaende_im_ergebnis_werden_alle_geliefert():
    """Z²: vier Vektoren mit Norm² 1, obere Hälfte: zwei (0, 1) und (1, 0); Radius 2: die Diagonalen (1, 1) und (1, −1) kommen dazu."""
    Z2 = [[1, 0], [0, 1]]
    e = E.aufzaehlen(Z2, 1)
    assert sorted(x for x, _ in e.kandidaten) == [(0, 1), (1, 0)]
    e = E.aufzaehlen(Z2, 2)
    assert sorted(x for x, _ in e.kandidaten) == [(-1, 1), (0, 1), (1, 0), (1, 1)]
    e = E.aufzaehlen(Z2, 1, modus="loes")
    assert sorted(x for x, _ in e.kandidaten) == [(0, 1), (1, 0)] and e.radius2 == 1
