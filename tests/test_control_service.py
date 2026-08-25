from src.config import FACTURE_DEMO_PATH
from src.data.demo_loader import load_erp_lines
from src.models.control_models import Decision, Statut
from src.parsing.parser_demo import parse_demo_facture
from src.rules.control_rules import recalculer_prix_unitaire
from src.services.control_service import apply_decision, build_resultat, montant_erp_revalorise


def _resultat_demo():
    invoice_lines, _ = parse_demo_facture(FACTURE_DEMO_PATH)
    return build_resultat(invoice_lines, load_erp_lines())


def test_build_resultat_covers_all_scenario_lines():
    resultat = _resultat_demo()

    assert resultat.nb_lignes == 8
    assert resultat.nb_conformes == 2  # DEMO-BRO-001 et la 1re occurrence de DEMO-EAR-006
    assert resultat.nb_anomalies == 4  # quantite, poids hors tolerance, prix, sans correspondance


def test_statut_global_en_attente_tant_que_les_anomalies_ne_sont_pas_traitees():
    resultat = _resultat_demo()

    assert resultat.statut_global == "En attente de decision"


def test_statut_global_devient_termine_une_fois_toutes_les_decisions_prises():
    resultat = _resultat_demo()

    for ligne in resultat.lignes_anomalies:
        apply_decision(resultat, ligne.reference, Decision.ACCEPTEE)

    assert resultat.statut_global == "Controle termine"


def test_apply_decision_ignore_les_lignes_qui_ne_sont_pas_en_anomalie():
    resultat = _resultat_demo()
    ligne_conforme = next(l for l in resultat.lignes if l.statut == Statut.CONFORME)

    apply_decision(resultat, ligne_conforme.reference, Decision.ACCEPTEE)

    assert ligne_conforme.decision == Decision.EN_ATTENTE


def test_montant_concerne_ne_porte_que_sur_les_lignes_en_anomalie():
    resultat = _resultat_demo()

    montant_attendu = sum(l.montant_facture for l in resultat.lignes if l.statut == Statut.ANOMALIE)
    assert resultat.montant_concerne == montant_attendu
    assert resultat.montant_concerne > 0


def test_reinitialisation_logique_repart_sur_un_scenario_vierge():
    """Reconstruire le resultat (equivalent logique d'une reinitialisation) efface les decisions prises."""
    resultat = _resultat_demo()
    for ligne in resultat.lignes_anomalies:
        apply_decision(resultat, ligne.reference, Decision.REFUSEE)
    assert resultat.statut_global == "Controle termine"

    resultat_reinitialise = _resultat_demo()

    assert all(l.decision == Decision.EN_ATTENTE for l in resultat_reinitialise.lignes_anomalies)
    assert resultat_reinitialise.statut_global == "En attente de decision"


def test_montant_erp_revalorise_agrege_le_recalcul_ligne_a_ligne():
    """Le montant revalorise doit correspondre exactement a la somme des recalculs par ligne
    (poids ERP x cours or + facon ERP), qui est la formule que la fonction est censee agreger."""
    erp_lines = load_erp_lines()

    montant_attendu = round(
        sum(
            recalculer_prix_unitaire(
                poids_unitaire_g=l.poids_attendu_g / l.quantite_commandee,
                caratage_pour_mille=750,
                cours_or_once_usd=2400.0,
                facon_eur=l.facon_attendue_eur,
            )
            * l.quantite_commandee
            for l in erp_lines
        ),
        2,
    )

    revalorise = montant_erp_revalorise(erp_lines, caratage_pour_mille=750, cours_or_once_usd=2400.0)

    assert revalorise == montant_attendu


def test_montant_erp_revalorise_augmente_si_le_cours_or_augmente():
    erp_lines = load_erp_lines()

    montant_bas = montant_erp_revalorise(erp_lines, caratage_pour_mille=750, cours_or_once_usd=2000.0)
    montant_haut = montant_erp_revalorise(erp_lines, caratage_pour_mille=750, cours_or_once_usd=3000.0)

    assert montant_haut > montant_bas
