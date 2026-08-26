"""Structures de donnees du moteur de controle. Independant de Streamlit et de toute I/O."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class Statut(str, Enum):
    """Qualification d'une ligne apres rapprochement facture / ERP."""

    CONFORME = "Conforme"
    A_VERIFIER = "A verifier"
    ANOMALIE = "Anomalie"
    INFORMATION = "Information"


class Decision(str, Enum):
    """Decision prise par l'utilisateur sur une ligne en anomalie."""

    EN_ATTENTE = "En attente"
    ACCEPTEE = "Acceptee"
    REFUSEE = "Refusee"


@dataclass(frozen=True)
class DocumentMetadata:
    """En-tete extrait automatiquement du document fournisseur (numero, date, cours or...)."""

    numero_facture: str
    fournisseur: str
    commande: str
    date_facture: str
    cours_or_once_usd: float
    caratage_pour_mille: int


@dataclass(frozen=True)
class InvoiceLine:
    """Une ligne telle qu'elle apparait sur la facture ou la proforma du fournisseur."""

    facture: str
    commande: str
    reference: str
    libelle: str
    fournisseur: str
    quantite: int
    poids_g: float
    prix_unitaire: float


@dataclass(frozen=True)
class ErpOrderLine:
    """Une ligne de commande telle qu'enregistree dans l'ERP (quantite et prix negocies)."""

    commande: str
    reference: str
    libelle: str
    fournisseur: str
    quantite_commandee: int
    poids_attendu_g: float
    prix_unitaire_attendu: float
    facon_attendue_eur: float


@dataclass
class LigneRecalcul:
    """Auto-controle du document : prix declare compare au prix recalcule (poids x cours or + facon)."""

    reference: str
    poids_unitaire_g: float
    valeur_matiere_eur: float
    facon_eur: float
    prix_declare: float
    prix_recalcule: float
    ecart_pct: float
    statut: Statut
    commentaire: str


@dataclass(frozen=True)
class ReceptionLine:
    """Une ligne de bon de reception (ce qui a ete physiquement recu en entrepot)."""

    commande: str
    reference: str
    quantite_recue: int
    poids_recu_g: float
    date_reception: str


@dataclass
class LigneControle:
    """Resultat du rapprochement d'une ligne facture avec sa ligne ERP."""

    reference: str
    libelle: str
    quantite_facturee: int
    quantite_erp: int | None
    poids_facture_g: float
    poids_erp_g: float | None
    prix_facture: float
    prix_erp: float | None
    ecart_poids_pct: float | None
    ecart_prix_pct: float | None
    statut: Statut
    commentaire: str
    doublon: bool = False
    decision: Decision = Decision.EN_ATTENTE

    @property
    def montant_facture(self) -> float:
        return self.quantite_facturee * self.prix_facture


@dataclass
class ResultatControle:
    """Resultat complet du controle d'une facture : l'ensemble de ses lignes rapprochees."""

    lignes: list[LigneControle] = field(default_factory=list)


    @property
    def lignes_anomalies(self) -> list[LigneControle]:
        return [ligne for ligne in self.lignes if ligne.statut == Statut.ANOMALIE]

    @property
    def montant_ecart(self) -> float:
        """Ecart entre le montant facture total et le montant ERP total, sur les lignes rapprochees."""
        montant_facture_total = sum(ligne.montant_facture for ligne in self.lignes)
        montant_erp_total = sum(
            ligne.quantite_erp * ligne.prix_erp
            for ligne in self.lignes
            if ligne.quantite_erp is not None and ligne.prix_erp is not None
        )
        return montant_facture_total - montant_erp_total

    @property
    def statut_global(self) -> str:
        anomalies = self.lignes_anomalies
        if not anomalies:
            return "Conforme"
        if all(ligne.decision != Decision.EN_ATTENTE for ligne in anomalies):
            return "Controle termine"
        return "En attente de decision"
