from src.models.control_models import Statut
from src.rules.control_rules import (
    cours_or_gramme_eur,
    determine_statut,
    determine_statut_recalcul,
    evaluate_ecart_pct,
    recalculer_prix_unitaire,
)


def test_evaluate_ecart_pct_zero_reference_is_safe():
    assert evaluate_ecart_pct(10.0, 0.0) == 0.0


def test_evaluate_ecart_pct_positive_and_negative():
    assert evaluate_ecart_pct(110.0, 100.0) == 10.0
    assert evaluate_ecart_pct(90.0, 100.0) == -10.0


def test_determine_statut_conforme_when_no_ecart():
    statut, commentaire = determine_statut(ecart_quantite=0, ecart_poids_pct=0.0, ecart_prix_pct=0.0)
    assert statut == Statut.CONFORME
    assert "conforme" in commentaire.lower()


def test_determine_statut_a_verifier_when_poids_within_tolerance():
    statut, _ = determine_statut(ecart_quantite=0, ecart_poids_pct=2.5, ecart_prix_pct=0.0)
    assert statut == Statut.A_VERIFIER


def test_determine_statut_anomalie_when_poids_out_of_tolerance():
    statut, commentaire = determine_statut(ecart_quantite=0, ecart_poids_pct=13.3, ecart_prix_pct=0.0)
    assert statut == Statut.ANOMALIE
    assert "poids" in commentaire.lower()


def test_determine_statut_anomalie_when_quantite_differs():
    statut, commentaire = determine_statut(ecart_quantite=-1, ecart_poids_pct=0.0, ecart_prix_pct=0.0)
    assert statut == Statut.ANOMALIE
    assert "quantite" in commentaire.lower()


def test_determine_statut_anomalie_when_prix_out_of_tolerance():
    statut, commentaire = determine_statut(ecart_quantite=0, ecart_poids_pct=0.0, ecart_prix_pct=8.3)
    assert statut == Statut.ANOMALIE
    assert "prix" in commentaire.lower()


def test_cours_or_gramme_eur_scales_with_caratage():
    prix_pur = cours_or_gramme_eur(cours_or_once_usd=2400.0, caratage_pour_mille=1000)
    prix_750 = cours_or_gramme_eur(cours_or_once_usd=2400.0, caratage_pour_mille=750)

    assert prix_pur > 0
    assert abs(prix_750 - prix_pur * 0.75) < 1e-9


def test_recalculer_prix_unitaire_ajoute_la_facon_a_la_valeur_matiere():
    prix_sans_facon = recalculer_prix_unitaire(
        poids_unitaire_g=3.0, caratage_pour_mille=750, cours_or_once_usd=2400.0, facon_eur=0.0
    )
    prix_avec_facon = recalculer_prix_unitaire(
        poids_unitaire_g=3.0, caratage_pour_mille=750, cours_or_once_usd=2400.0, facon_eur=8.0
    )

    assert round(prix_avec_facon - prix_sans_facon, 2) == 8.0


def test_determine_statut_recalcul_conforme_sous_le_seuil():
    statut, _ = determine_statut_recalcul(ecart_pct=0.5)
    assert statut == Statut.CONFORME


def test_determine_statut_recalcul_anomalie_au_dessus_du_seuil():
    statut, commentaire = determine_statut_recalcul(ecart_pct=10.0)
    assert statut == Statut.ANOMALIE
    assert "recalcule" in commentaire.lower()
