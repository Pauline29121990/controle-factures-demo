from src.matching.matcher import match_invoice_to_erp, verify_recalcul
from src.models.control_models import ErpOrderLine, InvoiceLine, Statut


def _invoice_line(reference: str, quantite: int, poids_g: float, prix_unitaire: float) -> InvoiceLine:
    return InvoiceLine(
        facture="TEST-INV-001",
        commande="TEST-CMD-001",
        reference=reference,
        libelle=f"Article {reference}",
        fournisseur="Fournisseur Test",
        quantite=quantite,
        poids_g=poids_g,
        prix_unitaire=prix_unitaire,
    )


def _erp_line(
    reference: str,
    quantite: int,
    poids_g: float,
    prix_unitaire: float,
    facon_attendue_eur: float = 0.0,
) -> ErpOrderLine:
    return ErpOrderLine(
        commande="TEST-CMD-001",
        reference=reference,
        libelle=f"Article {reference}",
        fournisseur="Fournisseur Test",
        quantite_commandee=quantite,
        poids_attendu_g=poids_g,
        prix_unitaire_attendu=prix_unitaire,
        facon_attendue_eur=facon_attendue_eur,
    )


def test_ligne_conforme():
    invoice = [_invoice_line("REF-1", 10, 100.0, 20.0)]
    erp = [_erp_line("REF-1", 10, 100.0, 20.0)]

    lignes = match_invoice_to_erp(invoice, erp)

    assert len(lignes) == 1
    assert lignes[0].statut == Statut.CONFORME


def test_ecart_de_quantite():
    invoice = [_invoice_line("REF-1", 5, 120.0, 20.0)]
    erp = [_erp_line("REF-1", 6, 144.0, 20.0)]  # meme poids/prix a la piece (24 g, 20 EUR)

    lignes = match_invoice_to_erp(invoice, erp)

    assert lignes[0].statut == Statut.ANOMALIE
    assert "quantite" in lignes[0].commentaire.lower()


def test_ecart_de_poids_dans_la_tolerance():
    # 12.05 g/piece facture vs 11.75 g/piece ERP => ~2.6 %, sous le seuil de 5 %.
    invoice = [_invoice_line("REF-1", 8, 96.4, 27.5)]
    erp = [_erp_line("REF-1", 8, 94.0, 27.5)]

    lignes = match_invoice_to_erp(invoice, erp)

    assert lignes[0].statut == Statut.A_VERIFIER


def test_ecart_de_poids_hors_tolerance():
    # 5.1 g/piece facture vs 4.5 g/piece ERP => ~13.3 %, au-dessus du seuil de 5 %.
    invoice = [_invoice_line("REF-1", 12, 61.2, 19.9)]
    erp = [_erp_line("REF-1", 12, 54.0, 19.9)]

    lignes = match_invoice_to_erp(invoice, erp)

    assert lignes[0].statut == Statut.ANOMALIE
    assert "poids" in lignes[0].commentaire.lower()


def test_ecart_de_prix():
    invoice = [_invoice_line("REF-1", 6, 132.0, 52.0)]
    erp = [_erp_line("REF-1", 6, 132.0, 48.0)]  # ~8.3 %, au-dessus du seuil de 3 %.

    lignes = match_invoice_to_erp(invoice, erp)

    assert lignes[0].statut == Statut.ANOMALIE
    assert "prix" in lignes[0].commentaire.lower()


def test_ligne_sans_correspondance_erp():
    invoice = [_invoice_line("REF-INTROUVABLE", 3, 18.0, 22.0)]
    erp: list[ErpOrderLine] = []

    lignes = match_invoice_to_erp(invoice, erp)

    assert lignes[0].statut == Statut.ANOMALIE
    assert lignes[0].quantite_erp is None
    assert "erp" in lignes[0].commentaire.lower()


def test_doublon_detecte_sur_deuxieme_occurrence():
    invoice = [
        _invoice_line("REF-1", 4, 40.0, 15.0),
        _invoice_line("REF-1", 4, 40.0, 15.0),
    ]
    erp = [_erp_line("REF-1", 4, 40.0, 15.0)]

    lignes = match_invoice_to_erp(invoice, erp)

    assert len(lignes) == 2
    assert lignes[0].statut == Statut.CONFORME
    assert lignes[1].statut == Statut.INFORMATION
    assert lignes[1].doublon is True


def test_verify_recalcul_conforme_quand_prix_declare_egale_le_recalcul():
    # 3 g/piece a 750/1000, cours or 2400 $/once, facon 8 EUR => prix theorique ~167.72 EUR.
    invoice = [_invoice_line("REF-1", 10, 30.0, 167.72)]
    erp = [_erp_line("REF-1", 10, 30.0, 167.72, facon_attendue_eur=8.0)]

    lignes = verify_recalcul(invoice, erp, caratage_pour_mille=750, cours_or_once_usd=2400.0)

    assert len(lignes) == 1
    assert lignes[0].statut == Statut.CONFORME


def test_verify_recalcul_anomalie_quand_prix_declare_diverge():
    invoice = [_invoice_line("REF-1", 10, 30.0, 200.0)]  # tres au-dessus du prix theorique
    erp = [_erp_line("REF-1", 10, 30.0, 167.72, facon_attendue_eur=8.0)]

    lignes = verify_recalcul(invoice, erp, caratage_pour_mille=750, cours_or_once_usd=2400.0)

    assert lignes[0].statut == Statut.ANOMALIE


def test_verify_recalcul_ignore_les_references_sans_facon_erp():
    invoice = [_invoice_line("REF-INTROUVABLE", 3, 12.0, 221.97)]
    erp: list[ErpOrderLine] = []

    lignes = verify_recalcul(invoice, erp, caratage_pour_mille=750, cours_or_once_usd=2400.0)

    assert lignes == []
