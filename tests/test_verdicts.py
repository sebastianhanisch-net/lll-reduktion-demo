"""Verdikte an von Hand gesetzten Werten: jede Zahl im Text, jede Schwelle der Art, jeder Fall (besser, schlechter, gleich, kein Effekt, leer)."""

from fractions import Fraction as F

import pytest

import lrd_evaluation as ev


def test_zahlenformat_deutsch():
    assert ev.zahl(40000) == "40.000" and ev.zahl(1.5) == "1,50" and ev.zahl(F(3, 4)) == "0,75" and ev.zahl(0.0159, 3) == "0,016"
    assert ev.zahl(1234567.0) == "1.234.567" and ev.zahl(-2) == "-2" and ev.zahl(23170.4) == "23.170,40"


def test_delta_text():
    assert [ev.delta_text(d) for d in (F(1), F(3, 4), F(99, 100), F(1, 2), "9/10")] == ["1", "3/4", "99/100", "1/2", "9/10"]


# --- Schritt (E1) ------------------------------------------------------------------------------------------------------------------

def test_schritt_handbeispiel_a_gleich_dem_kuerzesten():
    kind, text = ev.verdict_schritt("Die Basis A", F(3, 4), 3, 1, 1, 2, 3)
    assert kind == "success" and "2 Vertauschungen und 3 Größenreduktionen" in text and "von 3 auf 1" in text and "λ₁² = 1" in text


def test_schritt_handbeispiel_b_schon_reduziert_aber_nicht_kuerzest():
    kind, text = ev.verdict_schritt("Die Basis B", F(3, 4), 40000, 40000, 30164, 0, 0)
    assert kind == "warning" and "schon reduziert" in text and "40.000" in text and "30.164" in text and "1,15-mal" in text
    assert "Reduziert heißt nicht: b₁ ist der kürzeste" in text


def test_schritt_handbeispiel_g_388_gegen_162():
    kind, text = ev.verdict_schritt("Die Basis G", F(3, 4), 388, 388, 162, 0, 0)
    assert kind == "warning" and "388" in text and "162" in text and "1,55-mal" in text


def test_schritt_randu_t4_118_gegen_116():
    kind, text = ev.verdict_schritt("RANDU t = 4", F(3, 4), 4294967296, 118, 116, 7, 12)
    assert kind == "warning" and "118" in text and "116" in text and "δ = 3/4" in text


def test_schritt_ohne_kuerzesten_vektor_und_leer():
    kind, text = ev.verdict_schritt("X", F(1), 9, 4, None, 3, 1, abgebrochen=True)
    assert kind == "info" and "Knotenlimit" in text
    kind, text = ev.verdict_schritt("X", F(1), 9, 4, None, 3, 1)
    assert kind == "info" and text.endswith(".") and "Knotenlimit" not in text
    kind, text = ev.verdict_schritt("X", F(1), None, None, None, 0, 0)
    assert kind == "info" and "Keine Basis" in text


# --- Verhältnis (E2) --------------------------------------------------------------------------------------------------------------

def test_verhaeltnis_zufallsgitter_nennt_maximum_und_anteil_an_der_garantie():
    kind, text = ev.verdict_verhaeltnis("Q", 30, F(99, 100), [1.0, 1.1, 1.24], 78.73, gleich=1)
    assert kind == "success" and "1,24" in text and "78,73" in text and "1,58 %" in text and "1 von 3" in text and "δ = 99/100" in text
    assert "keine Erwartung" in text


def test_verhaeltnis_schwelle_zwei_ist_warnung():
    assert ev.verdict_verhaeltnis("Q", 30, F(3, 4), [1.99], 23170.0)[0] == "success"
    assert ev.verdict_verhaeltnis("D", 30, F(3, 4), [2.0], 23170.0)[0] == "warning"


def test_verhaeltnis_gegenfall_kein_effekt_und_leer():
    kind, text = ev.verdict_verhaeltnis("Z", 20, F(99, 100), [1.0, 1.0, 1.0], 17.5)
    assert kind == "info" and "Kein Effekt" in text and "3 Instanzen" in text and "Gegenfall" in text
    kind, text = ev.verdict_verhaeltnis("Q", 20, F(99, 100), [], 17.5)
    assert kind == "info" and "Keine Instanz" in text


def test_verhaeltnis_gegenfall_nur_fuer_z_und_p_nicht_fuer_d_und_q():
    """Befund der Aussagenprüfung: Familie D, n = 5, δ = 99/100, sechs Instanzen mit Verhältnis 1,0 hieß „Gegenfall“; Gegenfälle sind laut README nur Z und P."""
    schr = ev.schranke(F(99, 100), 5)
    for familie in ("Z", "P"):
        kind, text = ev.verdict_verhaeltnis(familie, 5, F(99, 100), [1.0] * 6, schr)
        assert kind == "info" and "Gegenfall" in text and "in allen 6 Instanzen" in text
    for familie in ("D", "Q"):
        kind, text = ev.verdict_verhaeltnis(familie, 5, F(99, 100), [1.0] * 6, schr)
        assert kind == "info" and "Gegenfall" not in text and "in allen 6 Instanzen der Familie " + familie in text
        assert "‖b₁‖ = λ₁" in text and "keine Eigenschaft der Familie" in text
    assert "in der einzigen Instanz der Familie D" in ev.verdict_verhaeltnis("D", 5, F(99, 100), [1.0], schr)[1]


def test_verhaeltnis_prozent_der_garantie_nennt_die_untergrenze_eins_durch_garantie():
    """Befund der Aussagenprüfung: Q, n = 5, δ = 99/100 mit Verhältnis nahe 1 meldete „54,8 % der bewiesenen Garantie“ ohne zu sagen, dass jede Basis mindestens dort liegt."""
    schr = ev.schranke(F(99, 100), 5)
    kind, text = ev.verdict_verhaeltnis("Q", 5, F(99, 100), [1.0, 1.0, 1.0, 1.0, 1.0, 1.001], schr)
    assert kind == "success" and "= 54,8 % (jede Basis liegt dabei mindestens bei 1 ÷ Garantie = 54,8 %" in text
    assert "ist mindestens 1" in text and "das sind 54,8 % der" not in text
    # n = 30: kleine Prozentwerte mit drei Nachkommastellen, die Untergrenze erscheint nicht als 0,00
    kind, text = ev.verdict_verhaeltnis("Q", 30, F(3, 4), [2.62], ev.schranke(F(3, 4), 30), gleich=0)
    assert "in 1 Instanz;" in text and "= 0,011 % (jede Basis liegt dabei mindestens bei 1 ÷ Garantie = 0,004 %" in text and "In 0 von 1 Instanz ist b₁" in text


# --- δ (E3) -------------------------------------------------------------------------------------------------------------------------

ZEILEN = {"1/2": (1183, 28.8), "3/4": (2547.5, 1.99), "9/10": (4409, 1.45), "99/100": (6966.5, 1.25), "1": (7288.5, 1.34)}


def test_delta_normal_halb_und_eins():
    kind, text = ev.verdict_delta(F(3, 4), ZEILEN)
    assert kind == "success" and "2.547,50" in text and "1,99" in text
    kind, text = ev.verdict_delta(F(1, 2), ZEILEN)
    assert kind == "warning" and "Gegenfall" in text and "28,80" in text
    kind, text = ev.verdict_delta(F(1), ZEILEN)
    assert kind == "info" and "1,05-facher Aufwand" in text and "nicht immer ein besseres" in text


def test_delta_eins_mit_kleinerem_verhaeltnis_und_leer():
    z = dict(ZEILEN, **{"1": (7288.5, 1.2)})
    kind, text = ev.verdict_delta(F(1), z)
    assert kind == "info" and "kleineres größtes Verhältnis" in text
    assert ev.verdict_delta(F(3, 4), {})[0] == "info"


# --- Spektral (E4) ------------------------------------------------------------------------------------------------------------------

def test_spektral_alle_faelle():
    kind, text = ev.verdict_spektral("RANDU", 3, 118, 118, 118)
    assert kind == "success" and "beide δ finden" in text and "118" in text
    kind, text = ev.verdict_spektral("RANDU", 4, 118, 116, 116)
    assert kind == "warning" and "118" in text and "116" in text and "δ = 99/100" in text
    kind, text = ev.verdict_spektral("G", 5, 20, 18, 16)
    assert kind == "warning" and "zu schwach" in text and "16" in text
    assert ev.verdict_spektral("G", 5, 20, 18, None)[0] == "info"


# --- Falle (E5) und Gleitkomma (E6) -------------------------------------------------------------------------------------------------

def test_falle_nennt_beide_zahlen_und_die_offene_frage():
    g = [(3, "3/4", 1.59, 0.79), (5, "99/100", 1.23, 0.67)]
    kind, text = ev.verdict_falle(30, 2.62, 23170.0, g)
    assert kind == "warning" and "2,62" in text and "23.170" in text and "0,67 bis 0,79" in text and "nicht gemessen" in text
    assert ev.verdict_falle(30, 2.6, 5.0, [])[0] == "info"


def test_gleitkomma_faelle():
    kind, text = ev.verdict_gleitkomma("float64", 6, 80, 0, 20, 20)
    assert kind == "warning" and "0 von 20" in text and "20 von 20" in text and "einfache Fassung" in text and "nicht im Gleitkomma an sich" in text
    kind, text = ev.verdict_gleitkomma("float64", 6, 56, 20, 20, 20)
    assert kind == "info" and "kein Effekt" in text
    kind, text = ev.verdict_gleitkomma("float64", 6, 72, 8, 19, 20)
    assert kind == "warning" and "8 von 20" in text and "19 von 20" in text
    assert ev.verdict_gleitkomma("float64", 6, 72, 0, 0, 0)[0] == "info"


# --- Eingabe ----------------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("text,erwartet", [
    ("1 1 1; -1 0 2; 3 5 6", [[1, 1, 1], [-1, 0, 2], [3, 5, 6]]), ("1,2\n3,4", [[1, 2], [3, 4]]), ("  7  ", [[7]]), ("1000000 0; 0 -1000000", [[10 ** 6, 0], [0, -10 ** 6]]),
])
def test_parse_basis_gueltig(text, erwartet):
    assert ev.parse_basis(text) == (erwartet, "")


@pytest.mark.parametrize("text,stichwort", [
    ("", "leer"), ("   ;  ", "leer"), ("1 2; 3", "gleich viele"), ("1 x", "keine ganze Zahl"), ("1.5 2", "keine ganze Zahl"), ("1000001 0", "Einträge höchstens"),
    ("1 0; 0 1; 1 1", "Mehr Zeilen als Einträge"), ("1 0 0 0 0 0 0", "Höchstens 6 Einträge"), ("1;2;3;4;5;6;7", "Höchstens 6 Zeilen"),
])
def test_parse_basis_fehler(text, stichwort):
    B, fehler = ev.parse_basis(text)
    assert B is None and stichwort in fehler


# --- Kennzahlen ---------------------------------------------------------------------------------------------------------------------

def test_verhaeltnis_und_hermite():
    assert ev.verhaeltnis(5, 5) == 1.0 and ev.verhaeltnis(40000, 30164) == pytest.approx((40000 / 30164) ** 0.5)
    with pytest.raises(ValueError):
        ev.verhaeltnis(4, 0)
    assert ev.hermite_faktor(1, 1, 2) == pytest.approx(1.0) and ev.hermite_faktor(4, 4, 2) == pytest.approx((2 / 2) ** 0.5)
