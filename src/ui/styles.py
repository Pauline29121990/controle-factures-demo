"""Complements visuels propres a la demo (au-dessus de style_kit, qui est le theme repris de l'appli reelle)."""
from __future__ import annotations

import streamlit as st

STATUT_COLORS: dict[str, str] = {
    "Conforme": "#16a34a",
    "A verifier": "#b45309",
    "Anomalie": "#b91c1c",
    "Information": "#2563eb",
}


def apply_demo_extras() -> None:
    """CSS additionnel specifique a la demo (encart d'avertissement 'donnees fictives')."""
    st.markdown(
        """
        <style>
        .demo-disclaimer {
            background: rgba(37, 99, 235, 0.08);
            border-left: 3px solid #2563eb;
            border-radius: 0.3rem;
            padding: 0.6rem 0.9rem;
            font-size: 0.9rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
