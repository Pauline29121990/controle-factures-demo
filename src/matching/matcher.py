"""Rapprochement des lignes de la facture fournisseur avec les lignes ERP correspondantes."""
from __future__ import annotations

from src.models.control_models import ErpOrderLine, InvoiceLine, LigneControle, LigneRecalcul, Statut
from src.rules.control_rules import (
    cours_or_gramme_eur,
    determine_statut,
    determine_statut_recalcul,
    evaluate_ecart_pct,
    recalculer_prix_unitaire,
)


def match_invoice_to_erp(
    invoice_lines: list[InvoiceLine],
    erp_lines: list[ErpOrderLine],
) -> list[LigneControle]:
    """Associe chaque ligne facture a sa ligne ERP (meme reference article) et qualifie l'ecart.

    Une reference deja rapprochee plus haut dans la facture est signalee comme doublon plutot
    que rapprochee une seconde fois. Une reference absente de l'ERP devient une anomalie
    "ligne ERP absente".
    """
    erp_by_reference = {line.reference: line for line in erp_lines}
    references_vues: set[str] = set()
    lignes: list[LigneControle] = []

    for invoice_line in invoice_lines:
        if invoice_line.reference in references_vues:
            lignes.append(_ligne_doublon(invoice_line))
            continue
        references_vues.add(invoice_line.reference)

        erp_line = erp_by_reference.get(invoice_line.reference)
        if erp_line is None:
            lignes.append(_ligne_sans_correspondance(invoice_line))
            continue

        lignes.append(_comparer(invoice_line, erp_line))

    return lignes


def verify_recalcul(
    invoice_lines: list[InvoiceLine],
    erp_lines: list[ErpOrderLine],
    caratage_pour_mille: int,
    cours_or_once_usd: float,
) -> list[LigneRecalcul]:
    """Auto-controle du document : compare le prix declare au prix recalcule (poids x or + facon).

    La facon (main d'oeuvre) est une valeur negociee, connue de l'ERP : une reference absente
    de l'ERP ne peut donc pas etre recalculee et n'apparait pas dans le resultat.
    """
    erp_by_reference = {line.reference: line for line in erp_lines}
    references_vues: set[str] = set()
    lignes: list[LigneRecalcul] = []

    for invoice_line in invoice_lines:
        if invoice_line.reference in references_vues:
            continue
        references_vues.add(invoice_line.reference)

        erp_line = erp_by_reference.get(invoice_line.reference)
        if erp_line is None:
            continue

        poids_unitaire = invoice_line.poids_g / invoice_line.quantite
        valeur_matiere = round(
            poids_unitaire * cours_or_gramme_eur(cours_or_once_usd, caratage_pour_mille), 2
        )
        prix_recalcule = recalculer_prix_unitaire(
            poids_unitaire_g=poids_unitaire,
            caratage_pour_mille=caratage_pour_mille,
            cours_or_once_usd=cours_or_once_usd,
            facon_eur=erp_line.facon_attendue_eur,
        )
        ecart_pct = evaluate_ecart_pct(invoice_line.prix_unitaire, prix_recalcule)
        statut, commentaire = determine_statut_recalcul(ecart_pct)

        lignes.append(
            LigneRecalcul(
                reference=invoice_line.reference,
                poids_unitaire_g=poids_unitaire,
                valeur_matiere_eur=valeur_matiere,
                facon_eur=erp_line.facon_attendue_eur,
                prix_declare=invoice_line.prix_unitaire,
                prix_recalcule=prix_recalcule,
                ecart_pct=ecart_pct,
                statut=statut,
                commentaire=commentaire,
            )
        )

    return lignes


def _comparer(invoice_line: InvoiceLine, erp_line: ErpOrderLine) -> LigneControle:
    ecart_quantite = invoice_line.quantite - erp_line.quantite_commandee

    # Le poids est compare a la piece : un ecart de quantite ne doit pas, a lui seul,
    # faire apparaitre un faux ecart de poids sur le total facture.
    poids_unitaire_facture = invoice_line.poids_g / invoice_line.quantite
    poids_unitaire_erp = erp_line.poids_attendu_g / erp_line.quantite_commandee
    ecart_poids_pct = evaluate_ecart_pct(poids_unitaire_facture, poids_unitaire_erp)

    ecart_prix_pct = evaluate_ecart_pct(invoice_line.prix_unitaire, erp_line.prix_unitaire_attendu)

    statut, commentaire = determine_statut(
        ecart_quantite=ecart_quantite,
        ecart_poids_pct=ecart_poids_pct,
        ecart_prix_pct=ecart_prix_pct,
    )

    return LigneControle(
        reference=invoice_line.reference,
        libelle=invoice_line.libelle,
        quantite_facturee=invoice_line.quantite,
        quantite_erp=erp_line.quantite_commandee,
        poids_facture_g=invoice_line.poids_g,
        poids_erp_g=erp_line.poids_attendu_g,
        prix_facture=invoice_line.prix_unitaire,
        prix_erp=erp_line.prix_unitaire_attendu,
        ecart_poids_pct=ecart_poids_pct,
        ecart_prix_pct=ecart_prix_pct,
        statut=statut,
        commentaire=commentaire,
    )


def _ligne_sans_correspondance(invoice_line: InvoiceLine) -> LigneControle:
    return LigneControle(
        reference=invoice_line.reference,
        libelle=invoice_line.libelle,
        quantite_facturee=invoice_line.quantite,
        quantite_erp=None,
        poids_facture_g=invoice_line.poids_g,
        poids_erp_g=None,
        prix_facture=invoice_line.prix_unitaire,
        prix_erp=None,
        ecart_poids_pct=None,
        ecart_prix_pct=None,
        statut=Statut.ANOMALIE,
        commentaire="Aucune ligne ERP correspondante : commande introuvable pour cette reference.",
    )


def _ligne_doublon(invoice_line: InvoiceLine) -> LigneControle:
    return LigneControle(
        reference=invoice_line.reference,
        libelle=invoice_line.libelle,
        quantite_facturee=invoice_line.quantite,
        quantite_erp=None,
        poids_facture_g=invoice_line.poids_g,
        poids_erp_g=None,
        prix_facture=invoice_line.prix_unitaire,
        prix_erp=None,
        ecart_poids_pct=None,
        ecart_prix_pct=None,
        statut=Statut.INFORMATION,
        commentaire="Reference deja presente sur la facture : doublon detecte, non rapproche une 2e fois.",
        doublon=True,
    )
