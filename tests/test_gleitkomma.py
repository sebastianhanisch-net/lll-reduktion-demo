"""Gleitkomma-Reiter: die Zählung von Handbeispiel E (Zellen mit Zahlen aus der Messung beim Bau), Eigenschaften der Fassungen, Eingabefehler."""

import pytest

import lrd_gleitkomma as G
import lrd_instanz as I
import lrd_schritte as S


def _basen(t, bits, anzahl=20):
    return [I.generator_basis_bits(t, bits, I.seed_gleitkomma(t, bits, nr)) for nr in range(anzahl)]


def test_float64_t6_b80_einfache_fassung_scheitert_immer_mit_wiederholung_nie():
    """Handbeispiel E (Seeds der Demo): float64, t = 6, b = 80: einfache Fassung 0 von 20, mit Wiederholung 20 von 20, beide terminieren."""
    basen = _basen(6, 80)
    assert G.zaehle_reduziert(basen, "float64", False) == (0, 20)
    assert G.zaehle_reduziert(basen, "float64", True) == (20, 20)


def test_float64_t3_b110_und_decimal24_t6_b108():
    assert G.zaehle_reduziert(_basen(3, 110), "float64", False) == (17, 20)
    assert G.zaehle_reduziert(_basen(3, 110), "float64", True) == (20, 20)
    assert G.zaehle_reduziert(_basen(6, 108), "decimal24", False) == (2, 20)
    assert G.zaehle_reduziert(_basen(6, 108), "decimal24", True) == (20, 20)


def test_kleine_eintraege_beide_fassungen_exakt():
    """Bei kleinen Einträgen (b = 30) reduzieren beide Fassungen und zahlenarten alle 20 Basen."""
    for art in ("float64", "decimal16"):
        for wdh in (False, True):
            assert G.zaehle_reduziert(_basen(6, 30), art, wdh) == (20, 20), (art, wdh)


def test_ausgabe_ist_ein_gitterbasiswechsel_auch_wenn_nicht_reduziert():
    """Auch eine verfehlte Ausgabe erzeugt dasselbe Gitter (nur ganzzahlige unimodulare Operationen)."""
    B = _basen(6, 80, 3)[0]
    out, term = G.lll_num(B, "float64", False)
    assert term and not S.ist_reduziert(out, G.DELTA)
    assert S.gitter_gleich(B, out)


def test_iterationsgrenze_meldet_nicht_terminiert():
    B = _basen(6, 80, 1)[0]
    out, term = G.lll_num(B, "float64", True, maxit=3)
    assert term is False and S.gitter_gleich(B, out)


def test_eingabefehler():
    with pytest.raises(ValueError):
        G.zahlenart("float32")
    with pytest.raises(ValueError):
        G.lll_num([[1, 2], [2, 4]], "nichts")
    assert G.lll_num([[5]], "float64") == ([[5]], True)
    assert G.lll_num([[200, 0], [100, 142]], "float64")[0] == [[200, 0], [100, 142]]
