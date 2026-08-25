from src.config import FACTURE_DEMO_PATH
from src.models.control_models import DocumentMetadata, InvoiceLine
from src.parsing.parser_demo import parse_demo_facture


def test_parse_demo_facture_returns_metadata_and_lines():
    lines, metadata = parse_demo_facture(FACTURE_DEMO_PATH)

    assert isinstance(metadata, DocumentMetadata)
    assert metadata.fournisseur == "Fournisseur Demo A"
    assert metadata.cours_or_once_usd > 0
    assert metadata.caratage_pour_mille == 750

    assert len(lines) == 8
    assert all(isinstance(line, InvoiceLine) for line in lines)


def test_parse_demo_facture_computes_total_weight_from_unit_weight():
    lines, _ = parse_demo_facture(FACTURE_DEMO_PATH)

    first = next(line for line in lines if line.reference == "DEMO-BRO-001")
    assert first.quantite == 10
    assert first.poids_g == 30.0  # 3.00 g/piece x 10


def test_parse_demo_facture_has_no_real_supplier_name():
    lines, metadata = parse_demo_facture(FACTURE_DEMO_PATH)

    assert metadata.fournisseur == "Fournisseur Demo A"
    assert all(line.fournisseur == "Fournisseur Demo A" for line in lines)
