"""Regles et seuils de tolerance appliques lors du controle.

Toutes les valeurs de ce module sont fictives : elles servent a illustrer le
fonctionnement d'un controle facture / ERP, pas a reproduire une regle commerciale reelle.
"""
from __future__ import annotations

from src.config import (
    FX_USD_EUR,
    OUNCE_TO_GRAMS,
    TOLERANCE_POIDS_PCT,
    TOLERANCE_PRIX_PCT,
    TOLERANCE_RECALCUL_PCT,
)
from src.models.control_models import Statut


def evaluate_ecart_pct(valeur_facture: float, valeur_reference: float) -> float:
    """Ecart relatif en %, positif si la valeur facturee depasse la valeur ERP de reference."""
    if not valeur_reference:
        return 0.0
    return (valeur_facture - valeur_reference) / valeur_reference * 100


def determine_statut(
    *,
    ecart_quantite: int,
    ecart_poids_pct: float,
    ecart_prix_pct: float,
) -> tuple[Statut, str]:
    """Combine les ecarts de quantite, poids et prix en un statut unique et son explication.

    Priorite : un ecart de quantite ou un ecart hors tolerance (poids/prix) donne une anomalie.
    Un ecart de poids non nul mais dans la tolerance donne "a verifier". Sinon, la ligne est
    conforme.
    """
    motifs: list[str] = []

    if ecart_quantite != 0:
        signe = "+" if ecart_quantite > 0 else ""
        unite = "piece" if abs(ecart_quantite) <= 1 else "pieces"
        motifs.append(f"ecart de quantite ({signe}{ecart_quantite} {unite})")

    poids_hors_tolerance = abs(ecart_poids_pct) > TOLERANCE_POIDS_PCT
    if poids_hors_tolerance:
        motifs.append(
            f"ecart de poids hors tolerance ({ecart_poids_pct:+.1f} %, seuil +/-{TOLERANCE_POIDS_PCT:.0f} %)"
        )

    prix_hors_tolerance = abs(ecart_prix_pct) > TOLERANCE_PRIX_PCT
    if prix_hors_tolerance:
        motifs.append(
            f"ecart de prix hors tolerance ({ecart_prix_pct:+.1f} %, seuil +/-{TOLERANCE_PRIX_PCT:.0f} %)"
        )

    if motifs:
        return Statut.ANOMALIE, "Anomalie : " + ", ".join(motifs) + "."

    if abs(ecart_poids_pct) > 0:
        return (
            Statut.A_VERIFIER,
            f"Ecart de poids de {ecart_poids_pct:+.1f} %, dans la tolerance "
            f"(+/-{TOLERANCE_POIDS_PCT:.0f} %) mais a verifier.",
        )

    return Statut.CONFORME, "Ligne conforme : quantite, poids et prix identiques a la commande."


def cours_or_gramme_eur(cours_or_once_usd: float, caratage_pour_mille: int) -> float:
    """Valeur d'1 gramme d'or au caratage donne, en euros, a partir du cours once (USD).

    Conversion : once USD -> once EUR (change fictif FX_USD_EUR) -> gramme d'or pur
    (constante physique OUNCE_TO_GRAMS) -> gramme au caratage de la piece (/1000).
    """
    cours_or_once_eur = cours_or_once_usd * FX_USD_EUR
    cours_or_gramme_pur = cours_or_once_eur / OUNCE_TO_GRAMS
    return cours_or_gramme_pur * (caratage_pour_mille / 1000)


def recalculer_prix_unitaire(
    poids_unitaire_g: float,
    caratage_pour_mille: int,
    cours_or_once_usd: float,
    facon_eur: float,
) -> float:
    """Prix unitaire theorique = valeur matiere (poids x cours or au caratage) + facon."""
    valeur_matiere = poids_unitaire_g * cours_or_gramme_eur(cours_or_once_usd, caratage_pour_mille)
    return round(valeur_matiere + facon_eur, 2)


def determine_statut_recalcul(ecart_pct: float) -> tuple[Statut, str]:
    """Qualifie l'ecart entre le prix declare par le fournisseur et le prix recalcule par l'appli."""
    if abs(ecart_pct) > TOLERANCE_RECALCUL_PCT:
        return (
            Statut.ANOMALIE,
            f"Le prix declare s'ecarte de {ecart_pct:+.1f} % du prix recalcule "
            f"(poids x cours or + facon), au-dessus du seuil de +/-{TOLERANCE_RECALCUL_PCT:.0f} %.",
        )
    return Statut.CONFORME, "Le prix declare correspond au prix recalcule par l'application."
