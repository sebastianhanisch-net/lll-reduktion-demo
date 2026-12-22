# LLL: wie gut ist die reduzierte Basis wirklich? – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-lll-reduktion-demo.streamlit.app/)** (Adresse ab dem Deploy; bis dahin lokal mit `streamlit run app.py`)

Stück 2 von 7 der Linie **Gitterreduktion erklärt** in der „Konzepte“-Reihe für die Website „Sebastian Hanisch – Operations Research und Machine Learning“ (Bereich Kombinatorik). Vorgänger ist die exakte Reduktion in zwei Dimensionen (Stück 1), Nachfolger sind der kürzeste Vektor (Stück 3), die Verwendung für Rundungsfragen (Stück 4) und der Basiswechsel am Polytop (Stück 5). Das Stück ist **Besitzer** der Module `lrd_lll.py` (ganzzahlige LLL) und `lrd_enum.py` (Aufzählung), die die Stücke 3 bis 7 byteweise kopieren.

**Gitter** heißt hier: die Menge aller ganzzahligen Kombinationen der Zeilen einer Basis. **LLL** ist die Reduktion nach Lenstra, Lenstra und Lovász (nicht das Lovász Local Lemma). Jeder Satz mit einer Zahl nennt sein δ; die Vorgabe der Linie ist δ = 99/100.

## Warum dieses Problem

LLL gilt als das Verfahren, das aus einer schiefen Basis eine kurze macht. Bewiesen ist eine Garantie, die mit der Dimension exponentiell schwächer wird (bei δ = 3/4 und n = 30: der erste Vektor höchstens etwa 23 170-mal so lang wie der kürzeste, das ist 2^14,5). Die Kernfrage: **Wie weit ist der erste Vektor der Ausgabe tatsächlich vom kürzesten Vektor entfernt, und was folgt daraus?**

## Modell

* **Reduziert (δ):** |μᵢⱼ| ≤ 1/2 für alle j < i und ‖b\*ₖ‖² ≥ (δ − μ²ₖ,ₖ₋₁)·‖b\*ₖ₋₁‖², δ ∈ (1/4, 1].
* **Garantie:** ‖b₁‖ ≤ (2/√(4δ−1))^(n−1)·λ₁ = α^((n−1)/2)·λ₁ mit α = 1/(δ − 1/4). Ein Höchstwert, keine Erwartung.
* **Verfahren:** ganzzahlige LLL nach Cohen, Algorithmus 2.6.7 (eigene Niederschrift, Gram-Determinanten dᵢ, λᵢⱼ = dⱼ·μᵢⱼ). **Zähleinheit sind die Vertauschungen**, die Größenreduktionen werden daneben gezählt und nie umgerechnet. Die Schrittansicht nutzt eine zweite Fassung in Brüchen (Gram-Schmidt je Schritt neu); beide Fassungen liefern im Test dieselbe Basis und dieselben Zähler.
* **Wahrheit für λ₁:** exakte Aufzählung (Fincke/Pohst, Reihenfolge nach Schnorr/Euchner) mit sinkendem Radius auf der LLL(99/100)-Basis, mit Knotenlimit; Instanzen über dem Limit werden gemeldet und nicht gezählt (in der eingefrorenen Reihe: 0). Die Zugehörigkeit zum Radius und jeder Abstand sind exakt (Gleitkommazahlen wählen nur aus, innerhalb von 10⁻⁶ relativ entscheidet die Bruchrechnung).
* **Familien** (alle erfunden, SplitMix64, `lrd_rng.py`): **Q** q-näres Gitter mit q = 65521, **D** mit q = 257 (je k = ⌊n/2⌋, Hermite-Form), Gegenfälle **Z** (Zⁿ unimodular verdreht) und **P** (q = 1021 mit eingepflanztem kurzem Vektor aus {−1, 0, 1}); dazu das duale Gitter eines Kongruenzgenerators (Spektraltest).
* **Zufalls-Seeds:** die App rechnet mit Seeds ab 9000 (Standard 9001); die eingefrorene Messung nutzt Seeds ab 10 200 000 (Schema in `lrd_instanz.py`).

## Methodik

Sechs Abschnitte, jeder mit einem Live-Verdikt als reine Funktion in `lrd_evaluation.py`:

1. **Eine Basis Schritt für Schritt** (live, n ≤ 6): Beispiel A (3D), B (2D), G (3D), RANDU in t = 3 und 4 oder eine eigene Basis (|x| ≤ 10⁶); δ ∈ {1/2, 3/4, 9/10, 99/100, 1}. Anzeige: Vertauschungen, Größenreduktionen, ‖b₁‖² vorher und nachher, kürzester Vektor, Bild (Ebene) und Profil der Gram-Schmidt-Längen, die Schrittliste in Brüchen (bei höchstens 60 Vertauschungen).
2. **Wie weit ist b₁ vom kürzesten Vektor?** Live für Q, D, Z, P bei n ≤ 20 mit bis zu 12 Instanzen, bei n = 25 und 30 eine Instanz; daneben die eingefrorene Tabelle (Q und D zusammen).
3. **δ: was kostet Genauigkeit?** Eingefrorene Tabelle je Familie und n: Vertauschungen (Median) und größtes Verhältnis je δ; Gegenfall δ = 1/2.
4. **LLL liest den Spektraltest ab:** RANDU, a = 1 664 525 (m = 2³²), MINSTD, a = 6 364 136 223 846 793 005 (m = 2⁶⁴) oder ein freier Generator, t = 3 bis 8: ν² nach LLL(3/4), LLL(99/100) und wahr; eingefroren die Reihe über 200 zufällige Multiplikatoren.
5. **Falle: die Garantie als Erwartung lesen:** gesuchte Basen (Bergsteigen, n = 3 bis 5) gegen Zufallsgitter, dazu die Zählung in zwei Dimensionen.
6. **Reiter Gleitkomma** (eingefroren, zuerst streichbar): eine einfache Fassung (ein Größenreduktionsdurchgang je Schritt) gegen dieselbe Rechnung mit wiederholter Größenreduktion.

## Befunde (gemessen, keine Behauptungen)

Alle Zahlen stammen aus Läufen dieses Ordners (`tools/messen.py` → `tools/roh.json` → `lrd_eingefroren.json`) und stehen in der Tabelle „Zahl → Test“ unten. Es sind Zahlen dieser Familien, dieser Instanzzahlen und dieser Seeds, keine Gesetze.

| Frage | Befund |
|---|---|
| Wie weit ist b₁ vom kürzesten Vektor (Q und D zusammen, n = 30, je 16 Instanzen je Familie)? | Größtes Verhältnis ‖b₁‖/λ₁ = **2,62** bei δ = 3/4 (Garantie 23 170) und **1,25** bei δ = 99/100 (Garantie 78,73); das sind 1,13·10⁻⁴ beziehungsweise 1,6 % der Garantie (Verhältnis ÷ Garantie; jede Basis liegt mindestens bei 1 ÷ Garantie). Eine frühere Messreihe derselben Familien (Plan, andere Seeds) hatte 2,16 und 1,24, die Vormessung 3,86 und 1,28: das größte Verhältnis schwankt von Reihe zu Reihe, ein Maximum der Reihe ist kein Maximum der Familie. |
| Trifft LLL den kürzesten Vektor selbst? | n = 30: **0 von 32** Instanzen bei δ = 3/4, **7 von 32** bei δ = 99/100; n = 10: 38 und 74 von 80. |
| Wächst der Fehler exponentiell mit n, wie die Garantie? | Nicht so schnell wie die Garantie: größtes Verhältnis bei δ = 3/4 von 1,22 (n = 5) über 1,81 (n = 20) auf 2,62 (n = 30); bei δ = 99/100 von 1,04 auf 1,25. Eine Anpassung an die sechs Maxima ergibt grob den Faktor 1,03 je Dimension bei δ = 3/4 gegen 1,41 je Dimension bei der Garantie. Ob das Wachstum exponentiell mit kleiner Basis oder polynomiell ist, kann diese Reihe mit sechs Punkten bis n = 30 nicht unterscheiden. Das beschreibt diese Familien. |
| Was kostet δ? | Median der Vertauschungen (Q, n = 30): **1 183** (δ = 1/2), **2 547,5** (3/4), **4 409** (9/10), **6 966,5** (99/100), **7 288,5** (1). δ = 1 kostete in allen 24 Zellen höchstens das 1,08-Fache von 99/100, hatte aber in **6 von 24 Zellen** ein größeres größtes Verhältnis (Q und D, n = 20, 25, 30; die Unterschiede sind teils klein, das Maximum je Zelle steht auf 16 bis 40 Instanzen): „δ = 1 ist besser“ gilt nicht allgemein. δ = 1/2 ist Gegenfall (größtes Verhältnis bei n = 30: Q 28,8, D 11,8). |
| Gegenfälle Z und P | ‖b₁‖ = λ₁ in jeder Instanz jeder Zelle (n = 5 bis 30) für δ ≥ 3/4; bei δ = 1/2 hat Z Verhältnisse bis 7,35, P bleibt bei 1,0. |
| Wurzel-Hermite-Faktor (‖b₁‖/det^(1/n))^(1/n) | n = 30, Q und D zusammen: 1,015 bis 1,043 (δ = 3/4), 1,010 bis 1,020 (δ = 99/100). Kein asymptotischer Wert; Literaturwerte sind hier nicht nachgeprüft. |
| Spektraltest (Handbeispiel D und Messung) | t = 3: ν² = **118** (RANDU), **2 322 494** (a = 1 664 525, m = 2³²), **408 197** (MINSTD), von beiden δ gefunden (4, 15, 12 Vertauschungen bei δ = 3/4). **RANDU t = 4 bis 8: kürzester Vektor 116; LLL(3/4) liefert 118, LLL(99/100) 116.** MINSTD wird in t = 3 bis 8 jedes Mal gefunden. 200 zufällige ungerade Multiplikatoren (m = 2³¹): Anteil gefunden bei δ = 3/4 gegen 99/100: t = 3 0,88 gegen 1,00; t = 5 0,77 gegen 0,975; t = 8 0,56 gegen 0,935; t = 10 0,56 gegen 0,89; größtes Verhältnis bei 99/100 höchstens 1,12 (200 Multiplikatoren, ein Seed-Satz; Streuung bei 0,56 etwa ±4 Prozentpunkte). |
| Zwei Dimensionen | Alle 27 248 unabhängigen 2×2-Basen mit Einträgen in [−6, 6], δ = 3/4: ‖b₁‖ > λ₁ in **2 064**, größtes (‖b₁‖/λ₁)² = **45/34** (< 4/3 = (2/√3)², die Garantie erlaubt 2; für n = 2 und δ = 3/4 folgt (‖b₁‖/λ₁)² ≤ 4/3 sogar beweisbar, die Garantie 2 ist dort nicht scharf); δ = 99/100 und δ = 1: 0 Fälle, δ = 1 gleich Lagrange in allen. 20 000 Zufallsbasen bis 10⁴: 1 916 (δ = 3/4) und 61 (δ = 99/100). |
| Gesuchte Basen (Bergsteigen, 12 Neustarts, kein Praxisfall) | Anteil an der Garantie (Verhältnis ÷ Garantie; jede Basis liegt mindestens bei 1 ÷ Garantie, das sind 0,50, 0,35, 0,25 bei δ = 3/4 und 0,74, 0,64, 0,55 bei δ = 99/100): n = 3, 4, 5 bei δ = 3/4: 0,79, 0,69, 0,62 (Verhältnisse 1,59, 1,95, 2,49); bei δ = 99/100: 0,85, 0,76, 0,67 (1,14, 1,20, 1,23). Eine Basis aus ganzen Zahlen ≤ 15, die LLL(3/4) unverändert lässt und deren b₁ 1,55-mal zu lang ist: Beispiel G. |
| Gleitkomma (einfache Fassung, Generatorgitter 2ᵇ, δ = 3/4, je Zelle 20 Instanzen, exakt geprüft) | float64, t = 6: 20, 19, 17, 8, 0 von 20 reduziert bei b = 56, 68, 70, 72, 76 (und 0 ab b = 80); t = 10: 9 und 4 bei b = 62 und 64; Decimal(24), t = 6: 20, 6, 2, 0 bei b = 92, 104, 108, 130. **Dieselbe Rechnung mit wiederholter Größenreduktion: 20 von 20 in allen 20 Zellen.** Alle Läufe terminieren ohne Meldung. Gemessen ist nur eine **einfache Fassung** auf einer Instanzart; echte Bibliotheken steuern die Genauigkeit anders. |

## Zahl → Test

| Zahl im README oder in der App | Test (Datei `tests/`, Art) |
|---|---|
| Garantie 23 170, 516,1, 78,73, 64,81, 2²⁹ (n = 30) | `test_claims.py::test_garantie_n30_alle_delta` (exakt); `test_garantie_gleich_der_potenz_form` |
| 1 ÷ Garantie (0,50, 0,35, 0,25; 0,74, 0,64, 0,55) | `test_claims.py::test_anteil_an_der_garantie_hat_die_untergrenze_eins_durch_garantie` (exakt) |
| Faktor 1,03 beziehungsweise 1,41 je Dimension | `test_claims.py::test_wachstum_des_groessten_verhaeltnisses_gegen_die_garantie_je_dimension` (Anpassung an die Datei) |
| Beispiel A: 2 Vertauschungen, 3 Größenreduktionen, μ₃₂ = 1/2 | `test_handbeispiele.py::test_a*` (exakt, gegen Brüche); `test_presets.py::test_the_hand_presets_give_the_planned_counts` |
| Beispiel B: ‖b₁‖² = 40 000, λ₁² = 30 164, schon reduziert | `test_handbeispiele.py::test_b*` (exakt, Kastenaufzählung); `test_verdicts.py` |
| Beispiel G: 388 gegen 162 | `test_handbeispiele.py::test_g*`; `test_verdicts.py::test_schritt_handbeispiel_g_388_gegen_162` |
| RANDU 118 / 116, 2 322 494, 408 197, Vertauschungen 4, 15, 12 | `test_handbeispiele.py::test_d*`; `test_claims.py::test_spektral_namen_generatoren_exakt`; `test_presets.py::test_the_randu_presets_give_the_planned_values` |
| Größtes Verhältnis 2,62 / 1,25, Anteil an der Garantie, Mittel | `test_claims.py::test_n30_groesstes_verhaeltnis_und_anteil_an_der_garantie` (Band); `test_eingefroren.py` rechnet Stichproben der Rohmessung neu (exakt) |
| 0 von 32 und 7 von 32 | `test_claims.py::test_n30_anteil_b1_gleich_kuerzester_vektor` (Band 3 bis 12 für δ = 99/100, exakt 0 für δ = 3/4) |
| Vertauschungen 1 183 bis 7 288,5, wachsen mit δ und n | `test_claims.py::test_vertauschungen_wachsen_mit_delta_und_n` (Bänder) |
| δ = 1: höchstens 1,08-Fache, 6 von 24 Zellen | `test_claims.py::test_delta_eins_kostet_wenig_mehr_und_ist_nicht_immer_besser` (Band 2 bis 8 für die Zählung) |
| Gegenfälle Z, P | `test_claims.py::test_gegenfaelle_z_und_p_*` (exakt) |
| Wurzel-Hermite-Faktor 1,01 bis 1,04 | `test_claims.py::test_wurzel_hermite_faktor_n30_*` (Band) |
| 200 Multiplikatoren | `test_claims.py::test_spektral_multiplikatoren_baender` (Bänder) |
| Gesuchte Basen: reduziert, Verhältnis, Anteil | `test_claims.py::test_gesuchte_basis_ist_reduziert_und_das_verhaeltnis_stimmt` (je Basis neu mit Orakel und Aufzählung gerechnet, exakt); `test_gesuchte_basen_*` (Band) |
| 2×2: 27 248, 2 064, 45/34, 1 916, 61 | `test_claims.py::test_zwei_dimensionen_*` (aus der Datei: exakt bzw. Band); die Zählung selbst entsteht in `tools/messen.py zweid` |
| Gleitkomma: Zellen | `test_gleitkomma.py` (Zellen float64 t = 6 b = 80, t = 3 b = 110, Decimal(24) b = 108 neu gerechnet, exakt); `test_claims.py::test_gleitkomma_zellen` (Datei) |
| Seed-Schema, Familien, Determinanten | `test_instanz.py` |

## Abweichungen vom Plan und neu gemessene Zahlen

Die Zahlen des Plans sind Plan-Zahlen; alle Zahlen dieses Ordners sind mit dem gebauten Code und den Seeds ab 10 200 000 neu gemessen (je Familie und Dimension 40, 40, 30, 24, 16, 16 Instanzen, also Q und D zusammen 80, 80, 60, 48, 32, 32).

| Plan | Hier | Anmerkung |
|---|---|---|
| n = 30: größtes Verhältnis 2,16 (3/4), 1,24 (99/100) | 2,62 und 1,25 | andere Seeds; Plan-Zahl bleibt als „frühere Reihe“ genannt |
| n = 25 hat größeres Maximum (2,59) als n = 30 | n = 25: 1,94; n = 30: 2,62 | nicht reproduziert |
| 0 von 32 / 5 von 32 | 0 von 32 / 7 von 32 | |
| Vertauschungen (Q, n = 30) 1 211, 2 622, 4 449, 7 057, 7 468 | 1 183, 2 547,5, 4 409, 6 966,5, 7 288,5 | |
| δ = 1: größeres Verhältnis in 2 von 24 Zellen | 6 von 24 | Q und D bei n = 20, 25, 30 |
| δ = 1/2: Z bis 11,1, P bis 45,9; Max 12,5 bei n = 30 | Z bis 7,35, P 1,0; Q 28,8, D 11,8 | die eigene Familie P ist an dieser Stelle zahm: LLL(1/2) findet den eingepflanzten Vektor immer |
| Gesuchte Basen n = 3, 4, 5: 1,548, 1,594, 1,761 (δ = 3/4) | 1,589, 1,948, 2,491 | der Bergsteiger lässt Einträge bis 30 zu (Plan: kleinere Einträge); Anteile an der Garantie 0,79, 0,69, 0,62 gegen 0,77, 0,56, 0,44 |
| 200 Multiplikatoren, t = 3 | 0,900 / 0,995 | hier 0,88 / 1,00 (t = 5: 0,77 / 0,975; t = 8: 0,56 / 0,935; t = 10: 0,56 / 0,89) |
| 2×2 zufällig: 1 961 und 70 | 1 916 und 61 | die 27 248 und 2 064 und 45/34 stimmen genau |
| Gleitkomma float64 t = 6: b = 72 → 9 von 20, Decimal(24) b = 108 → 0 | 8 und 2 | andere Seeds; Muster gleich (mit Wiederholung 20 von 20 in allen Zellen) |
| Experiment 1: „Bild n = 2, 3“ | Bild der Ebene nur für n = 2; für n ≥ 2 das Profil der Gram-Schmidt-Längen | ein Bild des Raumes in 3D wäre zu schwer lesbar |
| Experiment 2: Anzeige „Schranke daneben“ | Punkte je Instanz, Garantie als Linie | |

## Befunde beim Bau (Fehler in Plan und Code)

* Der Plan nennt für P bei δ = 1/2 Max 45,9; die hier gebaute Familie P (eingepflanzter Vektor, q = 1021, k = ⌊n/2⌋) liefert 1,0 in allen Zellen. Ob der Plan eine andere Einpflanzung meinte, ist offen; die Aussage „P ist ein Gegenfall ohne Effekt“ stimmt für δ ≥ 3/4 und, in dieser Bauart, auch für δ = 1/2.
* Die Zählung „2 Vertauschungen, 3 Größenreduktionen“ in Beispiel A und alle Zahlen der Beispiele B, C, D, G bestätigt der unabhängige Bruchrechner in `tests/oracle_gitter.py`.
* Die Aufzählung zählt Knoten nach der Linienregel (Nullkopf zählt, obere Hälfte ohne Ziel, Limit bricht bei limit + 1 ab); die Zählung stimmt mit der Definition über die Projektion überein (`tests/test_enum.py`, 230 Zufallsinstanzen in der Stressprobe).

## Ehrliche Grenzen

* Alle Instanzen sind erfunden und ganzzahlig; kein Vergleich mit fplll oder anderen Bibliotheken.
* Die gemessenen Verhältnisse beschreiben diese Familien und Seeds. Bei großem n sind gesuchte Basen nicht gemessen (nur n ≤ 5, dort bis 0,85 der Garantie, gemessen als Verhältnis ÷ Garantie mit der Untergrenze 1 ÷ Garantie).
* Nicht gemessen: n > 30, andere Parameter q, weitere sukzessive Minima, Laufzeiten (keine Zeitzahlen im Text).
* δ = 1 hat keine bewiesene Laufzeitschranke; gemessen ist nur, dass alle Läufe bis n = 30 endeten.
* Gleitkomma: nur eine einfache Fassung auf einer Instanzart; aus „sie scheitert“ folgt nichts über Bibliotheken.
* Die Literaturangaben in der App sind nicht am Original geprüft (Lesestufe Katalog beziehungsweise Gedächtnis); der Wurzel-Hermite-Faktor aus der Literatur ist nicht aufgeführt.

## Verifikation

- **Kern LLL:** Reduziertheit nach Definition in Brüchen, gleiches Gitter (Determinante der Transformation ±1), beide Fassungen gleich, Potenzial sinkt je Vertauschung um den Faktor δ, Garantie, in 2D bei δ = 1 gleich Lagrange, Randfälle (n = 1, 2, Nullzeile, abhängig, δ-Prüfung, |μ| = 1/2 genau) – `tests/test_lll.py`, `test_schritte.py`.
- **Aufzählung:** Kastenaufzählung über die Inverse als Orakel, Knoten je Ebene nach Definition (mit und ohne Ziel), Radiusgrenze exakt, Limit, beide Modi (fester Radius und sinkender Radius) – `tests/test_enum.py`.
- **Handbeispiele A, B, C, D, G** von Hand gerechnet und gegen den Code geprüft – `tests/test_handbeispiele.py`.
- **Orakel:** `tests/test_oracle_lll_reduktion.py` (Bruchrechnung gegen die ganzzahlige Fassung, Aufzählung gegen Kastenaufzählung), Werkzeug `tests/oracle_gitter.py`.
- **Eingefrorene Daten:** `python lrd_eingefroren.py --check` rechnet eine Stichprobe neu (`tests/test_eingefroren.py`); die Rohmessung steht in `tools/roh.json`.
- **Oberfläche:** AppTest je Preset, je Regler an den Grenzen, jede Eingabe-Fehlerform, Worst-Case am Reglermaximum mit Zeitgrenze, Layout und Footer.
- **Kopie:** `tests/test_rng.py` prüft `lrd_rng.py` gegen die Vorlage im Website-Repo, die Stücke 3 bis 7 kopieren `lrd_lll.py` und `lrd_enum.py` und prüfen sie byteweise gegen diese Dateien.
- Kein Mutationstest.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.gitignore` | venv, Caches, Streamlit-Secrets |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik, kein fester Port) |
| `app.py` | Streamlit-App |
| `lrd_lll.py` | **Besitzer-Datei**: ganzzahlige LLL (Cohen), `lll(B, delta, verlauf)`, `groessenreduktion(B)`, `BasisAbhaengig` |
| `lrd_enum.py` | **Besitzer-Datei**: Aufzählung `aufzaehlen(B, R2, ziel, modus, limit)` mit Knotenzählung |
| `lrd_schritte.py` | Schrittansicht in Brüchen, `ist_reduziert`, `gitter_gleich` |
| `lrd_instanz.py` | Familien Q, D, Z, P, Generatorgitter, Beispielbasen, Seed-Schema |
| `lrd_gleitkomma.py` | Gleitkomma-LLL (float64, Decimal) für den Reiter |
| `lrd_mess.py` | Messkern: Instanz messen, Zelle verdichten (App, Läufe und Tests gemeinsam) |
| `lrd_live.py` | Live-Rechnungen der App ohne Streamlit |
| `lrd_eingefroren.py`, `lrd_eingefroren.json` | eingefrorene Messdaten, Zugriff und `--check` |
| `lrd_rng.py` | SplitMix64 (Kopie der Vorlage) |
| `lrd_constants.py`, `lrd_presets.py`, `lrd_layout.py`, `lrd_visualization.py`, `lrd_evaluation.py` | Regler, Presets, Kopf, Abbildungen, Kennzahlen und Verdikte |
| `tools/messen.py` | Messläufe (`schranke`, `spektral`, `gesucht`, `zweid`, `gleitkomma`) |
| `tools/aggregieren.py` | verdichtet `tools/roh.json` zu `lrd_eingefroren.json` |
| `tools/roh.json`, `tools/ausgabe_*.txt` | Rohmessung und Läufe-Ausgaben |
| `requirements-dev.txt` | Laufzeit plus pytest |
| `requirements.txt` | Laufzeit-Bibliotheken (ungepinnt) |
| `tests/` | Tests wie oben, Orakel in `oracle_gitter.py` |

## Bewusst nicht umgesetzt

BKZ und die Anteile mit Seed-Streuung (Stück 3); Vergleich mit fplll und Pruning; n > 30; andere Parameter q; ein 3D-Bild der Basis; Literaturwert des Hermite-Faktors (Lesestufe G).

## Offene Punkte

TODO-Einbindung: Linien-Spezifikation, Footer mit Seitenlink (`set_demo_footer.py`), Website-Karte, Repo in `sebastianhanisch-net`, Deploy, Aussagenprüfung.

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html). Teil der Linie Gitterreduktion erklärt.
