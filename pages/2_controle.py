"""Page 2 - Import du document fournisseur (le controle complet s'affiche page 3, Resultats)."""
from __future__ import annotations

import streamlit as st

from src.config import COMMANDE_DEMO, FACTURE_DEMO2_PATH, FACTURE_DEMO_PATH, FOURNISSEUR_DEMO
from src.services.control_service import lancer_demo

st.title("🔎 Import & controle")

st.header("Parametres facture")
st.selectbox("Fournisseur", [FOURNISSEUR_DEMO], disabled=True)
st.selectbox("Type de document", ["Facture"], disabled=True)
st.text_input("Numero de commande", value=COMMANDE_DEMO, disabled=True)
st.date_input("Date du document", format="DD/MM/YYYY")

st.markdown("### Document a controler")
SOURCE_EXEMPLE_1 = "Fichier d'exemple 1 (avec anomalies)"
SOURCE_EXEMPLE_2 = "Fichier d'exemple 2 (facture quasi conforme)"
SOURCE_IMPORT = "Importer mon propre fichier"

source = st.radio(
    "Source du document",
    [SOURCE_EXEMPLE_1, SOURCE_EXEMPLE_2, SOURCE_IMPORT],
    horizontal=True,
    label_visibility="collapsed",
)

uploaded_file = None
source_path = None
if source == SOURCE_EXEMPLE_1:
    source_path = FACTURE_DEMO_PATH
    st.info(f"Fichier utilise : `{FACTURE_DEMO_PATH.name}` (fourni avec la demo).")
    st.caption(
        "Scenario avec plusieurs cas : ecart de quantite, ecart de poids dans et hors "
        "tolerance, ecart de prix, doublon et ligne sans correspondance ERP."
    )
elif source == SOURCE_EXEMPLE_2:
    source_path = FACTURE_DEMO2_PATH
    st.info(f"Fichier utilise : `{FACTURE_DEMO2_PATH.name}` (fourni avec la demo).")
    st.caption("Scenario avec une seule anomalie restante (ecart de poids hors tolerance).")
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

st.caption(
    "Astuce : modifie les valeurs d'un des fichiers dans `data/` pour rejouer le controle "
    "avec d'autres donnees fictives, sans toucher au code."
)

if st.button("Lancer le controle →", type="primary"):
    if source == SOURCE_IMPORT and uploaded_file is None:
        st.error("Importe un fichier, ou choisis un des fichiers d'exemple ci-dessus.")
    else:
        fichier_a_utiliser = uploaded_file if source == SOURCE_IMPORT else source_path
        try:
            lancer_demo(fichier_a_utiliser)
            st.switch_page("pages/3_resultats.py")
        except ValueError as exc:
            st.error(str(exc))
