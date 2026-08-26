"""Composants Streamlit reutilises par les pages de la demo (au-dessus de style_kit)."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from src.config import DISCLAIMER
from src.models.control_models import LigneControle, ResultatControle
from src.ui.style_kit import (
    COLOR_DANGER,
    COLOR_PANEL_SOFT,
    COLOR_SUCCESS,
    background_ecart,
    color_diff_poids,
    color_diff_px_unit,
    color_diff_qte,
    kpi_card_recap_small,
    COLOR_PANEL,
    COLOR_TEXT,
    COLOR_SUCCESS_KPI
)
from src.ui.styles import STATUT_COLORS, STATUT_GLOBAL_COLORS_bg, STATUT_GLOBAL_COLORS_text


def disclaimer() -> None:
    st.markdown(f'<div class="demo-disclaimer">ℹ️ {DISCLAIMER}</div>', unsafe_allow_html=True)


def format_amount(value: float) -> str:
    return f"{value:,.2f} EUR".replace(",", " ").replace(".", ",")


def format_weight(value: float) -> str:
    return f"{value:,.2f} g".replace(",", " ").replace(".", ",")


def format_gap(value: float, formatter) -> tuple[str, str]:
    """Texte + couleur pour un ecart (vert si nul, rouge sinon)."""
    color = COLOR_SUCCESS if abs(value) < 0.005 else COLOR_DANGER
    sign = "+" if value > 0 else ""
    return f"{sign}{formatter(value)} ecart", color


def kpi_row(resultat: ResultatControle) -> None:
    cols = st.columns(3)
    couleur_fond = STATUT_GLOBAL_COLORS_bg.get(resultat.statut_global, COLOR_PANEL)
    couleur_texte = STATUT_GLOBAL_COLORS_text.get(resultat.statut_global, COLOR_TEXT)
    kpi_card_recap_small(cols[0], "Statut global", resultat.statut_global, card_bg=couleur_fond, value_color=couleur_texte)
    nb_anomalies = len(resultat.lignes_anomalies)
    if nb_anomalies == 0:
        couleur_fond_anomalies, couleur_texte_anomalies = COLOR_PANEL, COLOR_SUCCESS
    else:
        couleur_fond_anomalies, couleur_texte_anomalies = COLOR_PANEL, COLOR_DANGER
    kpi_card_recap_small(
        cols[1], "Anomalies detectees", str(nb_anomalies),
        card_bg=couleur_fond_anomalies, value_color=couleur_texte_anomalies,
    )
    kpi_card_recap_small(
        cols[2], "Ecart total document / ERP", format_amount(resultat.montant_ecart),
        value_color=COLOR_SUCCESS if abs(resultat.montant_ecart) < 0.005 else COLOR_DANGER
    )


def lignes_to_dataframe(lignes: list[LigneControle]) -> pd.DataFrame:
    """Tableau comparatif facture / ERP : colonnes d'ecart en valeur numerique (pour la coloration)."""
    rows = [
        {
            "Reference": ligne.reference,
            "Libelle": ligne.libelle,
            "Qte facture": ligne.quantite_facturee,
            "Qte ERP": ligne.quantite_erp if ligne.quantite_erp is not None else pd.NA,
            "Ecart quantite": (
                ligne.quantite_facturee - ligne.quantite_erp if ligne.quantite_erp is not None else pd.NA
            ),
            "Poids facture (g)": ligne.poids_facture_g,
            "Poids ERP (g)": ligne.poids_erp_g if ligne.poids_erp_g is not None else pd.NA,
            "Ecart poids (%)": ligne.ecart_poids_pct if ligne.ecart_poids_pct is not None else pd.NA,
            "Prix facture (EUR)": ligne.prix_facture,
            "Prix ERP (EUR)": ligne.prix_erp if ligne.prix_erp is not None else pd.NA,
            "Ecart prix (%)": ligne.ecart_prix_pct if ligne.ecart_prix_pct is not None else pd.NA,
            "Statut": ligne.statut.value,
            "Decision": ligne.decision.value,
        }
        for ligne in lignes
    ]
    return pd.DataFrame(rows)


def _highlight_statut(value: str) -> str:
    color = STATUT_COLORS.get(value)
    if not color:
        return ""
    return f"background-color: {COLOR_PANEL_SOFT}; color: {color}; font-weight: 700;"


def style_lignes(df: pd.DataFrame) -> "pd.io.formats.style.Styler":
    """Colore les colonnes d'ecart (comme dans l'application reelle) et la colonne Statut."""
    styler = df.style.format(
        {
            "Ecart quantite": lambda v: "-" if pd.isna(v) else f"{int(v):+d}",
            "Ecart poids (%)": lambda v: "-" if pd.isna(v) else f"{v:+.1f} %",
            "Ecart prix (%)": lambda v: "-" if pd.isna(v) else f"{v:+.1f} %",
            "Poids facture (g)": "{:.2f}",
            "Poids ERP (g)": lambda v: "-" if pd.isna(v) else f"{v:.2f}",
            "Prix facture (EUR)": "{:.2f}",
            "Prix ERP (EUR)": lambda v: "-" if pd.isna(v) else f"{v:.2f}",
        }
    )
    for column, colorer in (
        ("Ecart poids (%)", color_diff_poids),
        ("Ecart quantite", color_diff_qte),
        ("Ecart prix (%)", color_diff_px_unit),
    ):
        styler = styler.applymap(colorer, subset=[column])
    styler = styler.applymap(background_ecart, subset=["Poids facture (g)", "Poids ERP (g)"])
    styler = styler.applymap(_highlight_statut, subset=["Statut"])
    return styler
