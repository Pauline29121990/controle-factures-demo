"""Chargement des fixtures synthetiques (ERP et receptions). Aucune dependance a un systeme externe.

La facture fournisseur, elle, est lue par `src.parsing.parser_demo` (import de fichier),
pas par ce module.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.config import ERP_ORDERS_DEMO_PATH, RECEPTIONS_DEMO_PATH
from src.models.control_models import ErpOrderLine, ReceptionLine


def load_erp_lines(path: Path = ERP_ORDERS_DEMO_PATH) -> list[ErpOrderLine]:
    """Charge les lignes de commande ERP de demonstration."""
    df = pd.read_csv(path)
    return [
        ErpOrderLine(
            commande=str(row.commande),
            reference=str(row.reference),
            libelle=str(row.libelle),
            fournisseur=str(row.fournisseur),
            quantite_commandee=int(row.quantite_commandee),
            poids_attendu_g=float(row.poids_attendu_g),
            prix_unitaire_attendu=float(row.prix_unitaire_attendu),
            facon_attendue_eur=float(row.facon_attendue_eur),
        )
        for row in df.itertuples(index=False)
    ]


def load_reception_lines(path: Path = RECEPTIONS_DEMO_PATH) -> list[ReceptionLine]:
    """Charge les lignes de bon de reception de demonstration."""
    df = pd.read_csv(path)
    return [
        ReceptionLine(
            commande=str(row.commande),
            reference=str(row.reference),
            quantite_recue=int(row.quantite_recue),
            poids_recu_g=float(row.poids_recu_g),
            date_reception=str(row.date_reception),
        )
        for row in df.itertuples(index=False)
    ]
