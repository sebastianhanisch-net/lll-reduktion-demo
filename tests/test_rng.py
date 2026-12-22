"""`lrd_rng.py` ist die Vorlage aus dem Website-Repo (Byte für Byte, nur im Dateinamen steht das Präfix), und SplitMix64 stimmt mit den Referenzwerten."""

from pathlib import Path

import lrd_rng as R

ROOT = Path(__file__).resolve().parent.parent
VORLAGE = ROOT.parent / "sebastianhanisch-website" / "tools" / "templates" / "rng_splitmix64_exact.py"


def test_kopie_der_vorlage():
    if not VORLAGE.exists():
        import pytest

        pytest.skip("Vorlage nicht erreichbar (Demo-Repo allein ausgecheckt)")
    assert (ROOT / "lrd_rng.py").read_bytes() == VORLAGE.read_bytes()


def test_referenzwerte_splitmix64():
    """Erste Ausgaben von SplitMix64 mit Seed 0 (Referenzimplementierung von Vigna, aus dem Gedächtnis; die Kopie-Prüfung oben sichert die Herkunft)."""
    g = R.SplitMix64(0)
    assert [g.next_u64() for _ in range(3)] == [0xE220A8397B1DCDAF, 0x6E789E6AA1B965F4, 0x06C45D188009454F]


def test_below_ist_im_bereich_und_deterministisch():
    a, b = R.SplitMix64(10_200_000), R.SplitMix64(10_200_000)
    xs = [a.below(7) for _ in range(200)]
    assert xs == [b.below(7) for _ in range(200)] and set(xs) == set(range(7))
