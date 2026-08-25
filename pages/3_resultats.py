"""Page 3 - Resultats complets du controle (KPI, auto-controle, rapprochement ERP, decision)."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from src.models.control_models import Decision, Statut
from src.services.control_service import (
    enregistrer_decision,
    get_erp_lines,
    get_invoice_lines,
    get_metadata,
    get_receptions,
    get_recalcul_lignes,
    get_resultat,
    montant_erp_revalorise,
    reinitialiser_demo,
)
from src.ui.components import format_amount, format_gap, format_weight, kpi_row, lignes_to_dataframe, style_lignes
from src.ui.style_kit import (
    COLOR_DANGER,
    COLOR_SUCCESS,
    kpi_card_compa2,
    kpi_card_compa3,
    kpi_card_ecart,
    kpi_card_recap_small,
    render_status_table,
)
from src.ui.styles import STATUT_COLORS

st.title("📊 Resultats du controle")

resultat = get_resultat()
if resultat is None:
    st.info("Importe d'abord une facture depuis la page Import & controle.")
    if st.button("Aller a l'import →", type="primary"):
        st.switch_page("pages/2_controle.py")
    st.stop()

metadata = get_metadata()
invoice_lines = get_invoice_lines()
erp_lines = get_erp_lines()
recalcul_lignes = get_recalcul_lignes()

if st.button("↺ Nouvelle facture"):
    reinitialiser_demo()
    st.switch_page("pages/2_controle.py")

st.info(
    f"""
    **Fournisseur** : {metadata.fournisseur}
    **Commande** : {metadata.commande}
    **Facture** : {invoice_lines[0].facture if invoice_lines else "-"}
    **Cours or (once, USD)** : {metadata.cours_or_once_usd:,.2f}
    **Caratage** : {metadata.caratage_pour_mille} pour mille
    """.replace(",", " ")
)

# --- Synthese ----------------------------------------------------------------------

kpi_row(resultat)

# --- Ce que dit le document ----------------------------------------------------------

st.subheader("📑 Ce que dit le document fournisseur")
st.caption("Totaux recuperes directement depuis le fichier importe, sans recalcul applicatif.")

qte_doc = sum(l.quantite for l in invoice_lines)
poids_doc = sum(l.poids_g for l in invoice_lines)
montant_doc = sum(l.quantite * l.prix_unitaire for l in invoice_lines)

c1, c2, c3, c4 = st.columns(4)
kpi_card_recap_small(c1, "Quantite totale", f"{qte_doc:.0f} pieces")
kpi_card_recap_small(c2, "Poids total", format_weight(poids_doc))
kpi_card_recap_small(c3, "Montant total declare", format_amount(montant_doc))
kpi_card_recap_small(c4, "Cours or (once)", f"{metadata.cours_or_once_usd:,.2f} $".replace(",", " "))

# --- Ce que l'application recalcule (auto-controle) ------------------------------

st.subheader("⚙️ Ce que l'application recalcule")
st.caption(
    "Pour chaque reference, le prix declare est compare a un prix theorique = "
    "poids x cours de l'or (au caratage du document) + facon negociee (issue de l'ERP)."
)

if not recalcul_lignes:
    st.info("Aucune reference du document n'a de facon connue dans l'ERP : recalcul impossible.")
else:
    recalcul_rows = [
        {
            "Reference": l.reference,
            "Prix declare (EUR)": l.prix_declare,
            "Prix recalcule (EUR)": l.prix_recalcule,
            "Ecart (%)": l.ecart_pct,
            "Statut": l.statut.value,
        }
        for l in recalcul_lignes
    ]
    recalcul_df = pd.DataFrame(recalcul_rows)
    styled = recalcul_df.style.format(
        {"Prix declare (EUR)": "{:.2f}", "Prix recalcule (EUR)": "{:.2f}", "Ecart (%)": "{:+.1f} %"}
    )

    def _highlight(value: str) -> str:
        color = STATUT_COLORS.get(value)
        return f"color:{color};font-weight:700;" if color else ""

    styled = styled.applymap(_highlight, subset=["Statut"])
    st.dataframe(styled, use_container_width=True, hide_index=True)

    nb_recalcul_anomalies = sum(1 for l in recalcul_lignes if l.statut == Statut.ANOMALIE)
    if nb_recalcul_anomalies:
        st.warning(f"{nb_recalcul_anomalies} reference(s) avec un ecart entre prix declare et prix recalcule.")
    else:
        st.success("Le prix declare correspond au prix recalcule sur toutes les references.")

# --- Ce qu'il y a dans la commande ERP --------------------------------------------

st.subheader("📌 Ce qu'il y a dans la commande ERP")

qte_erp = sum(l.quantite_commandee for l in erp_lines)
poids_erp = sum(l.poids_attendu_g for l in erp_lines)
montant_erp = sum(l.quantite_commandee * l.prix_unitaire_attendu for l in erp_lines)

c1, c2, c3 = st.columns(3)
kpi_card_recap_small(c1, "Quantite commandee", f"{qte_erp:.0f} pieces")
kpi_card_recap_small(c2, "Poids attendu", format_weight(poids_erp))
kpi_card_recap_small(c3, "Montant attendu", format_amount(montant_erp))

with st.expander("Apercu des bons de reception (3e source rapprochee par l'application reelle)"):
    st.dataframe(
        [
            {
                "Commande": r.commande,
                "Reference": r.reference,
                "Qte recue": r.quantite_recue,
                "Poids recu (g)": r.poids_recu_g,
                "Date de reception": r.date_reception,
            }
            for r in get_receptions()
        ],
        use_container_width=True,
        hide_index=True,
    )

# --- Comparaison avec la commande ERP ---------------------------------------------

st.subheader("🔎 Comparaison avec la commande ERP")

qte_gap = qte_doc - qte_erp
poids_gap = poids_doc - poids_erp
montant_gap = montant_doc - montant_erp

c1, c2, c3 = st.columns(3)
qte_delta_text, qte_delta_color = format_gap(qte_gap, lambda v: f"{v:.0f} pieces")
kpi_card_compa2(c1, "Qte facturee", "Qte commandee", f"{qte_doc:.0f}", f"{qte_erp:.0f}", qte_delta_text, qte_delta_color)
poids_delta_text, poids_delta_color = format_gap(poids_gap, format_weight)
kpi_card_compa2(c2, "Poids document", "Poids commande", format_weight(poids_doc), format_weight(poids_erp), poids_delta_text, poids_delta_color)
montant_delta_text, montant_delta_color = format_gap(montant_gap, format_amount)
kpi_card_compa2(c3, "Montant document", "Montant commande", format_amount(montant_doc), format_amount(montant_erp), montant_delta_text, montant_delta_color)

st.markdown("")
c4, c5 = st.columns(2)
montant_revalorise = montant_erp_revalorise(erp_lines, metadata.caratage_pour_mille, metadata.cours_or_once_usd)
kpi_card_compa3(
    c4,
    "Montant ERP (negocie)",
    "Montant ERP revalorise",
    "Ecart",
    format_amount(montant_erp),
    format_amount(montant_revalorise),
    format_amount(montant_revalorise - montant_erp),
)
ecart_total_color = COLOR_SUCCESS if abs(montant_gap) < 0.005 else COLOR_DANGER
kpi_card_ecart(c5, "Ecart total document / ERP", format_amount(montant_gap), ecart_total_color)
st.caption("« Montant ERP revalorise » : ce que couterait la commande ERP au cours de l'or du document controle.")

# --- Recap a la ligne --------------------------------------------------------------

st.markdown("### Recap a la ligne")
df = lignes_to_dataframe(resultat.lignes)
st.dataframe(style_lignes(df), use_container_width=True, hide_index=True)

# --- Recap des anomalies ------------------------------------------------------------

st.subheader("🚨 Recap des anomalies")
lignes_a_traiter = [l for l in resultat.lignes if l.statut != Statut.CONFORME]
if not lignes_a_traiter:
    st.success("Aucune anomalie : toutes les lignes sont conformes.")
else:
    status_rows = [(l.statut.value, [l.reference, l.commentaire]) for l in lignes_a_traiter]
    render_status_table(
        status_col_label="Statut",
        status_rows=status_rows,
        value_columns=["Reference", "Detail"],
        status_colors=STATUT_COLORS,
    )

# --- Decision --------------------------------------------------------------------

anomalies = resultat.lignes_anomalies
if anomalies:
    st.subheader("✅ Decision")
    st.caption("Pour chaque anomalie, accepte ou refuse l'ecart constate - comme le ferait un controleur.")
    ordre_decisions = [Decision.EN_ATTENTE, Decision.ACCEPTEE, Decision.REFUSEE]
    for ligne in anomalies:
        st.markdown(f"**{ligne.reference}** — {ligne.libelle}")
        choix = st.radio(
            f"Decision pour {ligne.reference}",
            options=[d.value for d in ordre_decisions],
            index=ordre_decisions.index(ligne.decision),
            horizontal=True,
            key=f"decision_{ligne.reference}",
            label_visibility="collapsed",
        )
        enregistrer_decision(ligne.reference, Decision(choix))

    st.markdown(f"### Statut global : {resultat.statut_global}")

st.markdown("---")
if st.button("🧩 Voir l'architecture du projet"):
    st.switch_page("pages/4_architecture.py")
