"""Point d'entree de la demo publique.

Role de ce fichier : configuration de page, initialisation de l'etat de session et
navigation entre les 4 ecrans. Aucune logique metier ici (deleguee a src/).
"""
from __future__ import annotations

import streamlit as st

from src.config import APP_TITLE
from src.services.control_service import init_session_state
from src.ui.style_kit import apply_global_theme
from src.ui.styles import apply_demo_extras

st.set_page_config(page_title=APP_TITLE, page_icon="🧾", layout="wide")
apply_global_theme()
apply_demo_extras()
init_session_state()

pages = [
    st.Page("pages/1_presentation.py", title="Presentation", icon="🧾", default=True),
    st.Page("pages/2_controle.py", title="Import & controle", icon="🔎"),
    st.Page("pages/3_resultats.py", title="Resultats", icon="📊"),
    st.Page("pages/4_architecture.py", title="Architecture", icon="🧩"),
]

navigation = st.navigation(pages)
navigation.run()
