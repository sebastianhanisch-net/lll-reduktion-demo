"""Die Handbeispiele des Plans als Tests (Handbeispiel A, B, G von Hand nachgerechnet, C die Schranken, D der Spektraltest). Jede Zahl ist ein assert.
Orakel: Brüche (`oracle_gitter`), Kastenaufzählung (Cauchy-Schwarz über die Inverse bzw. ein Kasten über die letzten Koordinaten)."""

import itertools
import math
from fractions import Fraction as F

import numpy as np

import lrd_enum as E
import lrd_evaluation as V
import lrd_instanz as I
import lrd_lll as L
import lrd_schritte as S
import oracle_gitter as O


def box_min(a, m, t, bound2):
    """Alle s mit s₁ + s₂a + … + s_t a^(t−1) ≡ 0 (mod m) und Norm² ≤ bound2: Kasten |s_i| ≤ √bound2 für i ≥ 2, s₁ der zentrierte Rest
    (verlangt m > 2·√bound2). Die letzte Koordinate läuft vektorisiert. Rückgabe (sortierte Vektoren, sortierte Norm²)."""
    R = math.isqrt(bound2)
    assert 2 * R < m
    pa = [pow(a, i, m) for i in range(t)]
    letzte = np.arange(-R, R + 1, dtype=np.int64)
    vecs = []
    for kopf in itertools.product(range(-R, R + 1), repeat=t - 2):
        rest = sum(kopf[i] * pa[i + 1] for i in range(t - 2))
        r = (-(rest + letzte * pa[t - 1])) % m
        s1 = np.where(r > m // 2, r - m, r)
        nrm = s1 * s1 + sum(c * c for c in kopf) + letzte * letzte
        for i in np.nonzero((nrm <= bound2) & (nrm > 0))[0]:
            vecs.append((int(s1[i]),) + tuple(kopf) + (int(letzte[i]),))
    return sorted(vecs), sorted(sum(c * c for c in v) for v in vecs)


def test_a_dreidimensional_von_hand():
    BA = I.BASIS_A
    assert O.det(BA) == -3
    mu, r, _ = O.gs(BA)
    assert r[0] == 3 and mu[1][0] == F(1, 3) and r[1] == F(14, 3)
    assert mu[2][0] == F(14, 3) and mu[2][1] == F(13, 14)
    assert not S.ist_reduziert(BA, F(3, 4))
    v = S.lll_schritte(BA, F(3, 4))
    kurz = [(s.art, s.k, s.j, s.q) for s in v.schritte if s.art != "lovasz_ok"]
    assert kurz == [("groessenreduktion", 3, 2, 1), ("tausch", 3, 0, 0), ("groessenreduktion", 2, 1, 4), ("tausch", 2, 0, 0), ("groessenreduktion", 2, 1, 1)]
    assert v.basis == [[0, 1, 0], [1, 0, 1], [-1, 0, 2]] and (v.vertauschungen, v.reduktionen) == (2, 3)
    e = L.lll(BA, (3, 4))
    assert e.basis == v.basis and (e.vertauschungen, e.reduktionen) == (2, 3)
    assert S.ist_reduziert(e.basis, F(3, 4)) and S.gitter_gleich(e.basis, BA) and O.transform_ok(e.basis, BA)
    assert [O.dot(r_, r_) for r_ in e.basis] == [1, 2, 5]
    assert sorted(O.points_within(e.basis, 1).items()) == [((-1, 0, 0), 1), ((0, 0, 0), 0), ((1, 0, 0), 1)]
    # die Lovász-Zahl bei k = 3: nach b₃ − b₂ ist 9/14 < 73/21 (vor der Größenreduktion war die rechte Seite −11/21, scheinbar erfüllt)
    tausch = [s for s in v.schritte if s.art == "tausch"][0]
    assert (tausch.links, tausch.rechts) == (F(9, 14), F(73, 21)) and tausch.links < tausch.rechts
    assert F(3, 4) - F(13, 14) ** 2 == F(3, 4) - F(169, 196) and (F(3, 4) - F(169, 196)) * F(14, 3) == F(-11, 21)
    # Endbasis: μ₃₂ = 1/2 genau, Lovász 2 ≥ 3/4 und 9/2 ≥ 1
    mu, r, _ = O.gs(e.basis)
    assert mu[2][1] == F(1, 2) and r == [1, 2, F(9, 2)] and (F(3, 4) - F(1, 4)) * 2 == 1


def test_b_zweidimensional():
    BB = I.BASIS_B
    mu, r, _ = O.gs(BB)
    assert mu[1][0] == F(1, 2) and r == [40000, 20164]
    assert r[1] >= (F(3, 4) - mu[1][0] ** 2) * r[0] and 20164 >= 20000
    assert L.lll(BB, (3, 4)) == L.LLLErgebnis(BB, 0, 0) and S.ist_reduziert(BB, F(3, 4))
    assert not r[1] >= (1 - mu[1][0] ** 2) * r[0]  # δ = 1 verletzt: 20164 < 30000
    x, y = O.lagrange(BB[0], BB[1])
    assert sorted([O.dot(x, x), O.dot(y, y)]) == [30164, 30164]
    assert len(O.points_within(BB, 30163)) == 1  # nur der Nullvektor
    assert len(O.points_within(BB, 30164)) == 5   # Nullvektor und vier Vektoren: ±(100,142), ±(100,−142)
    assert F(40000, 30164) == F(10000, 7541) and F(10000, 7541) <= F(4, 3)
    assert abs(math.sqrt(10000 / 7541) - 1.1516) < 1e-4 and abs(2 / math.sqrt(3) - 1.1547) < 1e-4
    assert O.dot(L.lll(BB, (1, 1)).basis[0], L.lll(BB, (1, 1)).basis[0]) == 30164
    # alle 27 248 unabhängigen 2×2-Basen mit Einträgen in [−6, 6]: größtes (‖b₁‖/λ₁)² bei δ = 3/4 ist 45/34, bei δ = 1 immer gleich Lagrange
    # (Symmetrie: die Basis und ihr Negatives haben dasselbe Gitter und gespiegelte Reduktionen; es wird die Hälfte mit erstem Eintrag ≠ 0 > 0 gerechnet und doppelt gezählt)
    nb, groesst, schlecht, ueber = 0, F(1), 0, 0
    for a in range(0, 7):
        for b in range(-6, 7):
            for c in range(-6, 7):
                for d in range(-6, 7):
                    if a * d - b * c == 0 or next(x for x in (a, b, c, d) if x != 0) < 0:
                        continue
                    nb += 2
                    x, y = O.lagrange([a, b], [c, d])
                    l1 = min(O.dot(x, x), O.dot(y, y))
                    R34 = L.lll([[a, b], [c, d]], (3, 4)).basis
                    q = F(O.dot(R34[0], R34[0]), l1)
                    groesst = max(groesst, q)
                    ueber += 2 * (q > 1)
                    R1 = L.lll([[a, b], [c, d]], (1, 1)).basis
                    schlecht += 2 * (O.dot(R1[0], R1[0]) != l1)
    assert nb == 27248 and groesst == F(45, 34) and groesst <= F(4, 3) and schlecht == 0
    assert ueber == 2064  # Plan, Befund 7: ‖b₁‖ > λ₁ in 2 064 Basen bei δ = 3/4


def test_c_schranken():
    for delta in (0.75, 0.9, 0.99):
        assert abs((2 / math.sqrt(4 * delta - 1)) ** 29 - V.schranke(F(delta).limit_denominator(1000), 30)) < 1e-9 * V.schranke(F(delta).limit_denominator(1000), 30)
    assert round(V.schranke(F(3, 4), 30)) == 23170 and abs(V.schranke(F(3, 4), 30) - 2 ** 14.5) < 1e-6
    assert abs(V.schranke(F(1, 2), 30) - 2 ** 29) < 1 and 2 ** 29 == 536870912
    assert abs(V.schranke(F(9, 10), 30) - 516.1) < 0.05 and abs(V.schranke(F(99, 100), 30) - 78.73) < 0.005 and abs(V.schranke(F(1), 30) - 64.81) < 0.005
    assert abs(V.schranke(F(3, 4), 2) ** 2 - 2) < 1e-12 and abs(V.schranke(F(99, 100), 5) - 1.826) < 0.001


def test_d_spektraltest():
    faelle = [("RANDU", 65539, 1 << 31, 118, 4), ("a=1664525, m=2^32", 1664525, 1 << 32, 2322494, 15), ("MINSTD", 16807, (1 << 31) - 1, 408197, 12)]
    for name, a, m, nu2, vert in faelle:
        B = I.spektral_basis(a, m, 3)
        assert abs(O.det(B)) == m
        for dl in ((3, 4), (99, 100)):
            e = L.lll(B, dl)
            tx = S.lll_schritte(B, dl)
            assert (e.basis, e.vertauschungen, e.reduktionen) == (tx.basis, tx.vertauschungen, tx.reduktionen)
            assert S.ist_reduziert(e.basis, F(*dl)) and S.gitter_gleich(e.basis, B)
            assert O.dot(e.basis[0], e.basis[0]) == nu2 and e.vertauschungen == vert
        vecs, nrms = box_min(a, m, 3, nu2)
        assert len(vecs) == 2 and set(nrms) == {nu2} and vecs[0] == tuple(-x for x in vecs[1])
        v = vecs[1]
        assert (v[0] + a * v[1] + a * a * v[2]) % m == 0
        # dieselbe Zahl durch die Aufzählung
        assert E.aufzaehlen(L.lll(B, (99, 100)).basis, modus="loes").bester[1] == nu2
    # RANDU: reduzierte Basis extrem dünn in einer Richtung
    R = L.lll(I.spektral_basis(65539, 1 << 31, 3), (99, 100)).basis
    assert sorted(O.dot(r_, r_) for r_ in R) == [118, 100107354, 391228824]
    a_r, m_r = 65539, 1 << 31
    assert (-9 + 6 * a_r - a_r * a_r) % m_r == 0 and (a_r * a_r) % m_r == 393225
    x, rel = 1, []
    seq = []
    for _ in range(2000):
        seq.append(x)
        x = (a_r * x) % m_r
    assert all((9 * seq[k] - 6 * seq[k + 1] + seq[k + 2]) % m_r == 0 for k in range(len(seq) - 2))
    assert 118 ** 3 <= 2 * m_r ** 2 and 5.5e-5 < 118 / 2 ** 21 < 5.7e-5
    # t = 4: LLL(3/4) liefert 118, der kürzeste Vektor hat 116, LLL(99/100) liefert 116
    vecs, nrms = box_min(a_r, m_r, 4, 118)
    assert sorted(nrms) == [116, 116, 118, 118, 118, 118] and sorted(vecs)[0] == (-9, -3, 5, -1)
    B4 = I.spektral_basis(a_r, m_r, 4)
    r75, r99 = L.lll(B4, (3, 4)), L.lll(B4, (99, 100))
    assert O.dot(r75.basis[0], r75.basis[0]) == 118 and O.dot(r99.basis[0], r99.basis[0]) == 116
    assert (S.lll_schritte(B4, F(3, 4)).basis, S.lll_schritte(B4, F(99, 100)).basis) == (r75.basis, r99.basis)
    assert abs(math.sqrt(118 / 116) - 1.0086) < 1e-4
    assert sum(x * x for x in (9, 3, -5, 1)) == 116 and (9 + a_r * 3 - a_r ** 2 * 5 + a_r ** 3) % m_r == 0
    assert E.aufzaehlen(r75.basis, modus="loes").bester[1] == 116


def test_g_gesuchte_basis_dreidimensional():
    BG = I.BASIS_G
    assert L.lll(BG, (3, 4)) == L.LLLErgebnis(BG, 0, 0) and S.ist_reduziert(BG, F(3, 4))
    mu, r, _ = O.gs(BG)
    assert mu[1][0] == F(-48, 97) and mu[2][1] == F(873, 2177) and mu[2][0] == 0 and r == [388, F(19593, 97), F(281961, 2177)]
    assert r[1] >= (F(3, 4) - mu[1][0] ** 2) * r[0] and (F(3, 4) - mu[1][0] ** 2) * r[0] == F(19011, 97)
    assert r[2] >= (F(3, 4) - mu[2][1] ** 2) * r[1]
    assert [O.dot(r_, r_) for r_ in BG] == [388, 297, 162] and O.det(BG) == 3186
    best = E.aufzaehlen(BG, modus="loes").bester
    assert best[1] == 162 and E.gittervektor(BG, best[0]) in ((9, 9, 0), (-9, -9, 0))
    assert F(388, 162) == F(194, 81) and abs(math.sqrt(388 / 162) - 1.5476) < 1e-4 and F(194, 81) <= 4
