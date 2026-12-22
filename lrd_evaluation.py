"""Kennzahlen und Verdikte der Demo. Jedes Verdikt ist eine reine Funktion `verdict_*(…) -> (Art, Text)` mit Art in {"success", "info", "warning"};
die App ruft `getattr(st, Art)(Text)`. Zahlen im Text stammen aus den Argumenten (Messwerten) oder aus dem Text-Beleg in der README.

Konvention: **Gitter** = Menge aller ganzzahligen Kombinationen der Basiszeilen. δ steht in jedem Satz, der eine Zahl nennt."""

import math
from fractions import Fraction as F


def zahl(x, stellen=2):
    """Zahl mit deutschem Dezimalkomma und Tausenderpunkt (ganze Zahlen ohne Nachkommastellen)."""
    if isinstance(x, int) or (isinstance(x, float) and x.is_integer() and abs(x) >= 1000):
        return f"{int(x):,}".replace(",", ".")
    if isinstance(x, F):
        x = float(x)
    s = f"{x:,.{stellen}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def delta_text(delta):
    """δ als Bruch (3/4, 99/100, 1)."""
    d = F(delta)
    return "1" if d == 1 else f"{d.numerator}/{d.denominator}"


def schranke(delta, n):
    """Bewiesene Garantie ‖b₁‖/λ₁ ≤ α^((n−1)/2) mit α = 1/(δ − 1/4), gleich (2/√(4δ−1))^(n−1). Keine Erwartung, ein Höchstwert."""
    d = F(delta)
    if not (F(1, 4) < d <= 1):
        raise ValueError("δ muss in (1/4, 1] liegen")
    return float(1 / (d - F(1, 4))) ** ((n - 1) / 2)


def hermite_faktor(norm2_b1, det_abs, n):
    """Wurzel-Hermite-Faktor (‖b₁‖/det^(1/n))^(1/n) mit ‖b₁‖² = norm2_b1 und det = det_abs (ganze Zahlen)."""
    return (float(norm2_b1) ** 0.5 / float(det_abs) ** (1.0 / n)) ** (1.0 / n)


def verhaeltnis(norm2_b1, lambda2):
    """‖b₁‖/λ₁ aus den Quadraten (ganze Zahlen); 1,0 genau dann, wenn b₁ ein kürzester Vektor ist."""
    if lambda2 <= 0:
        raise ValueError("λ₁² muss positiv sein")
    return math.sqrt(F(norm2_b1, lambda2)) if norm2_b1 != lambda2 else 1.0


# --- Eingabe -----------------------------------------------------------------------------------------------------------------------------


def parse_basis(text, max_zeilen=6, max_betrag=10 ** 6):
    """Eigene Basis aus Text: Zeilen durch „;“ oder Zeilenumbruch, Einträge durch Leerzeichen oder Komma. Gibt (Basis, Fehlertext) zurück; bei Fehler ist Basis None."""
    zeilen = [z.strip() for z in text.replace(";", "\n").splitlines() if z.strip()]
    if not zeilen:
        return None, "Die Basis ist leer: mindestens eine Zeile eingeben."
    if len(zeilen) > max_zeilen:
        return None, f"Höchstens {max_zeilen} Zeilen: die Schrittansicht rechnet in Brüchen und wird sonst unleserlich."
    B = []
    for z in zeilen:
        try:
            B.append([int(x) for x in z.replace(",", " ").split()])
        except ValueError:
            return None, f"„{z}“ enthält etwas, das keine ganze Zahl ist."
    if len({len(r) for r in B}) != 1:
        return None, "Alle Zeilen brauchen gleich viele Einträge."
    if len(B[0]) > max_zeilen:
        return None, f"Höchstens {max_zeilen} Einträge je Zeile."
    if len(B) > len(B[0]):
        return None, "Mehr Zeilen als Einträge je Zeile: die Zeilen können nicht unabhängig sein."
    if any(abs(x) > max_betrag for r in B for x in r):
        return None, f"Einträge höchstens {zahl(max_betrag)} im Betrag."
    return B, ""


# --- Verdikte (reine Funktionen; Art in {"success", "info", "warning"}) -----------------------------------------------------------------


def verdict_schritt(name, delta, norm2_start, norm2_ende, lambda2, vertauschungen, reduktionen, abgebrochen=False):
    """Experiment 1: Ergebnis der Reduktion einer Basis. lambda2 = λ₁² (ganze Zahl) oder None (nicht bestimmt)."""
    if norm2_ende is None:
        return "info", "Keine Basis: eine Basis eingeben oder ein Beispiel laden."
    d = delta_text(delta)
    if vertauschungen == 0 and reduktionen == 0:
        kopf = f"{name} ist für δ = {d} schon reduziert (keine Vertauschung, keine Größenreduktion), ‖b₁‖² = {zahl(norm2_ende)}"
    else:
        kopf = (f"{name}: reduziert nach {zahl(vertauschungen)} Vertauschungen und {zahl(reduktionen)} Größenreduktionen (δ = {d}), "
                f"‖b₁‖² ging von {zahl(norm2_start)} auf {zahl(norm2_ende)}")
    if lambda2 is None:
        return "info", kopf + ("; der kürzeste Vektor ist nicht bestimmt (Knotenlimit der Aufzählung erreicht)." if abgebrochen else ".")
    if norm2_ende == lambda2:
        return "success", kopf + f" und gleich λ₁² = {zahl(lambda2)}: b₁ ist hier ein kürzester Vektor (Zufall der Instanz, nicht Garantie)."
    q = verhaeltnis(norm2_ende, lambda2)
    return "warning", (kopf + f"; der kürzeste Vektor hat {zahl(lambda2)}, b₁ ist {zahl(q)}-mal so lang. "
                       "Reduziert heißt nicht: b₁ ist der kürzeste.")


GEGENFAELLE = ("Z", "P")  # die Familien, die die README als Gegenfall führt (b₁ ist dort schon bei δ ≥ 3/4 in jeder Instanz ein kürzester Vektor)


def _prozent(x):
    """x ist schon in Prozent: kleine Werte mit mehr Nachkommastellen, damit eine Untergrenze nicht als 0,00 erscheint."""
    return zahl(x, 3 if x < 0.1 else (2 if x < 10 else 1))


def verdict_verhaeltnis(familie, n, delta, verhaelt, schr, gleich=None):
    """Experiment 2: ‖b₁‖/λ₁ je Instanz. verhaelt: Liste der Verhältnisse (leer: keine Instanz), schr: die Garantie für (δ, n).
    „Gegenfall“ sagt der Text nur für Z und P; für Q und D heißt Verhältnis 1,0 nur: in diesen Instanzen ist b₁ ein kürzester Vektor.
    Das Verhältnis ÷ Garantie hat die Untergrenze 1 ÷ Garantie und wird mit ihr zusammen genannt."""
    if not verhaelt:
        return "info", "Keine Instanz gemessen."
    d = delta_text(delta)
    k, groesst = len(verhaelt), max(verhaelt)
    inst = "Instanz" if k == 1 else "Instanzen"
    if groesst == 1.0:
        alle = "der einzigen Instanz" if k == 1 else f"allen {zahl(k)} Instanzen"
        text = f"Kein Effekt: ‖b₁‖ = λ₁ in {alle} der Familie {familie} (n = {n}, δ = {d}); die Garantie von {zahl(schr)} wird nicht erreicht."
        if familie in GEGENFAELLE:
            return "info", text + " Diese Familie ist ein Gegenfall: dort ist die Basis leicht zu kürzen."
        return "info", text + " Das beschreibt nur diese Instanzen, keine Eigenschaft der Familie."
    text = (f"Familie {familie}, n = {n}, δ = {d}: größtes Verhältnis ‖b₁‖/λ₁ = {zahl(groesst)} in {zahl(k)} {inst}; Verhältnis ÷ bewiesene Garantie "
            f"{zahl(schr)} = {_prozent(100 * groesst / schr)} % (jede Basis liegt dabei mindestens bei 1 ÷ Garantie = "
            f"{_prozent(100 / schr)} %, denn ‖b₁‖/λ₁ ist mindestens 1).")
    if gleich is not None:
        text += f" In {zahl(gleich)} von {zahl(k)} {inst} ist b₁ ein kürzester Vektor."
    return ("success" if groesst < 2 else "warning"), text + " Das beschreibt diese Instanzen; die Garantie ist ein Höchstwert, keine Erwartung."


def verdict_delta(delta, zeilen):
    """Experiment 3: zeilen = {δ-Text: (Vertauschungen Median, größtes Verhältnis)} für die gewählte Familie und n; delta ist das hervorgehobene δ."""
    if not zeilen:
        return "info", "Keine Zeile in der Tabelle."
    d = delta_text(delta)
    v, g = zeilen[d]
    text = f"δ = {d}: Median {zahl(v)} Vertauschungen, größtes Verhältnis ‖b₁‖/λ₁ = {zahl(g)}."
    if d == "1" and "99/100" in zeilen:
        v2, g2 = zeilen["99/100"]
        text += f" Gegen δ = 99/100 ({zahl(v2)} Vertauschungen, {zahl(g2)}): {zahl(v / v2, 2)}-facher Aufwand, "
        text += "nicht immer ein besseres größtes Verhältnis." if g >= g2 else "hier ein kleineres größtes Verhältnis; in einigen anderen Zellen ist es größer."
        return "info", text
    if d == "1/2":
        return "warning", text + " δ = 1/2 ist ein Gegenfall: die Garantie 2^(n−1) ist viel schwächer und die Messung folgt ihr nicht mehr verlässlich."
    return "success", text


def verdict_spektral(name, t, lll75, lll99, wahr):
    """Experiment 4: ν_t² nach LLL(3/4), LLL(99/100) und wahr (Aufzählung)."""
    if wahr is None:
        return "info", "Der kürzeste Vektor ist hier nicht bestimmt (Knotenlimit der Aufzählung)."
    if lll75 == wahr and lll99 == wahr:
        return "success", f"{name}, t = {t}: beide δ finden den kürzesten Vektor, ν² = {zahl(wahr)}."
    if lll99 == wahr:
        return "warning", f"{name}, t = {t}: LLL(δ = 3/4) liefert {zahl(lll75)}, LLL(δ = 99/100) und die Aufzählung {zahl(wahr)}."
    return "warning", (f"{name}, t = {t}: LLL liefert {zahl(lll75)} (δ = 3/4) und {zahl(lll99)} (δ = 99/100), der kürzeste Vektor hat {zahl(wahr)}; "
                       "der Spektraltest aus der LLL-Ausgabe allein wäre hier zu schwach.")


def verdict_falle(n, max_zufall, schr, gesucht):
    """Experiment 5: gesucht = [(n, δ-Text, Verhältnis, Anteil an der Garantie)] (gesuchte Basen); max_zufall = größtes Verhältnis der Zufallsgitter (n, δ = 3/4)."""
    if not gesucht:
        return "info", "Keine gesuchten Basen vorhanden."
    spanne = [a for _, _, _, a in gesucht]
    return "warning", (f"Zufallsgitter bleiben weit unter der Garantie: n = {n}, δ = 3/4: größtes Verhältnis {zahl(max_zufall)} von erlaubten {zahl(schr)}. "
                       f"Gesuchte Basen in n = 3 bis 5 erreichen {zahl(min(spanne), 2)} bis {zahl(max(spanne), 2)} der Garantie (Verhältnis ÷ Garantie; jede Basis liegt mindestens bei 1 ÷ Garantie). "
                       "Ob gesuchte Basen bei großem n der Garantie nahe kommen, ist hier nicht gemessen.")


def verdict_gleitkomma(art, t, bits, einfach, wiederholt, gesamt):
    """Experiment 6: Zahl der exakt als reduziert geprüften Ausgaben von `gesamt` Instanzen (einfache Fassung gegen Wiederholung)."""
    if gesamt <= 0:
        return "info", "Keine Instanzen."
    text = (f"{art}, t = {t}, b = {bits}: eine einfache Fassung (ein Größenreduktionsdurchgang je Schritt) reduziert {zahl(einfach)} von {zahl(gesamt)}, "
            f"mit wiederholter Größenreduktion {zahl(wiederholt)} von {zahl(gesamt)} (exakt geprüft); beide Fassungen terminieren ohne Meldung.")
    if einfach == gesamt:
        return "info", text + " Hier kein Effekt: die Zahlen reichen noch aus."
    if wiederholt == gesamt:
        return "warning", text + " Der Fehler liegt in der einfachen Fassung, nicht im Gleitkomma an sich; gemessen ist nur diese eine Fassung auf einer Instanzart."
    return "warning", text
