"""End-to-end-Smoke-Test über Streamlits AppTest: lädt app.py, klickt jeden Button, fährt jeden Regler an seine Grenzen und prüft, dass kein Python-Fehler
auftritt (insbesondere `StreamlitDuplicateElementId` bei Diagrammen ohne `key=` und `StreamlitAPIException` bei Reglern mit berechneten Grenzen).

Mehrere Läufe teilen sich eine App-Instanz, damit die Suite kurz bleibt (ein AppTest-Start kostet ein Vielfaches eines weiteren Laufs); der Worst-Case
am Reglermaximum hat eine eigene Zeitgrenze."""

import os
import time

import pytest
from streamlit.testing.v1 import AppTest

import lrd_constants as C

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def _app() -> AppTest:
    at = AppTest.from_file(APP_PATH, default_timeout=TIMEOUT)
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _ok(at, *was):
    assert not at.exception, (*was, [str(e) for e in at.exception])


def test_app_loads_without_exception_and_shows_every_section():
    at = _app()
    titel = " ".join(h.value for h in at.subheader) + " " + " ".join(h.value for h in at.markdown if h.value.startswith("##"))
    for stichwort in ("Schritt für Schritt", "Wie weit ist b₁", "δ", "Spektraltest", "Falle", "Wo die Annahmen enden"):
        assert stichwort in titel, stichwort
    assert len(at.get("plotly_chart")) >= 3


def test_every_preset_and_the_new_instance_button_do_not_raise():
    at = _app()
    for name in C.PRESETS:
        at.sidebar.button(key=f"preset_{name}").click().run()
        _ok(at, name)
    at.sidebar.button[-1].click().run()
    _ok(at, "neue Instanz")


def test_sliders_at_their_edges_do_not_raise():
    at = _app()
    for key in ("inst_n", "t_dim"):
        for kante in ("min", "max"):
            s = at.sidebar.slider(key=key)
            wert = int(getattr(s, kante))
            s.set_value(wert).run()
            _ok(at, key, kante)
            assert at.sidebar.slider(key=key).value == wert


def test_every_delta_does_not_raise():
    at = _app()
    for delta in C.DELTA_OPTIONEN:
        at.sidebar.select_slider(key="delta_wahl").set_value(delta).run()
        _ok(at, delta)


def test_every_family_and_dimension_does_not_raise():
    at = _app()
    for familie in C.FAMILIEN_OPTIONEN:
        at.sidebar.selectbox(key="fam_wahl").set_value(familie).run()
        _ok(at, familie)
    at.sidebar.selectbox(key="fam_wahl").set_value("Q")
    for n in (5, 20, 25):
        at.sidebar.select_slider(key="n_dim").set_value(n).run()
        _ok(at, n)


def test_every_basis_choice_does_not_raise():
    at = _app()
    for basis in C.BASIS_OPTIONEN:
        at.sidebar.selectbox(key="basis_wahl").set_value(basis).run()
        _ok(at, basis)


def test_own_basis_input_never_raises():
    """Eigene Basis: Fehleingaben (ungleich lange Zeilen, Buchstaben, abhängig, leer, zu groß, zu breit, mehr Zeilen als Einträge) und ein großes Beispiel."""
    at = _app()
    at.sidebar.selectbox(key="basis_wahl").set_value("eigene Basis").run()
    for text in ["1 1; 1", "a b; c d", "1 2; 2 4", "", "1000001 0; 0 1", "1 0 0 0 0 0 0", "3 1; 1 3; 5 5", "123456 789012; 345678 901234"]:
        at.sidebar.text_area(key="eigene_basis").set_value(text).run()
        _ok(at, text)


def test_free_generator_input_never_raises():
    at = _app()
    at.sidebar.selectbox(key="gen_wahl").set_value("frei").run()
    for a, m in [("65539", "2147483648"), ("0", "7"), ("x", "7"), ("5", "2"), ("7", "9" * 41), ("12345678901234567890", "1" + "0" * 30)]:
        at.sidebar.text_input(key="a_frei").set_value(a)
        at.sidebar.text_input(key="m_frei").set_value(m).run()
        _ok(at, a, m)


def test_worst_case_at_the_slider_maximum_stays_within_the_time_limit():
    """Größte Dimension (n = 30, eine Instanz, Familie P: die langsamste), größtes t: unter 60 Sekunden lokal (Cloud mal 3)."""
    at = _app()
    at.sidebar.selectbox(key="fam_wahl").set_value("P")
    at.sidebar.select_slider(key="n_dim").set_value(30)
    at.sidebar.slider(key="t_dim").set_value(C.T_MAX)
    at.sidebar.selectbox(key="gen_wahl").set_value("a = 6 364 136 223 846 793 005, m = 2^64")
    start = time.time()
    at.run()
    dauer = time.time() - start
    _ok(at)
    assert dauer < 60, dauer
