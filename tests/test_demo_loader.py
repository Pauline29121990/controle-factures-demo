from src.data.demo_loader import load_erp_lines, load_reception_lines
from src.models.control_models import ErpOrderLine, ReceptionLine


def test_load_erp_lines_returns_expected_count_and_type():
    lignes = load_erp_lines()

    assert len(lignes) == 6
    assert all(isinstance(ligne, ErpOrderLine) for ligne in lignes)


def test_load_reception_lines_returns_expected_count_and_type():
    lignes = load_reception_lines()

    assert len(lignes) == 6
    assert all(isinstance(ligne, ReceptionLine) for ligne in lignes)


def test_erp_lines_have_no_real_supplier_name():
    lignes = load_erp_lines()

    fournisseurs = {ligne.fournisseur for ligne in lignes}
    assert fournisseurs == {"Fournisseur Demo A"}
