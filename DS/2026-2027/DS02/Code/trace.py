"""
Module trace – TP Litto3D (SHOM) : carte des fonds et marée à Concarneau

Les élèves écrivent leur fonction hauteur_eau(t), puis :

    from trace import trace_carte, trace_maree

    trace_maree(hauteur_eau)                  # courbe de marée sur 24 h
    trace_maree(hauteur_eau, heure=14)        # ... avec un point à 14h

    trace_carte(points)                       # mer au zéro IGN69
    trace_carte(points, hauteur_eau, 14)      # mer à 14h
    trace_carte(points, hauteur_eau, "5h30")  # l'heure peut aussi s'écrire "5h30"

hauteur_eau : fonction t (heures) -> hauteur d'eau en m au-dessus du zéro hydrographique
points      : liste de (x, y, profondeur)
              x, y en Lambert 93 (m), profondeur en m sous le zéro IGN69
"""
import math

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm

# Cote approximative du zéro hydrographique de Concarneau dans le système IGN69 (m).
# Niveau de la mer en IGN69 = hauteur d'eau (annuaire) + COTE_ZH
COTE_ZH = 0.0

# Palette en deux parties qui se rejoignent à la surface de la mer
_PALETTE = LinearSegmentedColormap.from_list("mer_terre", [
    (0.00, "#08306b"),   # bleu nuit   : beaucoup d'eau
    (0.25, "#2171b5"),   # bleu
    (0.50, "#9ecae1"),   # bleu clair  : très peu d'eau
    (0.50, "#f6e7a8"),   # jaune sable : juste hors de l'eau
    (0.75, "#f4b860"),
    (1.00, "#e8650f"),   # orange      : points les plus hauts
])


# ---------------------------------------------------------------------------
# Outils internes
# ---------------------------------------------------------------------------
def _en_heures(heure):
    """Accepte 14, 14.5, "14h30" ou "14:30" et renvoie des heures décimales."""
    if isinstance(heure, str):
        h, m = heure.lower().replace(":", "h").split("h")
        return int(h) + int(m or 0) / 60
    return float(heure)


def _texte_heure(t):
    """14.5 -> "14h30"."""
    minutes = round(t * 60)
    return f"{minutes // 60:02d}h{minutes % 60:02d}"


def _evalue(fonction, t):
    """Calcule fonction(t) pour un tableau t, même si la fonction utilise math.sin."""
    try:
        return np.asarray(fonction(t), dtype=float) * np.ones_like(t)
    except TypeError:
        return np.array([fonction(v) for v in t], dtype=float)


def _fonction_eleve(hauteur_eau):
    """Si la fonction n'est pas donnée, on cherche hauteur_eau dans le programme de l'élève."""
    if hauteur_eau is not None:
        return hauteur_eau
    import __main__
    if hasattr(__main__, "hauteur_eau"):
        return __main__.hauteur_eau
    raise ValueError("Il faut d'abord écrire la fonction hauteur_eau(t)")


# ---------------------------------------------------------------------------
# Courbe de marée
# ---------------------------------------------------------------------------
def trace_maree(hauteur_eau=None, heure=None, titre="Marée à Concarneau"):
    """Trace la hauteur d'eau sur 24 h.

    hauteur_eau : fonction t (heures) -> hauteur d'eau (m)
    heure       : (facultatif) heure à marquer d'un point rouge
    """
    hauteur_eau = _fonction_eleve(hauteur_eau)
    t = np.linspace(0, 24, 1000)
    h = _evalue(hauteur_eau, t)
    h_max, h_min = h.max(), h.min()
    moy = (h_max + h_min) / 2

    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(t, h, color="#1f5fa8", linewidth=2.5, label="Hauteur d'eau")
    ax.fill_between(t, 0, h, color="#9ecae1", alpha=0.4)

    # Repères pleine mer / basse mer / niveau moyen
    for niveau, nom, couleur, style in [(h_max, "PM", "#08306b", "--"),
                                        (h_min, "BM", "#e8650f", "--"),
                                        (moy, "moyenne", "grey", ":")]:
        ax.axhline(niveau, color=couleur, linestyle=style, linewidth=1)
        ax.text(24.2, niveau, f"{nom} {niveau:.2f} m", va="center", color=couleur)

    # Point à l'heure demandée
    if heure is not None:
        th = _en_heures(heure)
        hh = float(hauteur_eau(th))
        ax.plot(th, hh, "o", color="red", markersize=8, zorder=3)
        ax.annotate(f"{_texte_heure(th)} : {hh:.2f} m", (th, hh),
                    textcoords="offset points", xytext=(8, 10), color="red")

    ax.set_xlim(0, 24)
    ax.set_ylim(0, h_max + 0.5)
    ax.set_xticks(range(0, 25, 2))
    ax.set_xticklabels([f"{k}h" for k in range(0, 25, 2)])
    ax.set_xticks(range(0, 25), minor=True)
    ax.grid(which="major", linestyle="-", alpha=0.5)
    ax.grid(which="minor", linestyle=":", alpha=0.3)
    ax.set_xlabel("Heure")
    ax.set_ylabel("Hauteur d'eau (m, au-dessus du zéro hydrographique)")
    ax.set_title(titre)
    ax.legend(loc="upper left")
    fig.tight_layout()
    plt.show()


# ---------------------------------------------------------------------------
# Carte des fonds
# ---------------------------------------------------------------------------
def trace_carte(points, hauteur_eau=None, heure=None, titre="Bathymétrie Litto3D",
                isobathes=(5, 10, 15, 20)):
    """Affiche la carte des fonds, colorée selon le niveau de la mer.

    points      : liste de (x, y, profondeur)
    hauteur_eau : (facultatif) fonction de marée
    heure       : (facultatif) heure de la journée ; sans heure, la mer est au zéro IGN69
    """
    tableau = np.asarray(points, dtype=float)
    if tableau.ndim != 2 or tableau.shape[1] < 3:
        raise ValueError("points doit être une liste de (x, y, profondeur)")
    x, y, profondeur = tableau[:, 0], tableau[:, 1], tableau[:, 2]

    # Niveau de la mer dans le système IGN69
    if heure is None:
        niveau = 0.0
        sous_titre = "mer au zéro IGN69 (niveau moyen)"
    else:
        hauteur_eau = _fonction_eleve(hauteur_eau)
        th = _en_heures(heure)
        h = float(hauteur_eau(th))
        niveau = h + COTE_ZH
        sous_titre = (f"Concarneau {_texte_heure(th)} – hauteur d'eau {h:.2f} m "
                      f"(mer à {niveau:+.2f} m IGN69)")

    # Mise en grille 2D : chaque x distinct = une colonne, chaque y distinct = une ligne
    xs, col = np.unique(x, return_inverse=True)
    ys, lig = np.unique(y, return_inverse=True)
    relief = np.full((len(ys), len(xs)), np.nan)
    relief[lig, col] = -profondeur - niveau   # < 0 : sous l'eau, > 0 : hors de l'eau

    z_min, z_max = np.nanmin(relief), np.nanmax(relief)
    norme = TwoSlopeNorm(vmin=min(z_min, -0.01), vcenter=0, vmax=max(z_max, 0.01))

    fig, ax = plt.subplots(figsize=(12, 6))
    image = ax.pcolormesh(xs, ys, relief, cmap=_PALETTE, norm=norme, shading="nearest")

    # Trait de côte et isobathes (hauteur d'eau)
    if z_min < 0 < z_max:
        ax.contour(xs, ys, relief, levels=[0], colors="black", linewidths=0.8)
    niveaux = sorted(-p for p in isobathes if z_min < -p < z_max)
    if niveaux:
        iso = ax.contour(xs, ys, relief, levels=niveaux, colors="white",
                         linewidths=0.5, alpha=0.7)
        ax.clabel(iso, fmt=lambda v: f"{-v:.0f} m", fontsize=7)

    fig.colorbar(image, ax=ax, label="Altitude par rapport à la surface de la mer (m)\n"
                                     "négatif = hauteur d'eau")
    ax.set_aspect("equal")
    ax.ticklabel_format(style="plain", useOffset=False)
    ax.set_xlabel("X Lambert 93 (m)")
    ax.set_ylabel("Y Lambert 93 (m)")
    ax.set_title(f"{titre}\n{sous_titre}")
    fig.tight_layout()
    plt.show()
