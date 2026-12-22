"""Plotly-Figuren der Demo. Alle Achsen fest (`fixedrange`), damit Touch-Scrollen auf der Seite nicht am Diagramm hängen bleibt."""

import math
from fractions import Fraction as F

import plotly.graph_objects as go
from plotly.subplots import make_subplots

import lrd_constants as C
from lrd_schritte import gram_schmidt


def _fest(fig, **kw):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    fig.update_layout(margin=dict(l=10, r=10, t=40, b=10), legend=dict(orientation="h", y=-0.2), **kw)
    return fig


def gitterbild_2d(vorher, nachher, titel=("Gegebene Basis", "Nach LLL")):
    """Zwei Bilder desselben Gitters in der Ebene: Gitterpunkte und die beiden Basisvektoren als Pfeile vom Ursprung."""
    fig = make_subplots(rows=1, cols=2, subplot_titles=titel, horizontal_spacing=0.08)
    rad = max(abs(x) for B in (vorher, nachher) for r in B for x in r) * 1.1 or 1
    ein = nachher
    # Gitterpunkte x·nachher im Fenster [−rad, rad]²
    pts = []
    bnd = 12
    for i in range(-bnd, bnd + 1):
        for j in range(-bnd, bnd + 1):
            p = (i * ein[0][0] + j * ein[1][0], i * ein[0][1] + j * ein[1][1])
            if abs(p[0]) <= rad and abs(p[1]) <= rad:
                pts.append(p)
    for col, B in enumerate((vorher, nachher), start=1):
        fig.add_trace(go.Scatter(x=[p[0] for p in pts], y=[p[1] for p in pts], mode="markers", marker=dict(size=4, color=C.COLOR_GRAU),
                                 name="Gitterpunkte", showlegend=(col == 1)), row=1, col=col)
        farbe = (C.COLOR_VORHER, C.COLOR_NACHHER)[col - 1]
        for i, r in enumerate(B, start=1):
            fig.add_trace(go.Scatter(x=[0, r[0]], y=[0, r[1]], mode="lines+markers+text", line=dict(color=farbe, width=3 if i == 1 else 2),
                                     marker=dict(size=[4, 8], color=farbe), text=["", f"b{i}"], textposition="top center",
                                     name=f"b{i}", showlegend=False), row=1, col=col)
        fig.update_xaxes(range=[-rad, rad], scaleanchor=f"y{'' if col == 1 else col}", row=1, col=col)
        fig.update_yaxes(range=[-rad, rad], row=1, col=col)
    return _fest(fig, height=360)


def profil(vorher, nachher):
    """Profil der Gram-Schmidt-Längen: log₁₀ ‖b*ᵢ‖² gegen i, vor und nach der Reduktion (Summe = log₁₀ det² bleibt gleich)."""
    fig = go.Figure()
    for B, name, farbe in ((vorher, "gegebene Basis", C.COLOR_VORHER), (nachher, "nach LLL", C.COLOR_NACHHER)):
        _, r = gram_schmidt(B)
        fig.add_trace(go.Scatter(x=list(range(1, len(r) + 1)), y=[math.log10(float(x)) for x in r], mode="lines+markers", name=name,
                                 line=dict(color=farbe), hovertemplate="i = %{x}: log₁₀ ‖b*ᵢ‖² = %{y:.2f}<extra></extra>"))
    fig.update_layout(xaxis_title="Index i", yaxis_title="log₁₀ ‖b*ᵢ‖²", height=300)
    fig.update_xaxes(dtick=1)
    return _fest(fig)


def verhaeltnisbild(daten, garantien):
    """‖b₁‖/λ₁ je Instanz für zwei δ (Punkte) und die bewiesene Garantie (Linien), logarithmische y-Achse.
    daten: {Name: [Verhältnis je Instanz]}, garantien: {Name: Wert}."""
    fig = go.Figure()
    farben = [C.COLOR_VORHER, C.COLOR_NACHHER, C.COLOR_LINIE]
    obergrenze = 1.0
    for k, (name, werte) in enumerate(daten.items()):
        fig.add_trace(go.Scatter(x=list(range(1, len(werte) + 1)), y=werte, mode="markers", name=name, marker=dict(size=9, color=farben[k % 3])))
        obergrenze = max(obergrenze, *werte)
    for k, (name, g) in enumerate(garantien.items()):
        fig.add_trace(go.Scatter(x=[0.5, max(1, max(len(w) for w in daten.values())) + 0.5], y=[g, g], mode="lines", name=f"Garantie ({name})",
                                 line=dict(color=farben[k % 3], dash="dash")))
        obergrenze = max(obergrenze, g)
    fig.update_layout(xaxis_title="Instanz", yaxis_title="‖b₁‖ / λ₁ (logarithmisch)", yaxis_type="log", height=340)
    fig.update_yaxes(range=[-0.02, math.log10(obergrenze) + 0.1])
    fig.update_xaxes(dtick=1)
    return _fest(fig)


def spektralbild(zeilen):
    """ν_t² je t: LLL(3/4), LLL(99/100) und wahr (Aufzählung). zeilen: [(t, lll75, lll99, wahr)]."""
    fig = go.Figure()
    ts = [z[0] for z in zeilen]
    for k, (name, farbe) in enumerate((("LLL (δ = 3/4)", C.COLOR_VORHER), ("LLL (δ = 99/100)", C.COLOR_NACHHER), ("kürzester Vektor (Aufzählung)", C.COLOR_LINIE))):
        fig.add_trace(go.Bar(x=ts, y=[z[1 + k] for z in zeilen], name=name, marker_color=farbe))
    fig.update_layout(barmode="group", xaxis_title="Dimension t", yaxis_title="ν_t² (Länge² des kürzesten Vektors, logarithmisch)", yaxis_type="log", height=320)
    fig.update_xaxes(dtick=1)
    return _fest(fig)
