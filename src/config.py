"""Configuration centrale de la demonstration : chemins, seuils metier, textes partages."""
from __future__ import annotations

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

FACTURE_DEMO_PATH = DATA_DIR / "facture_demo.xlsx"
FACTURE_DEMO2_PATH = DATA_DIR / "facture_demo2.xlsx"
ERP_ORDERS_DEMO_PATH = DATA_DIR / "erp_orders_demo.csv"
RECEPTIONS_DEMO_PATH = DATA_DIR / "receptions_demo.csv"

# Seuils de tolerance metier utilises par la demonstration.
# Valeurs fictives choisies pour illustrer le fonctionnement du controle :
# elles ne reproduisent aucune regle commerciale reelle.
TOLERANCE_POIDS_PCT = 5.0
TOLERANCE_PRIX_PCT = 3.0
TOLERANCE_RECALCUL_PCT = 1.0

# Constantes utilisees pour recalculer la valeur matiere (poids x cours or x caratage).
# OUNCE_TO_GRAMS est une constante physique (once troy), le reste est fictif.
OUNCE_TO_GRAMS = 31.1034768
FX_USD_EUR = 0.92
CARATAGE_OPTIONS = [375, 750, 916]

APP_TITLE = "Demo - Controle factures fournisseurs"
FOURNISSEUR_DEMO = "Fournisseur A"
COMMANDE_DEMO = "DEMO-CMD-2026-001"

DISCLAIMER = (
    "Toutes les donnees de cette demonstration sont fictives : fournisseur, references, "
    "quantites, poids, prix et cours de l'or. Les seuils de tolerance affiches sont eux aussi "
    "des valeurs d'exemple, choisies a des fins pedagogiques."
)
