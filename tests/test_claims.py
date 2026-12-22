"""Zahl → Test: jede Zahl, die README und App nennen, steht hier als exakter Wert (Handrechnung, Orakel) oder als Band (gemessene Reihe).

Die eingefrorenen Reihen stammen aus `tools/messen.py` (Seeds ab 10 200 000, `lrd_eingefroren.json`). Hier prüfen die Bänder, dass die Datei die
genannten Aussagen belegt; `test_eingefroren.py` rechnet Stichproben der Datei neu. Bänder sind Messbänder dieser Seeds, keine Schranken."""

import json
from fractions import Fraction as F
from pathlib import Path

import pytest

import lrd_enum as E
import lrd_evaluation as V
import lrd_lll as L
import lrd_eingefroren as FZ
import oracle_gitter as O

ROOT = Path(__file__).resolve().parent.parent
D = FZ.daten()
S = D["schranke"]
NS = (5, 10, 15, 20, 25, 30)
DKEYS = ("1/2", "3/4", "9/10", "99/100", "1/1")


# --- exakte Werte (Handrechnung) --------------------------------------------------------------------------------------------------------

def test_garantie_n30_alle_delta():
    """Handbeispiel C: 23 170, 516,1, 78,73, 64,81 und 2²⁹ bei δ = 3/4, 9/10, 99/100, 1, 1/2 (n = 30)."""
    assert round(V.schranke(F(3, 4), 30)) == 23170
    assert round(V.schranke(F(9, 10), 30), 1) == 516.1
    assert round(V.schranke(F(99, 100), 30), 2) == 78.73
    assert round(V.schranke(1, 30), 2) == 64.81
    assert V.schranke(F(1, 2), 30) == pytest.approx(2 ** 29)


def test_garantie_gleich_der_potenz_form():
    """(2/√(4δ−1))^(n−1) = α^((n−1)/2) mit α = 1/(δ − 1/4): die Wurzel nicht verlieren."""
    for dl in (F(1, 2), F(3, 4), F(99, 100), F(1)):
        for n in (2, 5, 30):
            assert V.schranke(dl, n) == pytest.approx((2 / (4 * float(dl) - 1) ** 0.5) ** (n - 1))


def test_garantie_nur_fuer_zulaessiges_delta():
    for schlecht in (F(1, 4), F(0), F(11, 10), F(-1)):
        with pytest.raises(ValueError):
            V.schranke(schlecht, 5)


# --- eingefrorene Reihe: Garantie, Bänder -----------------------------------------------------------------------------------------------

def test_instanzzahlen_der_tabelle_und_keine_abbrueche():
    assert [S["gepoolt"][f"{n}/99/100"]["instanzen"] for n in NS] == [80, 80, 60, 48, 32, 32]
    assert S["abbrueche"] == 0


def test_die_garantie_wird_in_keiner_zelle_verletzt():
    for key, z in S["zellen"].items():
        assert z["max"] <= z["schranke"] + 1e-9, key
        assert z["hermite_min"] > 0.5, key


def test_n30_groesstes_verhaeltnis_und_anteil_an_der_garantie():
    z34, z99 = S["gepoolt"]["30/3/4"], S["gepoolt"]["30/99/100"]
    assert 2.3 <= z34["max"] <= 3.0 and 1.15 <= z99["max"] <= 1.4          # README: 2,62 und 1,25
    assert z99["max"] / z99["schranke"] < 0.02 and z34["max"] / z34["schranke"] < 2e-4
    assert 1.4 <= S["zellen"]["Q/30/3/4"]["mittel"] <= 1.9 and 1.05 <= S["zellen"]["Q/30/99/100"]["mittel"] <= 1.15


def test_n30_anteil_b1_gleich_kuerzester_vektor():
    assert S["gepoolt"]["30/3/4"]["gleich"] == 0 and 3 <= S["gepoolt"]["30/99/100"]["gleich"] <= 12     # README: 0 und 7 von 32
    assert S["gepoolt"]["10/3/4"]["gleich"] < S["gepoolt"]["10/99/100"]["gleich"]


def test_wurzel_hermite_faktor_n30_ist_nahe_eins_aber_kein_asymptotischer_wert():
    for dk in ("3/4", "99/100"):
        g = S["gepoolt"][f"30/{dk}"]
        assert 1.0 <= g["hermite_min"] and g["hermite_max"] <= 1.06, dk


def test_vertauschungen_wachsen_mit_delta_und_n():
    n30 = [S["zellen"][f"Q/30/{dk}"]["vert_median"] for dk in DKEYS]
    assert n30 == sorted(n30) and 900 <= n30[0] <= 1500 and 2000 <= n30[1] <= 3200 and 5500 <= n30[3] <= 8500
    for dk in ("3/4", "99/100"):
        reihe = [S["zellen"][f"Q/{n}/{dk}"]["vert_median"] for n in NS]
        assert reihe == sorted(reihe)


def test_delta_eins_kostet_wenig_mehr_und_ist_nicht_immer_besser():
    assert 1.0 < S["delta1_kosten_max"] < 1.11 and S["delta1_kosten_zellen"] == 24
    assert 2 <= len(S["delta1_groesseres_max"]) <= 8                                                   # README: 6 von 24 (Plan: 2)
    for fam, n in S["delta1_groesseres_max"]:
        assert S["zellen"][f"{fam}/{n}/1/1"]["max"] > S["zellen"][f"{fam}/{n}/99/100"]["max"]


def test_delta_halb_ist_gegenfall():
    for fam in "QD":
        assert S["zellen"][f"{fam}/30/1/2"]["max"] > 5 * S["zellen"][f"{fam}/30/99/100"]["max"]


def test_gegenfaelle_z_und_p_b1_ist_immer_kuerzester_vektor_ab_delta_drei_viertel():
    for fam in "ZP":
        for n in NS:
            for dk in ("3/4", "9/10", "99/100", "1/1"):
                z = S["zellen"][f"{fam}/{n}/{dk}"]
                assert z["gleich"] == z["instanzen"] and z["max"] == 1.0, (fam, n, dk)


def test_gegenfall_z_bei_delta_halb_nicht_mehr():
    assert max(S["zellen"][f"Z/{n}/1/2"]["max"] for n in NS) > 5 and all(S["zellen"][f"P/{n}/1/2"]["max"] == 1.0 for n in NS)


# --- Spektraltest -------------------------------------------------------------------------------------------------------------------

def test_spektral_namen_generatoren_exakt():
    g = D["spektral"]["generatoren"]
    assert (g["RANDU"]["3"]["lll75"], g["RANDU"]["3"]["lll99"], g["RANDU"]["3"]["wahr"]) == (118, 118, 118)
    assert [g["RANDU"][str(t)]["wahr"] for t in range(4, 9)] == [116] * 5
    assert [g["RANDU"][str(t)]["lll75"] for t in range(4, 9)] == [118] * 5 and [g["RANDU"][str(t)]["lll99"] for t in range(4, 9)] == [116] * 5
    assert g["a = 1 664 525, m = 2^32"]["3"]["wahr"] == 2322494 and g["MINSTD"]["3"]["wahr"] == 408197
    assert all(g["MINSTD"][str(t)]["lll75"] == g["MINSTD"][str(t)]["wahr"] == g["MINSTD"][str(t)]["lll99"] for t in range(3, 9))
    assert (g["RANDU"]["3"]["vert75"], g["a = 1 664 525, m = 2^32"]["3"]["vert75"], g["MINSTD"]["3"]["vert75"]) == (4, 15, 12)


def test_spektral_wahr_ist_nie_laenger_als_lll():
    for name, zeilen in D["spektral"]["generatoren"].items():
        for t, z in zeilen.items():
            assert z["wahr"] <= z["lll99"], (name, t)


def test_spektral_multiplikatoren_baender():
    m = D["spektral"]["multiplikatoren"]
    for t, z in m.items():
        assert z["anzahl"] == 200 and z["abbruch"] == 0 and z["gefunden99"] > z["gefunden75"], t
    assert m["3"]["gefunden99"] >= 195 and m["3"]["max99"] < 1.01                                    # README: 200 von 200
    assert 100 <= m["10"]["gefunden75"] <= 125 and 170 <= m["10"]["gefunden99"] <= 190                 # README: 112 und 178
    assert m["10"]["max99"] < 1.15 and m["10"]["max75"] < 1.9


# --- gesuchte Basen und zwei Dimensionen --------------------------------------------------------------------------------------------

@pytest.mark.parametrize("n", (3, 4, 5))
@pytest.mark.parametrize("dk", ("3/4", "99/100"))
def test_gesuchte_basis_ist_reduziert_und_das_verhaeltnis_stimmt(n, dk):
    g = D["gesucht"][f"{n}/{dk}"]
    B, d = g["basis"], F(dk)
    assert O.is_reduced(B, d) and L.lll(B, tuple(map(int, dk.split("/")))).vertauschungen == 0
    lam2 = int(E.aufzaehlen(B, modus="loes").bester[1])
    assert F(*g["verhaeltnis2"]) == F(sum(x * x for x in B[0]), lam2)
    assert g["verhaeltnis"] == pytest.approx(float(F(*g["verhaeltnis2"])) ** 0.5)
    assert g["verhaeltnis"] <= V.schranke(d, n) and 0.5 <= g["anteil"] <= 0.9


def test_gesuchte_basen_uebertreffen_die_zufallsgitter_kaum_in_der_naehe_der_garantie():
    """Die Falle: gesuchte Basen erreichen 0,6 bis 0,85 der Garantie (n = 3 bis 5), Zufallsgitter bei n = 30 unter 0,02."""
    anteile = [D["gesucht"][f"{n}/{dk}"]["anteil"] for n in (3, 4, 5) for dk in ("3/4", "99/100")]
    assert min(anteile) > 0.6 and max(anteile) < 0.85


def test_anteil_an_der_garantie_hat_die_untergrenze_eins_durch_garantie():
    """README: jede Basis liegt mindestens bei 1 ÷ Garantie: 0,50, 0,35, 0,25 (δ = 3/4) und 0,74, 0,64, 0,55 (δ = 99/100) bei n = 3, 4, 5; die gesuchten Basen liegen darüber."""
    assert [round(1 / V.schranke(F(3, 4), n), 2) for n in (3, 4, 5)] == [0.50, 0.35, 0.25]
    assert [round(1 / V.schranke(F(99, 100), n), 2) for n in (3, 4, 5)] == [0.74, 0.64, 0.55]
    for n in (3, 4, 5):
        for dk, dl in (("3/4", F(3, 4)), ("99/100", F(99, 100))):
            g = D["gesucht"][f"{n}/{dk}"]
            assert g["anteil"] >= 1 / V.schranke(dl, n) and g["verhaeltnis"] >= 1


def test_wachstum_des_groessten_verhaeltnisses_gegen_die_garantie_je_dimension():
    """README: Anpassung von log(Maximum) an n über die sechs Dimensionen ergibt grob 1,03 je Dimension (δ = 3/4) und 1,01 (δ = 99/100); die Garantie wächst mit 1,41 beziehungsweise 1,16."""
    import math

    def faktor(dk):
        xs, ys = NS, [math.log(FZ.zelle_gepoolt(n, dk)["max"]) for n in NS]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        return math.exp(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs))

    assert round(faktor("3/4"), 2) == 1.03 and round(faktor("99/100"), 2) == 1.01
    assert round(float(1 / (F(3, 4) - F(1, 4))) ** 0.5, 2) == 1.41 and round(float(1 / (F(99, 100) - F(1, 4))) ** 0.5, 2) == 1.16
    assert V.schranke(F(3, 4), 30) == pytest.approx(2 ** 14.5)


def test_zwei_dimensionen_klein_exakt():
    z = D["zweid"]["klein"]
    assert (z["basen"], z["laenger_75"], z["laenger_99"], z["laenger_1"], z["lagrange_gleich_1"]) == (27248, 2064, 0, 0, 27248)
    assert z["max_75"] == [45, 34] and F(45, 34) < F(4, 3) < 2


def test_zwei_dimensionen_zufall_baender():
    z = D["zweid"]["zufall"]
    assert z["basen"] == 20000 and z["laenger_1"] == 0 and z["lagrange_gleich_1"] == 20000
    assert 1700 <= z["laenger_75"] <= 2200 and 30 <= z["laenger_99"] <= 100        # README: 1 916 und 61
    assert F(*z["max_75"]) < F(4, 3) and F(*z["max_99"]) < F(4, 3)


# --- Gleitkomma -------------------------------------------------------------------------------------------------------------------

def test_gleitkomma_zellen():
    g = D["gleitkomma"]
    assert all(z["wdh"]["reduziert"] == 20 and z["wdh"]["terminiert"] == 20 and z["einfach"]["terminiert"] == 20 for z in g.values())
    assert [g[f"float64/6/{b}"]["einfach"]["reduziert"] for b in (56, 68, 70, 72, 76, 80, 100, 130, 150, 170)] == [20, 19, 17, 8, 0, 0, 0, 0, 0, 0]
    assert [g[f"float64/10/{b}"]["einfach"]["reduziert"] for b in (62, 64, 80, 100)] == [9, 4, 0, 0]
    assert [g[f"decimal24/6/{b}"]["einfach"]["reduziert"] for b in (92, 104, 108, 130)] == [20, 6, 2, 0]
    assert [g[f"float64/3/{b}"]["einfach"]["reduziert"] for b in (110, 130)] == [17, 11]
