"""Live-Rechnungen der App (ohne Streamlit, damit Tests sie direkt aufrufen): Basiswahl, Reduktion mit Kennzahlen, Verhältnisse je Instanz, Spektraltest.

Alles ist durch Knotenlimit und Instanzzahl beschränkt (lrd_constants.py), damit die Reglermaxima in der Cloud nicht hängen."""

from fractions import Fraction as F

import lrd_constants as C
import lrd_enum as E
import lrd_evaluation as V
import lrd_instanz as I
import lrd_lll as L
import lrd_mess as M
import lrd_schritte as S

SCHRITTE_MAX_VERT = 60   # darüber zeigt die Schrittansicht nur das Ergebnis (jeder Schritt rechnet Brüche neu)


def delta_wert(text):
    """„3/4“ → Fraction; nur die Werte aus DELTA_OPTIONEN."""
    if text not in C.DELTA_OPTIONEN:
        raise ValueError(f"δ = {text} ist nicht vorgesehen")
    return F(text)


def basis_aus_wahl(wahl, eigene_text):
    """(Basis, Name, Fehlertext) zur Wahl im Regler; bei Fehler ist die Basis None."""
    if wahl == "eigene Basis":
        B, fehler = V.parse_basis(eigene_text, C.EIGENE_BASIS_MAX_N, C.EIGENE_BASIS_BETRAG)
        return B, "Die eigene Basis", fehler
    festen = {C.BASIS_OPTIONEN[0]: I.BASIS_A, C.BASIS_OPTIONEN[1]: I.BASIS_B, C.BASIS_OPTIONEN[2]: I.BASIS_G}
    if wahl in festen:
        return [r[:] for r in festen[wahl]], "Die Basis " + wahl.split(":")[0], ""
    t = {C.BASIS_OPTIONEN[3]: 3, C.BASIS_OPTIONEN[4]: 4}[wahl]
    return I.spektral_basis(*I.RANDU, t), f"Das duale Gitter von RANDU in t = {t}", ""


def reduziere(B, delta):
    """Reduktion und Kennzahlen: dict mit basis, vert, red, start2, ende2, lam2 (None bei Abbruch/abhängig), abgebrochen, fehler, verlauf (nur bei wenigen Schritten)."""
    try:
        e = L.lll(B, delta)
    except L.BasisAbhaengig:
        return {"fehler": "Die Zeilen sind linear abhängig: das ergibt kein Gitter dieser Dimension."}
    ende = e.basis
    r99 = L.lll(B, (99, 100)).basis
    z = E.aufzaehlen(r99, modus="loes", limit=C.KNOTEN_LIMIT_LIVE)
    out = {"basis": ende, "vert": e.vertauschungen, "red": e.reduktionen, "start2": sum(x * x for x in B[0]), "ende2": sum(x * x for x in ende[0]),
           "lam2": None if z.abgebrochen else int(z.bester[1]), "abgebrochen": z.abgebrochen, "fehler": "", "verlauf": None}
    if e.vertauschungen <= SCHRITTE_MAX_VERT:
        try:
            out["verlauf"] = S.lll_schritte(B, delta)
        except RuntimeError:
            out["verlauf"] = None
    return out


def live_verhaeltnisse(familie, n, delta, anzahl, seed):
    """‖b₁‖/λ₁ je Instanz für δ = delta: (Liste der Verhältnisse, Anzahl Instanzen mit b₁ kürzest, Abbrüche). Instanz nr hat den Zufalls-Seed seed + nr."""
    verh, gleich, abbr = [], 0, 0
    for nr in range(anzahl):
        rec = M.messe_instanz(I.instanz(familie, n, seed + nr), ((delta.numerator, delta.denominator),), C.KNOTEN_LIMIT_LIVE)
        if rec.get("abbruch"):
            abbr += 1
            continue
        b1 = rec["delta"]["%d/%d" % (delta.numerator, delta.denominator)]["b1"]
        verh.append(V.verhaeltnis(b1, rec["lam2"]))
        gleich += b1 == rec["lam2"]
    return verh, gleich, abbr


def spektral_zeile(a, m, t):
    """(t, ν² nach LLL(3/4), nach LLL(99/100), wahr oder None) für das Gitter des Generators (a, m) in t Dimensionen."""
    B = I.spektral_basis(a, m, t)
    n75 = sum(x * x for x in L.lll(B, (3, 4)).basis[0])
    r99 = L.lll(B, (99, 100)).basis
    z = E.aufzaehlen(r99, modus="loes", limit=C.KNOTEN_LIMIT_LIVE)
    return (t, n75, sum(x * x for x in r99[0]), None if z.abgebrochen else int(z.bester[1]))


def generator_aus_wahl(wahl, a_text, m_text):
    """(a, m, Fehlertext) zur Wahl; „frei“ prüft die Texteingabe (positive ganze Zahlen, höchstens FREI_MAX_ZIFFERN Stellen, m ≥ 3, 1 ≤ a < m)."""
    if wahl != "frei":
        a, m = C.GENERATOREN[wahl]
        return a, m, ""
    try:
        a, m = int(a_text.replace(" ", "")), int(m_text.replace(" ", ""))
    except ValueError:
        return None, None, "a und m müssen ganze Zahlen sein."
    if len(str(abs(a))) > C.FREI_MAX_ZIFFERN or len(str(abs(m))) > C.FREI_MAX_ZIFFERN:
        return None, None, f"Höchstens {C.FREI_MAX_ZIFFERN} Dezimalstellen."
    if m < 3 or not (1 <= a < m):
        return None, None, "Es muss m ≥ 3 und 1 ≤ a < m gelten."
    return a, m, ""
