"""Instanzen: Familien, Determinanten, Seeds, Gitter erhalten, Voreinstellungsbasen, Spektraltest-Gitter nach der Definition."""

import pytest

import lrd_instanz as I
import lrd_lll as L
import lrd_schritte as S
import oracle_gitter as O


@pytest.mark.parametrize("familie", I.FAMILIEN)
@pytest.mark.parametrize("n", [2, 3, 5, 10])
def test_determinante_der_familie(familie, n):
    B = I.instanz(familie, n, 123456)
    assert len(B) == n and all(len(r) == n for r in B)
    assert abs(O.det(B)) == I.determinante(familie, n)


def test_gleicher_seed_gleiche_instanz_anderer_seed_andere():
    for f in I.FAMILIEN:
        assert I.instanz(f, 10, 5) == I.instanz(f, 10, 5)
    assert I.instanz("Q", 10, 5) != I.instanz("Q", 10, 6)


def test_z_ist_ein_verdrehtes_zn():
    """Z: das Gitter ist Zⁿ (Determinante ±1, LLL findet die Einheitsbasis bis auf Vorzeichen und Reihenfolge)."""
    B = I.instanz("Z", 6, 99)
    R = L.lll(B, (99, 100)).basis
    assert sorted(tuple(sorted(map(abs, r))) for r in R) == [(0, 0, 0, 0, 0, 1)] * 6


def test_p_enthaelt_den_eingepflanzten_kurzen_vektor():
    """P: λ₁² ≤ n (Einträge des Vektors in −1…1) und viel kürzer als beim q-nären Gitter gleicher Größe (Faktor q^(k/n) etwa 32)."""
    import lrd_enum as E

    B = I.instanz("P", 10, 4242)
    e = E.aufzaehlen(L.lll(B, (99, 100)).basis, modus="loes", limit=200000)
    assert not e.abgebrochen and e.bester[1] <= 10


def test_seed_schema_ist_eindeutig_und_ueberschneidet_nicht_die_app():
    seeds = {I.seed_mess(s, f, n, nr) for s in range(3) for f in I.FAMILIEN for n in (5, 10, 15, 20, 25, 30) for nr in range(40)}
    assert len(seeds) == 3 * 4 * 6 * 40
    assert min(seeds) >= 10_200_000 and max(seeds) < 10_300_000
    gk = {I.seed_gleitkomma(t, b, nr) for t in (3, 6, 10) for b in range(30, 181) for nr in range(50)}
    assert len(gk) == 3 * 151 * 50 and min(gk) >= 10_200_000 and max(gk) < 10_300_000
    mult = {I.seed_multiplikator(k) for k in range(200)}
    assert len(mult) == 200 and min(mult) >= 10_200_000 and max(mult) < 10_300_000


def test_unbekannte_familie_und_zu_kleines_n():
    with pytest.raises(ValueError):
        I.instanz("X", 5, 1)
    with pytest.raises(ValueError):
        I.instanz("Q", 1, 1)
    with pytest.raises(ValueError):
        I.spektral_basis(5, 7, 1)


def test_voreinstellungsbasen_sind_unabhaengig_und_haben_die_determinanten_des_plans():
    assert O.det(I.BASIS_A) == -3
    assert abs(O.det(I.BASIS_B)) == 200 * 142
    assert abs(O.det(I.BASIS_G)) == 3186   # von Hand: 12·54 + 12·54 − 10·(−189)


@pytest.mark.parametrize("a,m,t", [(65539, 1 << 31, 3), (65539, 1 << 31, 4), (16807, (1 << 31) - 1, 3), (5, 16, 4), (7, 31, 4)])
def test_spektral_basis_ist_das_duale_gitter_nach_definition(a, m, t):
    """Jede Basiszeile s erfüllt s₁ + s₂·a + … + s_t·a^(t−1) ≡ 0 (mod m), die Determinante ist m, und LLL ändert das Gitter nicht."""
    B = I.spektral_basis(a, m, t)
    assert len(B) == t and abs(O.det(B)) == m
    for s in B:
        assert sum(si * pow(a, i, m) for i, si in enumerate(s)) % m == 0
    assert S.gitter_gleich(B, L.lll(B, (3, 4)).basis)


def test_spektral_basis_gleich_dem_orakel_gitter():
    """Die unzentrierte Basis des Orakels (`dual_basis`) erzeugt dasselbe Gitter: Zentrieren ist eine unimodulare Umformung."""
    for a, m, t in [(65539, 1 << 31, 3), (7, 31, 4), (5, 16, 3)]:
        assert S.gitter_gleich(I.spektral_basis(a, m, t), O.dual_basis(a, m, t))
