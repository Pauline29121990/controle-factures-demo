"""Page 4 - Architecture du projet, destinee aux profils techniques."""
from __future__ import annotations

import streamlit as st

st.title("🧩 Architecture du projet")

st.markdown(
    """
    Cette demonstration est une version publique et simplifiee d'une application interne de
    controle de factures fournisseurs pour une entreprise de bijouterie. Deux briques sont
    reprises telles quelles depuis l'application interne (composants visuels generiques,
    sans aucune donnee ni regle propre a un fournisseur reel) ; le reste — parseur, moteur de
    calcul, donnees — est reecrit pour la demo, avec des donnees et des seuils fictifs.
    """
)

st.markdown("### Organisation des modules")

col1, col2 = st.columns(2)
with col1:
    st.markdown(
        """
- **`src/parsing`** — parseur Excel generique (entete + tableau, recherche floue des colonnes)
- **`src/models`** — structures de donnees (dataclasses, Enum)
- **`src/data`** — chargement des fixtures ERP et receptions
- **`src/matching`** — rapprochement facture ↔ ERP, auto-controle prix
        """
    )
with col2:
    st.markdown(
        """
- **`src/rules`** — seuils de tolerance et formule matiere / facon
- **`src/services`** — orchestration et gestion de `st.session_state`
- **`src/ui`** — `style_kit.py` (repris de l'appli reelle) + composants propres a la demo
- **`pages`** — presentation, import & controle, resultats, architecture
        """
    )

st.markdown("### Separation interface / metier")
st.markdown(
    """
    `parsing`, `models`, `matching` et `rules` ne dependent pas de Streamlit : ce sont des
    fonctions et structures Python pures, testables independamment de l'interface. Seul
    `services` orchestre ces modules et gere l'etat de la session ; `ui` et `pages` se
    limitent a l'affichage.
    """
)

st.markdown("### Flux de donnees")
st.markdown(
    "`Fichier Excel importe` → `Parsing (entete + lignes)` → `Auto-controle prix "
    "(poids x or + facon)` → `Rapprochement ERP` → `Resultats` → `Decision utilisateur`"
)

st.markdown("### Ce qui est repris de l'application interne")
st.markdown(
    """
- **`src/ui/style_kit.py`** : cartes KPI et coloration des ecarts a la ligne — copie du module
  de style de l'appli reelle (purement visuel, aucune donnee).
- **Decision integree au tableau** : la decision (acceptee / refusee) se modifie directement
  dans un tableau editable (`st.data_editor` + colonne liste deroulante), avec des boutons
  "tout accepter / tout refuser" — le meme principe que l'editeur de decisions de l'appli
  interne.
- **Technique du parseur** : recherche floue des colonnes par mots-cles, detection automatique
  de la ligne d'entete, lecture tolerante des nombres (`,` ou `.`) — le meme principe que les
  parseurs reels, applique ici a un format de fichier generique plutot qu'a un fournisseur
  precis.
- **Structure de la page Resultats** : synthese → comparaison avec la commande ERP → detail du
  recalcul matiere/facon (replie dans un menu deroulant, pour ne pas alourdir l'ecran principal)
  → recap a la ligne → anomalies et decision.
    """
)

st.markdown("### Strategie de tests")
st.markdown(
    """
    Les tests (`pytest`, dossier `tests/`) couvrent le parsing du fichier de demo, tous les cas
    de rapprochement ERP (conforme, ecarts de quantite / poids / prix, poids dans et hors
    tolerance, ligne sans correspondance, doublon), l'auto-controle prix (recalcul matiere +
    facon), ainsi que le calcul du statut global. Ils s'executent sans serveur Streamlit ni
    dependance externe.
    """
)

st.markdown("### Technologies utilisees")
st.markdown("Python · Streamlit · Pandas · OpenPyXL · pytest")

with st.expander("Exemple de regle metier (extrait)"):
    st.code(
        '''def recalculer_prix_unitaire(poids_unitaire_g, caratage_pour_mille, cours_or_once_usd, facon_eur):
    """Prix unitaire theorique = valeur matiere (poids x cours or au caratage) + facon."""
    valeur_matiere = poids_unitaire_g * cours_or_gramme_eur(cours_or_once_usd, caratage_pour_mille)
    return round(valeur_matiere + facon_eur, 2)''',
        language="python",
    )

st.markdown("### Limites de cette demonstration")
st.markdown(
    """
- Un seul format de fichier (Excel), un seul fournisseur fictif — l'application interne gere
  plusieurs dizaines de formats et de fournisseurs, chacun avec ses propres regles.
- Le cours de l'or et le caratage sont extraits du document, sans possibilite de les corriger
  manuellement dans le formulaire (possible dans l'application interne).
- Les decisions ne sont pas persistees : elles vivent le temps de la session
  (`st.session_state`), sans base de donnees ni fichier ecrit sur le serveur.
    """
)
