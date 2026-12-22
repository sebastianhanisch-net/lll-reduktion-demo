"""Konstanten: Regler-Grenzen, feste Annahmen, Farben und Presets.

Gitter = Menge aller ganzzahligen Kombinationen der Zeilen einer Basis. δ ist der Parameter der LLL-Reduktion, 1/4 < δ ≤ 1."""

# --- Reglerwerte --------------------------------------------------------------------------------------------------------------------------
BASIS_OPTIONEN = (
    "A: Beispiel von Hand (3D)",
    "B: schon reduziert, nicht kürzest (2D)",
    "G: gesuchte Basis (3D)",
    "RANDU, t = 3",
    "RANDU, t = 4",
    "eigene Basis",
)
DELTA_OPTIONEN = ("1/2", "3/4", "9/10", "99/100", "1")
FAMILIEN_OPTIONEN = ("Q", "D", "Z", "P")
N_OPTIONEN = (5, 10, 15, 20, 25, 30)
N_LIVE_MEHRERE = 20          # bis hierher mehrere Instanzen live, darüber genau eine (Rechenzeit, Plan: Cloud mal 3)
INST_MIN, INST_MAX, INST_STANDARD = 1, 12, 6
GENERATOR_OPTIONEN = ("RANDU", "a = 1 664 525, m = 2^32", "MINSTD", "a = 6 364 136 223 846 793 005, m = 2^64", "frei")
GENERATOREN = {
    "RANDU": (65539, 1 << 31),
    "a = 1 664 525, m = 2^32": (1664525, 1 << 32),
    "MINSTD": (16807, (1 << 31) - 1),
    "a = 6 364 136 223 846 793 005, m = 2^64": (6364136223846793005, 1 << 64),
}
T_MIN, T_MAX, T_STANDARD = 3, 8, 3
SEED_MIN, SEED_MAX, SEED_STANDARD = 9000, 999999, 9001   # Abstimmung der App ab 9000; Mess-Seeds liegen bei 10 200 000 und höher
EIGENE_BASIS_STANDARD = "1 1 1; -1 0 2; 3 5 6"
EIGENE_BASIS_BETRAG = 10 ** 6   # Obergrenze |x| für eigene Einträge
EIGENE_BASIS_MAX_N = 6          # eigene Basis höchstens 6 Zeilen (Schrittansicht in Brüchen)
FREI_MAX_ZIFFERN = 40           # a und m im Spektraltest „frei“: höchstens so viele Dezimalstellen
KNOTEN_LIMIT_LIVE = 300_000     # Aufzählung in der App bricht hier ab (Meldung statt Hänger)

# Komplexität am Reglermaximum (DEMO-PLAYBOOK §1c): LLL in ganzen Zahlen etwa O(n⁴ · log B) Operationen, Aufzählung exponentiell in n (Knotenlimit),
# Schrittansicht in Brüchen O(Schritte · n³) mit n ≤ 6.

# --- Farben -------------------------------------------------------------------------------------------------------------------------------
COLOR_VORHER = "#b04a3a"
COLOR_NACHHER = "#2F6B65"
COLOR_GRAU = "rgba(150,150,150,0.55)"
COLOR_LINIE = "#4c78a8"

# --- Presets: jeder Eintrag setzt Basis und δ der Schrittansicht (und beim RANDU den Spektraltest); alle übrigen Regler stehen auf ihrem Standard ---------------------
PRESETS = {
    "A: Beispiel von Hand (3D)": {"basis": "A: Beispiel von Hand (3D)", "delta": "3/4"},
    "B: schon reduziert, nicht kürzest (2D)": {"basis": "B: schon reduziert, nicht kürzest (2D)", "delta": "3/4"},
    "G: gesuchte Basis (3D)": {"basis": "G: gesuchte Basis (3D)", "delta": "3/4"},
    "RANDU, t = 3": {"basis": "RANDU, t = 3", "delta": "3/4", "gen": "RANDU", "t": 3},
    "RANDU, t = 4": {"basis": "RANDU, t = 4", "delta": "3/4", "gen": "RANDU", "t": 4},
}
PRESET_HELP = {
    "A: Beispiel von Hand (3D)": "Drei Vektoren in drei Dimensionen, δ = 3/4: zwei Vertauschungen, drei Größenreduktionen; der Plan rechnet jede Zahl von Hand nach.",
    "B: schon reduziert, nicht kürzest (2D)": "Zwei Vektoren (200, 0) und (100, 142): nach der Definition reduziert (δ = 3/4), aber der erste Vektor ist nicht der kürzeste.",
    "G: gesuchte Basis (3D)": "Eine von Hand gesuchte Basis aus ganzen Zahlen bis 15, die LLL mit δ = 3/4 unverändert lässt und deren erster Vektor 1,55-mal zu lang ist.",
    "RANDU, t = 3": "Das duale Gitter des Zufallsgenerators RANDU in drei Dimensionen: LLL findet den kürzesten Vektor (Länge² 118).",
    "RANDU, t = 4": "Dasselbe Gitter in vier Dimensionen: LLL mit δ = 3/4 liefert 118, der kürzeste Vektor hat 116.",
}
