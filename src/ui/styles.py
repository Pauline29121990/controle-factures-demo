"""Complements visuels propres a la demo (au-dessus de style_kit, qui est le theme repris de l'appli reelle)."""
from __future__ import annotations
from src.ui.style_kit import COLOR_SUCCESS_KPI, COLOR_END_KPI, COLOR_WARNING_KPI, COLOR_SUCCESS_TEXT, COLOR_END_TEXT, COLOR_WARNING_TEXT

import streamlit as st

STATUT_COLORS: dict[str, str] = {
    "Conforme": "#16a34a",
    "A verifier": "#b45309",
    "Anomalie": "#b91c1c",
    "Information": "#2563eb",
}

STATUT_GLOBAL_COLORS_bg = {
    "Conforme": COLOR_SUCCESS_KPI,              # vert
    "Controle termine": COLOR_END_KPI,          # bleu
    "En attente de decision": COLOR_WARNING_KPI, # orange
}

STATUT_GLOBAL_COLORS_text = {
    "Conforme": COLOR_SUCCESS_TEXT,              # vert
    "Controle termine": COLOR_END_TEXT,          # bleu
    "En attente de decision": COLOR_WARNING_TEXT, # orange
}


def apply_demo_extras() -> None:
    """CSS additionnel specifique a la demo (encart d'avertissement 'donnees fictives')."""
    st.markdown(
        """
        <style>
        .demo-disclaimer {
            background: rgba(70, 191, 185, 0.08);
            border-left: 3px solid #2debe7;
            border-radius: 0.3rem;
            padding: 0.6rem 0.9rem;
            font-size: 0.9rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
