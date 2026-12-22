"""Permalink (Begrenzen), Presets und Zufalls-Seed-Button (Standardmuster aus dem Demo-Portfolio).

Regler, die nur unter einer Bedingung gezeichnet werden (`inst_n` bei n ≤ 20, `eigene_basis` bei „eigene Basis“, `a_frei` und `m_frei` beim
Generator „frei“), stehen ebenfalls in SETTING_SPECS: ihre Änderung hebt die Markierung des Presets auf. Die App liest ihren Wert nur aus dem
zurückgegebenen Widget-Wert, nie direkt aus dem Session State (DEMO-PLAYBOOK §3, ausblendbare Regler)."""

import random
from dataclasses import dataclass

import streamlit as st

import lrd_constants as C


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: type
    default: object
    lo: float | None = None
    hi: float | None = None
    choices: tuple | None = None


SETTING_SPECS = {
    "basis_wahl": SettingSpec("bw", str, C.PRESETS[next(iter(C.PRESETS))]["basis"], choices=C.BASIS_OPTIONEN),
    "delta_wahl": SettingSpec("d", str, "3/4", choices=C.DELTA_OPTIONEN),
    "eigene_basis": SettingSpec("eb", str, C.EIGENE_BASIS_STANDARD),
    "fam_wahl": SettingSpec("f", str, "Q", choices=C.FAMILIEN_OPTIONEN),
    "n_dim": SettingSpec("n", int, 10, choices=C.N_OPTIONEN),
    "inst_n": SettingSpec("i", int, C.INST_STANDARD, C.INST_MIN, C.INST_MAX),
    "gen_wahl": SettingSpec("g", str, "RANDU", choices=C.GENERATOR_OPTIONEN),
    "t_dim": SettingSpec("t", int, C.T_STANDARD, C.T_MIN, C.T_MAX),
    "a_frei": SettingSpec("a", str, "65539"),
    "m_frei": SettingSpec("m", str, "2147483648"),
    "seed_input": SettingSpec("seed", int, C.SEED_STANDARD, C.SEED_MIN, C.SEED_MAX),
}
PRESET_KEYS = {"basis": "basis_wahl", "delta": "delta_wahl", "gen": "gen_wahl", "t": "t_dim"}


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def bounds(state_key):
    spec = SETTING_SPECS[state_key]
    return spec.lo, spec.hi


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen, auf die Reglergrenzen begrenzt; unbekannte Auswahlwerte werden ignoriert."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            try:
                value = spec.caster(qp[spec.url_param])
            except (ValueError, TypeError):
                continue
            if spec.choices is not None and value not in spec.choices:
                continue
            if spec.lo is not None:
                value = max(spec.lo, value)
            if spec.hi is not None:
                value = min(spec.hi, value)
            st.session_state[state_key] = value
    st.session_state["permalink_loaded"] = True


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, value in values.items():
            st.query_params[SETTING_SPECS[state_key].url_param] = str(value)
    except Exception:
        pass


def apply_preset(name):
    """Setzt JEDEN Regler: ein Preset ohne Eintrag für einen Regler meint dessen Standardwert (wie `aktives_preset`).
    Sonst bliebe der alte Reglerwert stehen, und Markierung und angezeigter Fall stimmten nicht überein."""
    preset = C.PRESETS[name]
    gesetzt = {state_key: preset.get(key) for key, state_key in PRESET_KEYS.items()}
    for state_key, spec in SETTING_SPECS.items():
        wert = gesetzt.get(state_key)
        st.session_state[state_key] = spec.default if wert is None else wert


def aktives_preset():
    """Name des Presets, dessen Werte GENAU den aktuellen Einstellungen entsprechen, sonst None.

    Zustandslos: verglichen wird jeder Regler aus SETTING_SPECS (ein Preset ohne Eintrag für einen Regler meint dessen
    Standardwert) mit dem Session State."""
    preset_key_of = {state_key: key for key, state_key in PRESET_KEYS.items()}
    for name, preset in C.PRESETS.items():
        if all(
            st.session_state.get(state_key, spec.default) == preset.get(preset_key_of.get(state_key), spec.default)
            for state_key, spec in SETTING_SPECS.items()
        ):
            return name
    return None


def sidebar_presets():
    """Schnellstart oben in der Seitenleiste; das aktive Preset ist hervorgehoben (`type="primary"`)."""
    if not C.PRESETS:
        return
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispiel laden (setzt Basis, δ und beim RANDU den Spektraltest):")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(
            name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
            type="primary" if aktiv == name else "secondary",
        )


def randomize_seed():
    st.session_state["seed_input"] = random.randint(C.SEED_MIN, C.SEED_MAX)
