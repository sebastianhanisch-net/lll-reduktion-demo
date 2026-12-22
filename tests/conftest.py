"""Gemeinsamer Importpfad: der Wurzelordner der Demo (und der Testordner mit dem Orakel) stehen im Suchpfad."""

import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
for p in (WURZEL, WURZEL / "tests"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
