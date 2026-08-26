"""Page 3 - Resultats complets du controle (KPI, auto-controle, rapprochement ERP, decision)."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from src.models.control_models import Decision, Statut
from src.services.control_service import (
    apply_decision,
    enregistrer_decision,
    get_erp_lines,
    get_invoice_lines,
    get_metadata,
    get_receptions,
    get_recalcul_lignes,
    get_resultat,
    reinitialiser_demo,
)
from src.ui.components import format_amount, format_gap, format_weight, kpi_row, lignes_to_dataframe, style_lignes
from src.ui.style_kit import (
    COLOR_DANGER,
    COLOR_SUCCESS,
    kpi_card_compa2,
    render_icon_kpi_card,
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

if st.button("⟳ Nouvelle facture"):
    reinitialiser_demo()
    st.switch_page("pages/2_controle.py")

st.caption(
    f"""
    **Fournisseur** : {metadata.fournisseur}
    **Commande** : {metadata.commande}
    **Facture** : {invoice_lines[0].facture if invoice_lines else "-"}
    **Cours or (once, USD)** : {metadata.cours_or_once_usd:,.2f}
    **Caratage** : {metadata.caratage_pour_mille}
    """.replace(",", " ")
)

st.write('---')

# --- Synthese ----------------------------------------------------------------------

kpi_row(resultat)


# --- Comparaison avec la commande ERP ---------------------------------------------
st.write('---')
st.subheader("Comparaison avec la commande ERP")
st.write('')

qte_doc = sum(l.quantite for l in invoice_lines)
poids_doc = sum(l.poids_g for l in invoice_lines)
montant_doc = sum(l.quantite * l.prix_unitaire for l in invoice_lines)

qte_erp = sum(l.quantite_commandee for l in erp_lines)
poids_erp = sum(l.poids_attendu_g for l in erp_lines)
montant_erp = sum(l.quantite_commandee * l.prix_unitaire_attendu for l in erp_lines)

qte_gap = qte_doc - qte_erp
poids_gap = poids_doc - poids_erp
montant_gap = montant_doc - montant_erp

c1, c2, c3 = st.columns(3)
qte_delta_text, qte_delta_color = format_gap(qte_gap, lambda v: f"{v:.0f} pieces")
kpi_card_compa2(c1, "Qte facturee", "Qte commandee", f"{qte_doc:.0f}", f"{qte_erp:.0f}", qte_delta_text, qte_delta_color, icon_name="cart")
poids_delta_text, poids_delta_color = format_gap(poids_gap, format_weight)
kpi_card_compa2(c2, "Poids document", "Poids commande", format_weight(poids_doc), format_weight(poids_erp), poids_delta_text, poids_delta_color, icon_name="package")
montant_delta_text, montant_delta_color = format_gap(montant_gap, format_amount)
kpi_card_compa2(c3, "Montant document", "Montant commande", format_amount(montant_doc), format_amount(montant_erp), montant_delta_text, montant_delta_color, icon_name="moneybag")

st.write('')

with st.expander("🔍 Voir le detail du recalcul matiere / facon"):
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
                "Poids (g)": l.poids_unitaire_g,
                "Valeur matiere (EUR)": l.valeur_matiere_eur,
                "Facon (EUR)": l.facon_eur,
                "Prix declare (EUR)": l.prix_declare,
                "Prix recalcule (EUR)": l.prix_recalcule,
                "Ecart (%)": l.ecart_pct,
                "Statut": l.statut.value,
            }
            for l in recalcul_lignes
        ]
        recalcul_df = pd.DataFrame(recalcul_rows)
        styled = recalcul_df.style.format(
            {
                "Poids (g)": "{:.2f}",
                "Valeur matiere (EUR)": "{:.2f}",
                "Facon (EUR)": "{:.2f}",
                "Prix declare (EUR)": "{:.2f}",
                "Prix recalcule (EUR)": "{:.2f}",
                "Ecart (%)": "{:+.1f} %",
            }
        )

        def _highlight(value: str) -> str:
            color = STATUT_COLORS.get(value)
            return f"color:{color};font-weight:700;" if color else ""

        styled = styled.applymap(_highlight, subset=["Statut"])
        st.dataframe(styled, use_container_width=True, hide_index=True)
        st.caption("Lecture : **Valeur matiere + Facon = Prix recalcule**, compare au prix declare.")

        nb_recalcul_anomalies = sum(1 for l in recalcul_lignes if l.statut == Statut.ANOMALIE)
        if nb_recalcul_anomalies:
            st.warning(f"{nb_recalcul_anomalies} reference(s) avec un ecart entre prix declare et prix recalcule.")
        else:
            st.success("Le prix declare correspond au prix recalcule sur toutes les references.")

# --- Recap a la ligne --------------------------------------------------------------

st.markdown("### Recap a la ligne")
df = lignes_to_dataframe(resultat.lignes)
st.dataframe(style_lignes(df), use_container_width=True, hide_index=True)

# --- Anomalies & decision -----------------------------------------------------------

st.subheader("🚨 Anomalies & decision")
anomalies = resultat.lignes_anomalies
if not anomalies:
    st.success("Aucune anomalie : toutes les lignes sont conformes.")
else:
    st.caption(
        "Decision modifiable directement dans le tableau, ligne par ligne - "
        "comme dans l'application interne."
    )

    revision = st.session_state.get("decision_editor_revision", 0)
    bulk_col1, bulk_col2 = st.columns(2)
    tout_accepter = bulk_col1.button("✅ Tout accepter", use_container_width=True)
    tout_refuser = bulk_col2.button("❌ Tout refuser", use_container_width=True)
    if tout_accepter or tout_refuser:
        decision_en_masse = Decision.ACCEPTEE if tout_accepter else Decision.REFUSEE
        for ligne in anomalies:
            apply_decision(resultat, ligne.reference, decision_en_masse)
            enregistrer_decision(ligne.reference, decision_en_masse)
        revision += 1
        st.session_state["decision_editor_revision"] = revision

    decision_df = pd.DataFrame(
        [
            {
                "Reference": l.reference,
                "Libelle": l.libelle,
                "Commentaire": l.commentaire,
                "Decision": l.decision.value,
            }
            for l in anomalies
        ]
    )
    edited = st.data_editor(
        decision_df,
        hide_index=True,
        use_container_width=True,
        disabled=["Reference", "Libelle", "Commentaire"],
        column_config={
            "Decision": st.column_config.SelectboxColumn(
                "Decision",
                options=[d.value for d in (Decision.EN_ATTENTE, Decision.ACCEPTEE, Decision.REFUSEE)],
                required=True,
            )
        },
        key=f"decision_editor_{revision}",
    )
    for _, row in edited.iterrows():
        decision = Decision(row["Decision"])
        apply_decision(resultat, row["Reference"], decision)
        enregistrer_decision(row["Reference"], decision)

    st.markdown(f"### Statut global : {resultat.statut_global}")

st.markdown("---")
if st.button("🧩 Voir l'architecture du projet"):
    st.switch_page("pages/4_architecture.py")
