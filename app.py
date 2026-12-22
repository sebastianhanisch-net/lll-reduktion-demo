"""LLL: wie gut ist die reduzierte Basis wirklich? - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Stück 2 der Linie „Gitterreduktion erklärt“. Lauffähig mit: streamlit run app.py
"""

import streamlit as st

import lrd_constants as C
import lrd_eingefroren as FZ
import lrd_evaluation as V
import lrd_live as LV
import lrd_instanz as I
from lrd_layout import dunkles_design, kopf_css
from lrd_presets import (
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    randomize_seed,
    sidebar_presets,
    sync_query_params,
)
from lrd_visualization import gitterbild_2d, profil, spektralbild, verhaeltnisbild

st.set_page_config(page_title="LLL – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _reduziere(B, delta_text):
    return LV.reduziere([list(r) for r in B], LV.delta_wert(delta_text))


@st.cache_data(show_spinner="Rechne die Instanzen …")
def _verhaeltnisse(familie, n, delta_text, anzahl, seed):
    return LV.live_verhaeltnisse(familie, n, LV.delta_wert(delta_text), anzahl, seed)


@st.cache_data(show_spinner="Rechne den Spektraltest …")
def _spektral(a, m, tmax):
    return [LV.spektral_zeile(a, m, t) for t in range(C.T_MIN, tmax + 1)]


def _dataframe(zeilen):
    st.dataframe(zeilen, hide_index=True, width="stretch")


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in lrd_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🧩 LLL: wie gut ist die reduzierte Basis wirklich?")
st.markdown(
    """
**LLL** (Lenstra–Lenstra–Lovász, nicht das Lovász Local Lemma) macht aus einer schiefen **Basis** eines **Gitters** eine kurze, fast rechtwinklige.
Ein **Gitter** ist hier die Menge aller ganzzahligen Kombinationen der Basiszeilen. Die Demo zeigt Schritt für
Schritt, was passiert, und misst dann, wie weit der erste Vektor der Ausgabe vom **kürzesten Vektor** des Gitters entfernt bleibt.

**Garantie und Messung:** Die bewiesene Obergrenze für diesen Abstand wächst exponentiell mit der Dimension (bei δ = 3/4 und n = 30 um höchstens etwa den Faktor
23 170). Gemessen bleibt er in den Zufallsgittern der Demo weit darunter; ob das für jedes Gitter gilt, ist damit nicht gesagt. Stück 2 der Linie
Gitterreduktion erklärt; Stück 1 zeigt die exakte Reduktion in zwei Dimensionen, Stück 3 den kürzesten Vektor selbst.
"""
)

with st.expander("So funktioniert LLL", expanded=True):
    st.markdown(
        """
1. **Größenreduktion:** Von jedem Basisvektor wird ein ganzzahliges Vielfaches der früheren abgezogen, bis sein Anteil entlang jedes früheren
   (orthogonalisierten) Vektors höchstens 1/2 beträgt (|μ| ≤ 1/2).
2. **Lovász-Bedingung:** Der orthogonale Anteil von b₂ darf nicht viel kürzer sein als der von b₁: ‖b\\*ₖ‖² ≥ (δ − μ²)·‖b\\*ₖ₋₁‖², δ zwischen 1/4 und 1. Ist
   sie verletzt, werden die beiden Vektoren **vertauscht** (die Zähleinheit dieser Demo).
3. **Warum das endet:** Jede Vertauschung senkt ein Produkt aus Gram-Determinanten mindestens um den Faktor δ; es kann nicht beliebig oft sinken.
   Die Ausgabe heißt **δ-reduziert**: erfüllt beide Bedingungen. Daraus folgt die Garantie ‖b₁‖ ≤ (2/√(4δ−1))^(n−1) · λ₁ mit λ₁ als Länge des kürzesten Vektors.
        """
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    st.markdown("**Reduktion (Abschnitt 1 bis 3)**")
    delta_wahl = st.select_slider("δ der Reduktion", C.DELTA_OPTIONEN, key="delta_wahl", help="Parameter der Lovász-Bedingung, 1/4 < δ ≤ 1; die Vorgabe der Linie ist 99/100.")
    st.markdown("**Abschnitt 1: Basis Schritt für Schritt**")
    basis_wahl = st.selectbox("Basis", C.BASIS_OPTIONEN, key="basis_wahl", help="Ein Beispiel oder eine eigene Basis (bis 6 Zeilen).")
    if basis_wahl == "eigene Basis":
        eigene = st.text_area("Eigene Basis (Zeilen durch Strichpunkt oder Zeilenumbruch)", key="eigene_basis", height=100,
                              help="Ganze Zahlen, |x| ≤ 10⁶, höchstens 6 Zeilen und 6 Einträge je Zeile.")
    else:
        eigene = C.EIGENE_BASIS_STANDARD
    st.markdown("**Abschnitt 2 und 3: Zufallsgitter**")
    familie = st.selectbox("Familie", C.FAMILIEN_OPTIONEN, key="fam_wahl", format_func=lambda f: I.FAMILIEN_NAMEN[f],
                           help="Q und D: q-näre Gitter (q = 65521 bzw. 257). Z und P sind Gegenfälle.")
    n_dim = st.select_slider("Dimension n", C.N_OPTIONEN, key="n_dim", help="Ab n = 25 nur eine Instanz live; die Tabelle ist eingefroren.")
    live_mehrere = n_dim <= C.N_LIVE_MEHRERE
    if live_mehrere:
        n_inst = st.slider("Instanzen", *bounds("inst_n"), key="inst_n", help="Wie viele zufällige Instanzen live gerechnet werden.")
    else:
        n_inst = 1
    seed = st.number_input("Zufalls-Seed der Instanz", *bounds("seed_input"), key="seed_input", step=1)
    st.button("🎲 Neue Instanz generieren", width="stretch", on_click=randomize_seed)
    st.markdown("**Abschnitt 4: Spektraltest**")
    gen_wahl = st.selectbox("Generator", C.GENERATOR_OPTIONEN, key="gen_wahl")
    t_dim = st.slider("Dimension t (bis)", *bounds("t_dim"), key="t_dim", help="Gerechnet werden alle Dimensionen von 3 bis t.")
    if gen_wahl == "frei":
        a_text = st.text_input("Multiplikator a", key="a_frei")
        m_text = st.text_input("Modul m", key="m_frei")
    else:
        a_text, m_text = "", ""

sync_query_params({
    "basis_wahl": basis_wahl, "delta_wahl": delta_wahl, "eigene_basis": eigene, "fam_wahl": familie, "n_dim": int(n_dim),
    "inst_n": int(st.session_state["inst_n"]), "gen_wahl": gen_wahl, "t_dim": int(t_dim), "a_frei": a_text or st.session_state["a_frei"],
    "m_frei": m_text or st.session_state["m_frei"], "seed_input": int(seed),
})

# --- Abschnitt 1: Schritt für Schritt -----------------------------------------------------------------------------------------------------

st.markdown("## 🎯 Eine Basis Schritt für Schritt")
B, name, fehler = LV.basis_aus_wahl(basis_wahl, eigene)
if fehler:
    st.error(fehler)
    kind, text = V.verdict_schritt(name, LV.delta_wert(delta_wahl), None, None, None, 0, 0)
else:
    res = _reduziere(tuple(tuple(r) for r in B), delta_wahl)
    if res["fehler"]:
        st.error(res["fehler"])
        kind, text = V.verdict_schritt(name, LV.delta_wert(delta_wahl), None, None, None, 0, 0)
    else:
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Vertauschungen", V.zahl(res["vert"]))
        m2.metric("Größenreduktionen", V.zahl(res["red"]))
        m3.metric("‖b₁‖² vorher", V.zahl(res["start2"]))
        m4.metric("‖b₁‖² nachher", V.zahl(res["ende2"]), delta=None if res["lam2"] is None else f"kürzester: {V.zahl(res['lam2'])}", delta_color="off")
        sp1, sp2 = st.columns(2)
        sp1.markdown("**Gegebene Basis**")
        sp1.dataframe([list(r) for r in B], hide_index=True)
        sp2.markdown("**Ausgabe (δ-reduziert)**")
        sp2.dataframe([list(r) for r in res["basis"]], hide_index=True)
        if len(B) == 2 and max(abs(x) for r in B for x in r) <= 10 ** 4:
            st.plotly_chart(gitterbild_2d(B, res["basis"]), width="stretch", key="bild_2d")
        if len(B) >= 2:
            st.plotly_chart(profil(B, res["basis"]), width="stretch", key="bild_profil")
            st.caption("Die Summe der Höhen (log₁₀ der Gram-Schmidt-Längen²) bleibt gleich, denn das Gitter und seine Determinante ändern sich nicht; die Reduktion macht das Profil flacher.")
        v = res["verlauf"]
        if v is not None and v.schritte:
            with st.expander(f"Alle {len(v.schritte)} Schritte in Brüchen"):
                zeilen = []
                for s in v.schritte:
                    art = {"groessenreduktion": f"b{s.k} −= {s.q}·b{s.j}", "lovasz_ok": "Lovász erfüllt", "tausch": "Vertauschung"}[s.art]
                    zeilen.append({"Nr": s.nr, "k": s.k, "Schritt": art, "μ": str(s.mu) if s.mu else "", "‖b*ₖ‖²": str(s.links) if s.links else "",
                                   "(δ − μ²)·‖b*ₖ₋₁‖²": str(s.rechts) if s.rechts else "", "Basis danach": str([list(r) for r in s.basis]),
                                   "Vert.": s.vertauschungen, "Größenred.": s.reduktionen})
                _dataframe(zeilen)
        elif v is None:
            st.caption(f"Mehr als {LV.SCHRITTE_MAX_VERT} Vertauschungen: die Schrittliste in Brüchen wird nicht gezeigt, nur das Ergebnis.")
        kind, text = V.verdict_schritt(name, LV.delta_wert(delta_wahl), res["start2"], res["ende2"], res["lam2"], res["vert"], res["red"], res["abgebrochen"])
st.markdown("### ❓ Kernfrage: Ist die Ausgabe der kürzeste Vektor?")
getattr(st, kind)(text)

st.markdown("---")

# --- Abschnitt 2: Abstand zum kürzesten Vektor -----------------------------------------------------------------------------------------

st.subheader("🔬 Experiment: Wie weit ist b₁ vom kürzesten Vektor?")
d_obj = LV.delta_wert(delta_wahl)
schr = V.schranke(d_obj, n_dim)
st.caption(
    f"Familie {familie}, n = {n_dim}, δ = {V.delta_text(d_obj)}: {n_inst} Instanz{'en' if n_inst != 1 else ''} live (Zufalls-Seed {int(seed)} bis {int(seed) + n_inst - 1}); "
    "der kürzeste Vektor kommt aus der Aufzählung (Fincke/Pohst, Schnorr/Euchner), nicht aus LLL."
)
verh, gleich, abbr = _verhaeltnisse(familie, int(n_dim), delta_wahl, int(n_inst), int(seed))
if verh:
    st.plotly_chart(verhaeltnisbild({f"‖b₁‖/λ₁ (δ = {V.delta_text(d_obj)})": verh}, {V.delta_text(d_obj): schr}), width="stretch", key="bild_verhaeltnis")
if abbr:
    st.caption(f"{abbr} Instanz(en) nicht ausgewertet: die Aufzählung erreichte das Knotenlimit ({V.zahl(C.KNOTEN_LIMIT_LIVE)}).")
kind, text = V.verdict_verhaeltnis(familie, int(n_dim), d_obj, verh, schr, gleich if verh else None)
getattr(st, kind)(text)
st.markdown("**Eingefrorene Messreihe** (Q und D zusammen; Vertauschungen: Median der Familie Q):")
_dataframe([
    {"n": n, "Garantie 3/4": V.zahl(FZ.zelle_gepoolt(n, "3/4")["schranke"]), "Max 3/4": V.zahl(FZ.zelle_gepoolt(n, "3/4")["max"]),
     "Vert. 3/4": V.zahl(FZ.zelle("Q", n, "3/4")["vert_median"]), "Garantie 99/100": V.zahl(FZ.zelle_gepoolt(n, "99/100")["schranke"]),
     "Max 99/100": V.zahl(FZ.zelle_gepoolt(n, "99/100")["max"]), "Vert. 99/100": V.zahl(FZ.zelle("Q", n, "99/100")["vert_median"]),
     "Instanzen": FZ.zelle_gepoolt(n, "99/100")["instanzen"]}
    for n in C.N_OPTIONEN
])
st.caption("Zufalls-Seeds ab 10 200 000 (Messung beim Bau); „Max“ ist das größte gemessene ‖b₁‖/λ₁ der Reihe, die Garantie ein bewiesener Höchstwert.")

st.markdown("---")

# --- Abschnitt 3: δ -------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment: δ — was kostet Genauigkeit?")
zel = {V.delta_text(dl): (FZ.zelle(familie, int(n_dim), dl)["vert_median"], FZ.zelle(familie, int(n_dim), dl)["max"]) for dl in C.DELTA_OPTIONEN}
st.caption(f"Eingefroren, Familie {familie}, n = {n_dim}; Vertauschungen: Median der Instanzen, ‖b₁‖/λ₁: größter Wert der Instanzen.")
_dataframe([
    {"δ": V.delta_text(dl), "Vertauschungen (Median)": V.zahl(FZ.zelle(familie, int(n_dim), dl)["vert_median"]),
     "größtes ‖b₁‖/λ₁": V.zahl(FZ.zelle(familie, int(n_dim), dl)["max"]), "Mittel": V.zahl(FZ.zelle(familie, int(n_dim), dl)["mittel"]),
     "Garantie": V.zahl(FZ.zelle(familie, int(n_dim), dl)["schranke"]), "Instanzen": FZ.zelle(familie, int(n_dim), dl)["instanzen"]}
    for dl in C.DELTA_OPTIONEN
])
kind, text = V.verdict_delta(d_obj, zel)
getattr(st, kind)(text)
d1 = FZ.daten()["schranke"]
st.caption(
    f"δ = 1 hatte in {len(d1['delta1_groesseres_max'])} von {d1['delta1_kosten_zellen']} Zellen (4 Familien, 6 Dimensionen) ein größeres größtes Verhältnis als δ = 99/100 "
    f"und kostete höchstens das {V.zahl(d1['delta1_kosten_max'])}-Fache an Vertauschungen (die Unterschiede im größten Verhältnis sind teils klein)."
)

st.markdown("---")

# --- Abschnitt 4: Spektraltest ---------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment: LLL liest den Spektraltest ab")
a_gen, m_gen, fehler_gen = LV.generator_aus_wahl(gen_wahl, a_text, m_text)
if fehler_gen:
    st.error(fehler_gen)
    kind, text = "info", "Kein Generator: a und m prüfen."
else:
    zeilen = _spektral(a_gen, m_gen, int(t_dim))
    st.caption(f"Duales Gitter des Generators x → {V.zahl(a_gen)}·x mod {V.zahl(m_gen)}; ν_t² ist die Länge² des kürzesten Vektors, ein kleiner Wert heißt Ebenen mit großem Abstand.")
    st.plotly_chart(spektralbild(zeilen), width="stretch", key="bild_spektral")
    _dataframe([{"t": t, "LLL (δ = 3/4)": V.zahl(a), "LLL (δ = 99/100)": V.zahl(b), "kürzester (Aufzählung)": "nicht bestimmt" if c is None else V.zahl(c)} for t, a, b, c in zeilen])
    t, a75, a99, wahr = zeilen[-1]
    kind, text = V.verdict_spektral(gen_wahl if gen_wahl != "frei" else f"a = {V.zahl(a_gen)}, m = {V.zahl(m_gen)}", t, a75, a99, wahr)
getattr(st, kind)(text)
sp = FZ.spektral()["multiplikatoren"]
st.markdown("**Eingefroren: 200 zufällige ungerade Multiplikatoren, m = 2³¹** (Anteil, bei dem LLL den kürzesten Vektor findet; größtes Verhältnis):")
_dataframe([{"t": t, "Anteil δ = 3/4": V.zahl(sp[t]["gefunden75"] / sp[t]["anzahl"], 3), "Anteil δ = 99/100": V.zahl(sp[t]["gefunden99"] / sp[t]["anzahl"], 3),
             "größtes Verhältnis 3/4": V.zahl(sp[t]["max75"], 3), "größtes Verhältnis 99/100": V.zahl(sp[t]["max99"], 3)} for t in ("3", "5", "8", "10")])

st.markdown("---")

# --- Abschnitt 5: Falle ----------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Falle: die Garantie als Erwartung lesen")
gs = FZ.daten()["gesucht"]
gesucht_zeilen = [(n, d, gs[f"{n}/{d}"]["verhaeltnis"], gs[f"{n}/{d}"]["anteil"]) for n in (3, 4, 5) for d in ("3/4", "99/100")]
_dataframe([{"n": n, "δ": d, "gesuchte Basis: ‖b₁‖/λ₁": V.zahl(v, 3), "Garantie": V.zahl(gs[f"{n}/{d}"]["schranke"], 3), "Anteil an der Garantie": V.zahl(a, 2)} for n, d, v, a in gesucht_zeilen])
st.caption("Anteil an der Garantie = Verhältnis ÷ Garantie; jede Basis liegt mindestens bei 1 ÷ Garantie (n = 3, 4, 5: 0,50, 0,35, 0,25 bei δ = 3/4 und 0,74, 0,64, 0,55 bei δ = 99/100).")
z30 = FZ.zelle_gepoolt(30, "3/4")
kind, text = V.verdict_falle(30, z30["max"], z30["schranke"], gesucht_zeilen)
getattr(st, kind)(text)
zd = FZ.daten()["zweid"]["klein"]
st.caption(
    f"Zwei Dimensionen, alle {V.zahl(zd['basen'])} unabhängigen 2×2-Basen mit Einträgen in [−6, 6], δ = 3/4: in {V.zahl(zd['laenger_75'])} ist b₁ länger als der kürzeste Vektor, "
    f"das größte (‖b₁‖/λ₁)² ist {zd['max_75'][0]}/{zd['max_75'][1]} = {V.zahl(zd['max_75'][0] / zd['max_75'][1], 3)}, also unter 4/3, während die Garantie 2 erlaubt; für n = 2 und δ = 3/4 folgt (‖b₁‖/λ₁)² ≤ 4/3 beweisbar, die Garantie 2 ist dort nicht scharf."
)

st.markdown("---")

# --- Abschnitt 6: Gleitkomma -----------------------------------------------------------------------------------------------------------------

with st.expander("🔬 Reiter Gleitkomma: eine einfache Fassung gegen Wiederholung (eingefroren)"):
    gk = FZ.daten()["gleitkomma"]
    schl = sorted(gk, key=lambda s: (s.split("/")[0], int(s.split("/")[1]), int(s.split("/")[2])))
    wahl_gk = st.selectbox("Zelle (Zahlenart / t / b)", schl, key="gk_wahl", help="b: Bitlänge der Einträge des Generatorgitters 2ᵇ.")
    art, t_gk, b_gk = wahl_gk.split("/")
    z = gk[wahl_gk]
    _dataframe([{"Zelle": s, "einfache Fassung": f"{gk[s]['einfach']['reduziert']} von 20", "mit Wiederholung": f"{gk[s]['wdh']['reduziert']} von 20"} for s in schl])
    kind, text = V.verdict_gleitkomma(art, int(t_gk), int(b_gk), z["einfach"]["reduziert"], z["wdh"]["reduziert"], 20)
    getattr(st, kind)(text)
    st.caption("Einfache Fassung: ein Größenreduktionsdurchgang je Schritt, Gram-Schmidt je Schritt neu in float64 beziehungsweise Decimal. Echte Bibliotheken steuern die Genauigkeit anders; hier ist nur diese eine Fassung auf einer Instanzart gemessen.")

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    """
| Annahme | Was passiert, wenn sie verletzt ist | Wer setzt an |
|---|---|---|
| **Die Garantie gilt, die Messung ist keine Garantie.** | Zufallsgitter bleiben weit darunter, gesuchte Basen (n ≤ 5) erreichen 0,62 bis 0,85 der Garantie (Verhältnis ÷ Garantie; jede Basis liegt mindestens bei 1 ÷ Garantie). | Stück 3 (kürzester Vektor, BKZ) |
| **δ nahe 1 verbessert die Basis.** | δ = 1 war in der Messreihe nicht immer besser als 99/100 und kostet mehr Vertauschungen; δ = 1/2 verschlechtert die Garantie stark. | Abschnitt 3 |
| **Reduziert heißt „b₁ ist der kürzeste“.** | Handbeispiele B und G sind reduziert und haben längere b₁. | Abschnitt 1 |
| **Die Zahlen gelten für alle Gitter.** | Alles stammt aus erfundenen Familien (Q, D, Z, P) und eigenem Python-Code, ohne Vergleich mit fplll. | offen |
| **Gleitkomma scheitert.** | Gemessen ist nur eine einfache Fassung auf einer Instanzart; mit wiederholter Größenreduktion bestanden alle Zellen. | Abschnitt 6 |
    """
)

with st.expander("⚠️ Annahmen, Grenzen und bekannte Probleme"):
    st.markdown(
        """
* Alle Instanzen sind erfunden und ganzzahlig; die Zahlen beschreiben diese Familien, keine Anwendung.
* Der kürzeste Vektor kommt aus einer exakten Aufzählung mit Knotenlimit; Instanzen darüber werden gemeldet und nicht mitgezählt.
* Die Schrittansicht rechnet in Brüchen und zeigt höchstens 60 Vertauschungen; die Zahlen kommen immer aus der ganzzahligen Fassung (beide Fassungen sind im Test gleich).
* Dimension n > 30, andere Parameter q und weitere sukzessive Minima sind nicht gemessen.
* Eingefroren: Dimensionen 25 und 30, die Reihe über 200 Multiplikatoren, die gesuchten Basen, Gleitkomma und die 2×2-Zählung (`lrd_eingefroren.json`, `tools/messen.py`).
        """
    )

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        r"""
**Lesehilfe.** $b_i$ sind die Basiszeilen, $b_i^*$ ihre Gram-Schmidt-Vektoren (der Teil von $b_i$ senkrecht zu allen früheren), $\mu_{ij} = \langle b_i, b_j^*\rangle / \|b_j^*\|^2$.

**Reduziert ($\delta$).** $|\mu_{ij}| \le \tfrac12$ für $j < i$ und $\|b_k^*\|^2 \ge (\delta - \mu_{k,k-1}^2)\,\|b_{k-1}^*\|^2$ für alle $k$, $\tfrac14 < \delta \le 1$.

**Garantie.** Mit $\alpha = 1/(\delta - \tfrac14)$ gilt für die erste Zeile der Ausgabe $\|b_1\| \le \alpha^{(n-1)/2}\,\lambda_1 = \bigl(2/\sqrt{4\delta - 1}\bigr)^{n-1}\lambda_1$. Das ist ein Höchstwert, keine Erwartung.

**Verfahren.** Ganzzahlige Fassung nach Cohen mit Gram-Determinanten $d_i$ und $\lambda_{ij} = d_j \mu_{ij}$; Zähleinheit sind die Vertauschungen, die Größenreduktionen werden daneben gezählt.

**Aufzählung.** Knoten $(k, x_k, \dots, x_{n-1})$ mit Teilabstand $\le R^2$ (Fincke/Pohst, Schnorr/Euchner); sinkender Radius, bis der kürzeste Vektor feststeht.

**Spektraltest.** Zu $x_{i+1} = a\,x_i \bmod m$ gehört in $t$ Dimensionen das duale Gitter mit der Basis $(m, 0, \dots, 0)$ und $(-a^i \bmod m,\ e_i)$ für $i = 1, \dots, t-1$ (in der Demo mit zentriertem ersten Eintrag, das erzeugt dasselbe Gitter). Sein kürzester Vektor hat die Länge $\nu_t$; $\nu_t^2 = \lambda_1^2$ ist der Wert der Tabelle.

**Literatur** (nicht am Original geprüft, Lesestufe Katalog beziehungsweise Gedächtnis; vor einer Veröffentlichung prüfen): A. K. Lenstra, H. W. Lenstra, L. Lovász, *Factoring polynomials with rational coefficients*, Math. Annalen 261 (1982), 515–534. H. Cohen, *A Course in Computational Algebraic Number Theory*, Springer 1993 (Algorithmus 2.6.7). U. Fincke, M. Pohst, Math. of Computation 44 (1985), 463–471. C. P. Schnorr, M. Euchner, Math. Programming 66 (1994), 181–199.
        """
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html). "
    "Teil der Linie Gitterreduktion erklärt."
)
