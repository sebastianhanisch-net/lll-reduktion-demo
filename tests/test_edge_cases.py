"""Randfälle der App-Schicht (`lrd_live.py`): n = 1, n = 2, abhängige Zeilen, δ-Prüfung, Generatoreingabe, Basiswahl; die Kernrandfälle stehen in test_lll.py und test_enum.py."""

import pytest

import lrd_constants as C
import lrd_live as LV


def test_n1_basis_wird_ohne_schritt_reduziert():
    r = LV.reduziere([[7]], LV.delta_wert("3/4"))
    assert (r["vert"], r["red"], r["ende2"], r["lam2"]) == (0, 0, 49, 49)


def test_n2_kleinster_fall_mit_etwas_zu_tun():
    r = LV.reduziere([[1, 0], [5, 1]], LV.delta_wert("1"))
    assert r["lam2"] == 1 and r["ende2"] == 1 and r["red"] == 1 and r["vert"] == 0


def test_abhaengige_zeilen_geben_fehlertext_statt_ausnahme():
    r = LV.reduziere([[1, 2], [2, 4]], LV.delta_wert("3/4"))
    assert "linear abhängig" in r["fehler"]


def test_schrittliste_nur_bei_wenigen_vertauschungen():
    r = LV.reduziere([[1, 1, 1], [-1, 0, 2], [3, 5, 6]], LV.delta_wert("3/4"))
    assert r["verlauf"] is not None and r["verlauf"].vertauschungen == 2
    gross = LV.basis_aus_wahl(C.BASIS_OPTIONEN[4], "")[0]
    assert LV.reduziere(gross, LV.delta_wert("99/100"))["verlauf"] is not None


@pytest.mark.parametrize("schlecht", ["1/4", "0", "2", "0,75", "", "5/4"])
def test_delta_nur_aus_den_vorgesehenen_werten(schlecht):
    with pytest.raises(ValueError):
        LV.delta_wert(schlecht)


def test_delta_grenzwert_eins_und_halb_erlaubt():
    assert LV.delta_wert("1") == 1 and LV.delta_wert("1/2") * 2 == 1


@pytest.mark.parametrize("wahl,a_text,m_text,fehler", [
    ("RANDU", "", "", ""), ("frei", "65539", "2147483648", ""), ("frei", "x", "7", "ganze Zahlen"), ("frei", "7", "x", "ganze Zahlen"),
    ("frei", "0", "7", "1 ≤ a < m"), ("frei", "7", "7", "1 ≤ a < m"), ("frei", "5", "2", "m ≥ 3"), ("frei", "1", "9" * 41, "Dezimalstellen"),
    ("frei", "65 539", "2 147 483 648", ""),
])
def test_generator_eingabe(wahl, a_text, m_text, fehler):
    a, m, f = LV.generator_aus_wahl(wahl, a_text, m_text)
    assert (fehler == "" and a is not None and not f) or (fehler in f and a is None)


def test_spektral_zeile_randu_t3_und_dreissig_stellen():
    assert LV.spektral_zeile(65539, 1 << 31, 3) == (3, 118, 118, 118)
    t, a75, a99, wahr = LV.spektral_zeile(12345678901234567890123, 10 ** 30, 3)
    assert wahr is None or wahr <= a99


def test_live_verhaeltnisse_zaehlt_abbrueche_statt_zu_haengen():
    verh, gleich, abbr = LV.live_verhaeltnisse("Q", 25, LV.delta_wert("99/100"), 1, 9001)
    assert len(verh) + abbr == 1 and all(v >= 1.0 for v in verh) and 0 <= gleich <= 1


def test_live_verhaeltnisse_ist_deterministisch_und_gegenfall_z():
    a = LV.live_verhaeltnisse("Z", 10, LV.delta_wert("99/100"), 3, 9001)
    assert a == LV.live_verhaeltnisse("Z", 10, LV.delta_wert("99/100"), 3, 9001) and a[0] == [1.0, 1.0, 1.0] and a[1] == 3


def test_basiswahl_jede_option():
    for wahl in C.BASIS_OPTIONEN[:5]:
        B, name, fehler = LV.basis_aus_wahl(wahl, "")
        assert B and not fehler and name
    B, name, fehler = LV.basis_aus_wahl("eigene Basis", "2 0; 1 3")
    assert B == [[2, 0], [1, 3]] and not fehler
    assert LV.basis_aus_wahl("eigene Basis", "2 0; 1")[2]
