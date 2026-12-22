"""Presets: Vollständigkeit, gültige Werte, Standard-Preset = Standardeinstellungen; jedes Preset führt zur Basis, die der Plan nennt."""

import pytest

import lrd_constants as C
import lrd_live as LV
import lrd_presets as P


def test_every_preset_has_help_and_only_known_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) <= set(P.PRESET_KEYS), name
        assert {"basis", "delta"} <= set(preset), name
        assert C.PRESET_HELP[name]


def test_preset_values_are_valid_choices():
    for preset in C.PRESETS.values():
        assert preset["basis"] in C.BASIS_OPTIONEN and preset["delta"] in C.DELTA_OPTIONEN
        if "gen" in preset:
            assert preset["gen"] in C.GENERATOR_OPTIONEN and C.T_MIN <= preset["t"] <= C.T_MAX


def test_default_preset_equals_the_default_settings():
    erstes = C.PRESETS[next(iter(C.PRESETS))]
    assert erstes["basis"] == P.SETTING_SPECS["basis_wahl"].default and erstes["delta"] == P.SETTING_SPECS["delta_wahl"].default


def test_setting_specs_cover_every_preset_key():
    assert set(P.PRESET_KEYS.values()) <= set(P.SETTING_SPECS)


def test_all_defaults_are_inside_their_own_bounds_or_choices():
    for key, spec in P.SETTING_SPECS.items():
        if spec.choices is not None:
            assert spec.default in spec.choices, key
        if spec.lo is not None:
            assert spec.lo <= spec.default <= spec.hi, key


def test_seed_range_is_the_agreed_one():
    """Zufalls-Seed der App ab 9000 (9001 Standard), Mess-Seeds der Demo ab 10 200 000: kein Überlapp."""
    assert (C.SEED_MIN, C.SEED_STANDARD) == (9000, 9001)
    assert C.SEED_MAX < 10_200_000


@pytest.mark.parametrize("name,vert,red", [("A: Beispiel von Hand (3D)", 2, 3), ("B: schon reduziert, nicht kürzest (2D)", 0, 0), ("G: gesuchte Basis (3D)", 0, 0)])
def test_the_hand_presets_give_the_planned_counts(name, vert, red):
    B, _, fehler = LV.basis_aus_wahl(C.PRESETS[name]["basis"], "")
    assert not fehler
    r = LV.reduziere(B, LV.delta_wert(C.PRESETS[name]["delta"]))
    assert (r["vert"], r["red"]) == (vert, red)


def test_the_randu_presets_give_the_planned_values():
    t3, t4 = (LV.basis_aus_wahl(C.PRESETS[f"RANDU, t = {t}"]["basis"], "")[0] for t in (3, 4))
    r3, r4 = LV.reduziere(t3, LV.delta_wert("3/4")), LV.reduziere(t4, LV.delta_wert("3/4"))
    assert (r3["ende2"], r3["lam2"]) == (118, 118) and (r4["ende2"], r4["lam2"]) == (118, 116)
