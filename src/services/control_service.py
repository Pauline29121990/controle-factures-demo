"""Orchestration du controle : import, rapprochement, decisions et etat de session Streamlit.

`build_resultat`, `apply_decision` et `montant_erp_revalorise` sont des fonctions pures
(aucune dependance a `st.session_state`), testables sans serveur Streamlit. Le reste de ce
module est le seul point d'entree autorise a lire/ecrire `st.session_state`, pour ne pas
eparpiller la gestion de l'etat dans les pages.
"""
from __future__ import annotations

import streamlit as st

from src.config import FACTURE_DEMO_PATH
from src.data.demo_loader import load_erp_lines, load_reception_lines
from src.matching.matcher import match_invoice_to_erp, verify_recalcul
from src.models.control_models import (
    Decision,
    DocumentMetadata,
    ErpOrderLine,
    InvoiceLine,
    ReceptionLine,
    ResultatControle,
    Statut,
)
from src.parsing.parser_demo import parse_demo_facture
from src.rules.control_rules import recalculer_prix_unitaire

_SESSION_KEY_RESULTAT = "resultat_controle"
_SESSION_KEY_RECALCUL = "lignes_recalcul"
_SESSION_KEY_INVOICE_LINES = "invoice_lines"
_SESSION_KEY_METADATA = "document_metadata"
_SESSION_KEY_DECISIONS = "decisions_anomalies"
_SESSION_KEY_DEMO_LANCEE = "demo_lancee"


def build_resultat(invoice_lines: list[InvoiceLine], erp_lines: list[ErpOrderLine]) -> ResultatControle:
    """Calcule le resultat du rapprochement ERP a partir de lignes deja chargees. Fonction pure."""
    return ResultatControle(lignes=match_invoice_to_erp(invoice_lines, erp_lines))


def apply_decision(resultat: ResultatControle, reference: str, decision: Decision) -> None:
    """Applique une decision utilisateur sur la ligne en anomalie correspondante. Fonction pure."""
    for ligne in resultat.lignes:
        if ligne.reference == reference and ligne.statut == Statut.ANOMALIE:
            ligne.decision = decision


def montant_erp_revalorise(erp_lines: list[ErpOrderLine], caratage_pour_mille: int, cours_or_once_usd: float) -> float:
    """Montant total ERP si chaque ligne etait repriee au cours de l'or du document controle.

    Illustre l'impact d'une variation du cours de l'or entre la negociation (prix ERP) et le
    controle de la facture (cours du document).
    """
    total = 0.0
    for ligne in erp_lines:
        poids_unitaire = ligne.poids_attendu_g / ligne.quantite_commandee
        prix_revalorise = recalculer_prix_unitaire(
            poids_unitaire_g=poids_unitaire,
            caratage_pour_mille=caratage_pour_mille,
            cours_or_once_usd=cours_or_once_usd,
            facon_eur=ligne.facon_attendue_eur,
        )
        total += prix_revalorise * ligne.quantite_commandee
    return round(total, 2)


def init_session_state() -> None:
    """Point d'entree unique pour initialiser les cles de session_state de la demo."""
    st.session_state.setdefault(_SESSION_KEY_DEMO_LANCEE, False)
    st.session_state.setdefault(_SESSION_KEY_RESULTAT, None)
    st.session_state.setdefault(_SESSION_KEY_RECALCUL, [])
    st.session_state.setdefault(_SESSION_KEY_INVOICE_LINES, [])
    st.session_state.setdefault(_SESSION_KEY_METADATA, None)
    st.session_state.setdefault(_SESSION_KEY_DECISIONS, {})


def lancer_demo(uploaded_file=None) -> None:
    """Parse la facture (fichier importe, ou fichier d'exemple par defaut) et lance le controle."""
    source = uploaded_file if uploaded_file is not None else FACTURE_DEMO_PATH
    invoice_lines, metadata = parse_demo_facture(source)
    erp_lines = load_erp_lines()

    st.session_state[_SESSION_KEY_INVOICE_LINES] = invoice_lines
    st.session_state[_SESSION_KEY_METADATA] = metadata
    st.session_state[_SESSION_KEY_RESULTAT] = build_resultat(invoice_lines, erp_lines)
    st.session_state[_SESSION_KEY_RECALCUL] = verify_recalcul(
        invoice_lines, erp_lines, metadata.caratage_pour_mille, metadata.cours_or_once_usd
    )
    st.session_state[_SESSION_KEY_DECISIONS] = {}
    st.session_state[_SESSION_KEY_DEMO_LANCEE] = True


def reinitialiser_demo() -> None:
    """Reinitialise entierement le parcours, sans redemarrer l'application."""
    st.session_state[_SESSION_KEY_RESULTAT] = None
    st.session_state[_SESSION_KEY_RECALCUL] = []
    st.session_state[_SESSION_KEY_INVOICE_LINES] = []
    st.session_state[_SESSION_KEY_METADATA] = None
    st.session_state[_SESSION_KEY_DECISIONS] = {}
    st.session_state[_SESSION_KEY_DEMO_LANCEE] = False


def demo_est_lancee() -> bool:
    return bool(st.session_state.get(_SESSION_KEY_DEMO_LANCEE, False))


def get_resultat() -> ResultatControle | None:
    """Retourne le resultat du rapprochement ERP avec les decisions deja prises appliquees."""
    resultat: ResultatControle | None = st.session_state.get(_SESSION_KEY_RESULTAT)
    if resultat is None:
        return None
    decisions: dict[str, Decision] = st.session_state.get(_SESSION_KEY_DECISIONS, {})
    for reference, decision in decisions.items():
        apply_decision(resultat, reference, decision)
    return resultat


def get_recalcul_lignes() -> list:
    return st.session_state.get(_SESSION_KEY_RECALCUL, [])


def get_invoice_lines() -> list[InvoiceLine]:
    return st.session_state.get(_SESSION_KEY_INVOICE_LINES, [])


def get_metadata() -> DocumentMetadata | None:
    return st.session_state.get(_SESSION_KEY_METADATA)


def enregistrer_decision(reference: str, decision: Decision) -> None:
    st.session_state[_SESSION_KEY_DECISIONS][reference] = decision


def get_erp_lines() -> list[ErpOrderLine]:
    return load_erp_lines()


def get_receptions() -> list[ReceptionLine]:
    """Donnees de reception fictives, affichees a titre informatif (3e source de l'appli reelle)."""
    return load_reception_lines()
