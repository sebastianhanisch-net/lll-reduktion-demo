"""Die eingefrorene Datei gegen den Code: Stichproben der Rohmessung (`tools/roh.json`) neu gerechnet, die Verdichtung neu gebildet, `--check` grün."""

import json
from pathlib import Path

import pytest

import lrd_eingefroren as FZ
import lrd_mess as M

ROOT = Path(__file__).resolve().parent.parent
ROH = json.loads((ROOT / "tools" / "roh.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("familie,n", [("Q", 5), ("D", 5), ("Z", 5), ("P", 5), ("Q", 10), ("P", 10)])
def test_erste_instanzen_der_rohmessung_neu_gerechnet(familie, n):
    neu = M.messe_zelle(familie, n, 3)
    assert neu == ROH["schranke"][f"{familie}/{n}"][:3]


def test_verdichtung_stimmt_mit_der_rohmessung():
    import importlib.util

    spec = importlib.util.spec_from_file_location("aggregieren", ROOT / "tools" / "aggregieren.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for key in ("Q/5", "D/30", "P/20"):
        fam, n = key.split("/")
        roh = ROH["schranke"][key]
        for dk in ("3/4", "99/100"):
            assert mod.zelle(roh, dk, int(n)) == FZ.zelle(fam, int(n), dk)


def test_check_der_eingefrorenen_datei_ist_gruen():
    geprueft, abweichungen = FZ._check()
    assert abweichungen == [] and geprueft >= 8


def test_zugriff_auf_jede_zelle():
    for n in (5, 10, 15, 20, 25, 30):
        for dk in ("1/2", "3/4", "9/10", "99/100", "1"):
            for fam in "QDZP":
                assert FZ.zelle(fam, n, dk)["instanzen"] > 0
            assert FZ.zelle_gepoolt(n, dk)["instanzen"] > 0
