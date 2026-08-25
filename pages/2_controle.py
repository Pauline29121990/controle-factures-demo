"""Page 2 - Import du document fournisseur (le controle complet s'affiche page 3, Resultats)."""
from __future__ import annotations

import streamlit as st

from src.config import COMMANDE_DEMO, FACTURE_DEMO_PATH, FOURNISSEUR_DEMO
from src.services.control_service import lancer_demo

st.title("🔎 Import & controle")

st.header("Parametres facture")
st.selectbox("Fournisseur", [FOURNISSEUR_DEMO], disabled=True)
st.selectbox("Type de document", ["Facture"], disabled=True)
st.text_input("Numero de commande", value=COMMANDE_DEMO, disabled=True)
st.date_input("Date du document", format="DD/MM/YYYY")

st.markdown("### Document a controler")
source = st.radio(
    "Source du document",
    ["Fichier d'exemple", "Importer mon propre fichier"],
    horizontal=True,
    label_visibility="collapsed",
)

uploaded_file = None
if source == "Fichier d'exemple":
    st.info(f"Fichier utilise : `{FACTURE_DEMO_PATH.name}` (fourni avec la demo).")
    st.caption(
        "Astuce : modifie les valeurs de `data/facture_demo.xlsx` pour rejouer le controle "
        "avec d'autres donnees fictives, sans toucher au code."
    )
else:
    uploaded_file = st.file_uploader(
        "Importer la facture fournisseur (Excel)",
        type=["xlsx"],
        help=(
            "Format attendu : un petit bloc d'en-tete (numero, date, cours or, caratage) "
            "puis un tableau avec les colonnes Reference / Designation / Quantite / "
            "Poids unitaire (g) / Prix unitaire (EUR)."
        ),
    )

if st.button("Lancer le controle →", type="primary"):
    if source == "Importer mon propre fichier" and uploaded_file is None:
        st.error("Importe un fichier, ou choisis le fichier d'exemple ci-dessus.")
    else:
        try:
            lancer_demo(uploaded_file)
            st.switch_page("pages/3_resultats.py")
        except ValueError as exc:
            st.error(str(exc))
