"""Page 1 - Presentation du probleme metier."""
from __future__ import annotations

import streamlit as st

from src.config import FOURNISSEUR_DEMO
from src.ui.components import disclaimer

st.title("🧾 Controle des factures fournisseurs — demonstration")
st.caption(
    "Version publique et allegee, construite a partir de donnees entierement fictives, "
    "pour presenter le fonctionnement d'une application interne de controle facture / ERP."
)

disclaimer()

st.markdown("## Le probleme metier")
st.markdown(
    """
    Une entreprise de bijouterie recoit des factures de ses fournisseurs et doit verifier,
    avant paiement, qu'elles correspondent bien a ce qui a ete commande : memes quantites,
    memes poids, memes prix — et, pour des pieces en or, un prix coherent avec le cours du
    metal au moment de la facturation. Fait manuellement, ce controle est lent et source
    d'erreurs, d'autant plus avec des dizaines de fournisseurs, chacun avec son propre format
    de document.
    """
)

col1, col2 = st.columns(2)
with col1:
    st.markdown("### Les documents rapproches")
    st.markdown(
        """
- **Facture fournisseur** — ce que le fournisseur facture (fichier importe)
- **Commande ERP** — ce qui a ete commande, au prix negocie
- **Bon de reception** — ce qui a ete physiquement recu *(apercu page Import & controle)*
        """
    )
with col2:
    st.markdown("### Le role de l'application")
    st.markdown(
        """
- Importer un document fournisseur et en extraire les lignes et l'en-tete
- Recalculer un prix theorique (poids x cours or + facon) pour auto-controler le document
- Rapprocher chaque ligne avec sa ligne ERP et qualifier l'ecart
- Restituer une decision claire, ligne par ligne
        """
    )

st.markdown("---")
st.markdown(
    f"Le scenario propose met en scene **{FOURNISSEUR_DEMO}**, un fournisseur fictif, sur une "
    "facture de 8 lignes construite pour illustrer les principaux cas rencontres en conditions "
    "reelles : ligne conforme, ecart de quantite, ecart de poids dans et hors tolerance, "
    "ecart de prix, doublon et ligne sans correspondance ERP."
)

if st.button("Importer une facture →", type="primary"):
    st.switch_page("pages/2_controle.py")
