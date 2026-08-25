"""Parser generique de facture fournisseur (Excel).

La technique employee ici (recherche floue des colonnes par mots-cles, detection
automatique de la ligne d'entete, extraction de metadonnees en tete de fichier,
lecture tolerante des nombres) reprend le principe utilise par les parsers de
l'application interne pour lire des documents fournisseur heterogenes. Ce module
est volontairement generique : il ne contient aucune regle propre a un fournisseur
reel, et lit un format de fichier concu pour la demo (voir data/facture_demo.xlsx).
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import BinaryIO, Iterable, Union

import pandas as pd

from src.config import COMMANDE_DEMO, FOURNISSEUR_DEMO
from src.models.control_models import DocumentMetadata, InvoiceLine

_REQUIRED_COLUMN_TOKENS = ["REFERENCE"], ["DESIGNATION"], ["QUANTITE"], ["POIDS"], ["PRIX"]

_METADATA_LABELS = {
    "numero_facture": ["NUMERO", "FACTURE"],
    "date_facture": ["DATE"],
    "cours_or_once_usd": ["COURS", "OR"],
    "caratage_pour_mille": ["CARATAGE"],
}


def _norm_key(value) -> str:
    text = str(value or "").strip().upper()
    text = re.sub(r"[^A-Z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _to_float(value) -> float | None:
    if pd.isna(value):
        return None
    text = str(value).strip()
    text = re.sub(r"[^\d,.\-]", "", text)
    if not text:
        return None
    if "," in text and "." in text:
        text = text.replace(".", "").replace(",", ".") if text.rfind(",") > text.rfind(".") else text.replace(",", "")
    elif "," in text:
        text = text.replace(".", "").replace(",", ".")
    try:
        return float(text)
    except ValueError:
        return None


def _find_col(columns: Iterable[str], required_tokens: list[str]) -> str | None:
    for column in columns:
        key = _norm_key(column)
        if all(token in key for token in required_tokens):
            return column
    return None


def _extract_metadata(raw: pd.DataFrame) -> dict:
    """Cherche, dans les premieres lignes, des paires libelle / valeur (colonne A / colonne B)."""
    found: dict[str, object] = {}
    header_block = raw.iloc[:15]
    for _, row in header_block.iterrows():
        values = row.tolist()
        if len(values) < 2 or pd.isna(values[0]):
            continue
        label_key = _norm_key(values[0])
        value = values[1] if len(values) > 1 else None
        for field_name, tokens in _METADATA_LABELS.items():
            if field_name in found:
                continue
            if all(token in label_key for token in tokens):
                found[field_name] = value

    numero_facture = str(found.get("numero_facture", "")).strip() or "DEMO-INV-2026-001"
    date_value = found.get("date_facture")
    date_facture = pd.to_datetime(date_value, errors="coerce", dayfirst=True)
    date_facture_str = date_facture.strftime("%Y-%m-%d") if pd.notna(date_facture) else ""
    cours_or = _to_float(found.get("cours_or_once_usd")) or 0.0
    caratage = _to_float(found.get("caratage_pour_mille"))
    caratage_int = int(caratage) if caratage else 750

    return DocumentMetadata(
        numero_facture=numero_facture,
        fournisseur=FOURNISSEUR_DEMO,
        commande=COMMANDE_DEMO,
        date_facture=date_facture_str,
        cours_or_once_usd=cours_or,
        caratage_pour_mille=caratage_int,
    )


def _find_header_row(raw: pd.DataFrame) -> int:
    for index in range(min(30, len(raw))):
        row_key = " ".join(_norm_key(v) for v in raw.iloc[index].tolist() if pd.notna(v))
        if all(any(token in row_key for token in tokens) for tokens in _REQUIRED_COLUMN_TOKENS):
            return index
    raise ValueError(
        "Facture demo : ligne d'entete introuvable (colonnes attendues : Reference, "
        "Designation, Quantite, Poids unitaire, Prix unitaire)."
    )


def parse_demo_facture(file: Union[str, Path, BinaryIO]) -> tuple[list[InvoiceLine], DocumentMetadata]:
    """Lit un fichier facture au format de la demo et retourne ses lignes + ses metadonnees."""
    raw = pd.read_excel(file, header=None, dtype=object)
    metadata = _extract_metadata(raw)

    header_row = _find_header_row(raw)
    columns = raw.iloc[header_row].fillna("").astype(str).tolist()
    table = raw.iloc[header_row + 1 :].copy()
    table.columns = columns
    table = table.dropna(how="all")

    col_reference = _find_col(table.columns, ["REFERENCE"])
    col_designation = _find_col(table.columns, ["DESIGNATION"])
    col_quantite = _find_col(table.columns, ["QUANTITE"])
    col_poids = _find_col(table.columns, ["POIDS"])
    col_prix = _find_col(table.columns, ["PRIX"])

    missing = [
        label
        for label, col in {
            "Reference": col_reference,
            "Designation": col_designation,
            "Quantite": col_quantite,
            "Poids unitaire": col_poids,
            "Prix unitaire": col_prix,
        }.items()
        if col is None
    ]
    if missing:
        raise ValueError(f"Facture demo : colonnes manquantes : {', '.join(missing)}.")

    lines: list[InvoiceLine] = []
    for _, row in table.iterrows():
        reference = str(row[col_reference] or "").strip()
        if not reference:
            continue
        quantite = _to_float(row[col_quantite])
        poids_unitaire = _to_float(row[col_poids])
        prix_unitaire = _to_float(row[col_prix])
        if quantite is None or poids_unitaire is None or prix_unitaire is None:
            continue
        lines.append(
            InvoiceLine(
                facture=metadata.numero_facture,
                commande=metadata.commande,
                reference=reference,
                libelle=str(row[col_designation] or "").strip(),
                fournisseur=metadata.fournisseur,
                quantite=int(quantite),
                poids_g=round(poids_unitaire * quantite, 4),
                prix_unitaire=float(prix_unitaire),
            )
        )

    return lines, metadata
