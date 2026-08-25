# Démo — Contrôle des factures fournisseurs

Version publique, allégée et **entièrement fictive** d'une application interne de contrôle
de factures fournisseurs, développée à l'origine pour une entreprise de bijouterie qui achète
des produits finis en or auprès de plusieurs fournisseurs.

Le visuel (cartes KPI, tableaux colorés) et la structure de l'écran de contrôle sont repris
de l'application interne ; le parseur, le moteur de calcul et les données sont réécrits pour
la démo, avec un fournisseur et des règles entièrement fictifs.

> Toutes les données de cette démo (fournisseur, références, quantités, poids, prix, cours de
> l'or, seuils de tolérance) sont synthétiques et créées de zéro à des fins pédagogiques.
> Aucune donnée réelle n'a été utilisée ni anonymisée pour construire ce scénario.

## 1. Le problème métier

Avant paiement, une facture fournisseur doit être vérifiée par rapport à ce qui a été commandé :
mêmes quantités, mêmes poids, mêmes prix — et, pour des pièces en or, un prix cohérent avec le
cours du métal au moment de la facturation. Fait manuellement, ce contrôle est lent et source
d'erreurs, d'autant plus avec de nombreux fournisseurs, chacun avec son propre format de
document.

## 2. La solution proposée

Une application Streamlit qui importe une facture fournisseur (fichier Excel), en extrait les
lignes et l'en-tête (n° facture, date, cours or, caratage), recalcule un prix théorique par
ligne (poids × cours de l'or + façon), puis rapproche chaque ligne avec la commande ERP
correspondante pour qualifier les écarts et permettre une décision.

*(Capture d'écran à ajouter ici une fois l'application déployée.)*

## 3. Parcours de démonstration

1. **Présentation** — contexte métier, puis clic sur *Importer une facture*.
2. **Import & contrôle** — un formulaire (fournisseur, commande, date) et un choix explicite de
   document : *fichier d'exemple* (sélectionné par défaut, fourni avec la démo) ou *import d'un
   fichier Excel*. Le clic sur *Lancer le contrôle* ouvre directement la page Résultats.
3. **Résultats** — tout le contrôle en un seul endroit : indicateurs clés, ce que dit le
   document → ce que l'application recalcule (auto-contrôle du prix) → ce qu'il y a dans
   l'ERP → comparaison avec l'ERP → récap ligne à ligne → récap des anomalies → décision
   (accepter / refuser chaque anomalie).
4. **Architecture** — organisation du code, flux de données, stratégie de tests, technologies.

Un bouton **↺ Nouvelle facture** (page Résultats) permet de revenir au formulaire d'import et
de rejouer le contrôle, sans recharger l'application.

Aucun import n'est obligatoire : le fichier d'exemple (`data/facture_demo.xlsx`) est
sélectionné par défaut dans le formulaire.

## 4. Scénario de démonstration

Une facture fictive de 8 lignes, émise par **Fournisseur Démo A**, illustre les cas les plus
fréquents rencontrés en conditions réelles :

| Référence | Cas illustré |
|---|---|
| `DEMO-BRO-001` | Ligne totalement conforme |
| `DEMO-COL-002` | Écart de quantité |
| `DEMO-BRA-003` | Écart de poids **dans** la tolérance (à vérifier) |
| `DEMO-RIN-004` | Écart de poids **hors** tolérance (anomalie) |
| `DEMO-CHA-005` | Prix déclaré incohérent — à la fois avec le recalcul interne et avec l'ERP |
| `DEMO-EAR-006` | Ligne conforme, puis doublon détecté sur la 2e occurrence |
| `DEMO-PEN-007` | Ligne sans correspondance ERP |

Tu peux modifier `data/facture_demo.xlsx` (fournisseur, quantités, poids, prix, cours or) pour
rejouer le contrôle avec d'autres données fictives, sans toucher au code.

Les seuils et données utilisés dans cette démonstration sont fictifs et ont uniquement une
vocation pédagogique.

## 5. Architecture

```text
demo_recruteur/
├── app.py                  # Point d'entree : config, session_state, navigation
├── pages/                  # Ecrans (presentation, import & controle, resultats, architecture)
├── data/                   # Fixtures : facture Excel + ERP/receptions CSV, synthetiques
├── src/
│   ├── config.py        # Chemins, seuils de tolerance et constantes (fictifs)
│   ├── parsing/         # Parseur Excel generique (entete + tableau)
│   ├── models/          # Structures de donnees (dataclasses, Enum)
│   ├── data/            # Chargement des fixtures ERP et receptions
│   ├── matching/        # Rapprochement facture <-> ERP, auto-controle prix
│   ├── rules/           # Seuils de tolerance et formule matiere / facon
│   ├── services/        # Orchestration + gestion de st.session_state
│   └── ui/              # style_kit.py (repris de l'appli reelle) + composants demo
└── tests/               # Tests unitaires (pytest)
```

`parsing`, `models`, `matching` et `rules` ne dépendent pas de Streamlit : ce sont des fonctions
et structures Python pures, testables indépendamment de l'interface.

### Flux de données

```mermaid
flowchart LR
    A[Fichier Excel importe] --> B[Parsing : en-tete + lignes]
    B --> C[Auto-controle prix]
    C --> D[Rapprochement ERP]
    D --> E[Resultats]
    E --> F[Decision utilisateur]
```

## 6. Technologies utilisées

Python · Streamlit · Pandas · OpenPyXL · pytest

Aucune base de données, aucune API externe, aucun secret : la démo fonctionne entièrement en
mémoire à partir d'un fichier Excel importé (ou du fichier d'exemple embarqué) et de fixtures
CSV.

## 7. Installation

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
```

## 8. Lancement

```bash
streamlit run app.py
```

## 9. Tests

```bash
pip install -r requirements-dev.txt
pytest
```

35 tests couvrent le parsing du fichier de démo, tous les cas de rapprochement ERP (conforme,
écarts de quantité / poids / prix, poids dans et hors tolérance, ligne sans correspondance,
doublon), l'auto-contrôle du prix (recalcul matière + façon), ainsi que le calcul du statut
global et la logique de réinitialisation.

## 10. Limites de cette démonstration

- Un seul format de fichier (Excel), un seul fournisseur fictif — l'application interne gère
  plusieurs dizaines de formats et de fournisseurs (Excel, PDF), chacun avec ses propres règles.
- Le cours de l'or et le caratage sont extraits du document importé, sans possibilité de les
  corriger manuellement dans le formulaire (possible dans l'application interne).
- Les décisions ne sont pas persistées : elles vivent le temps de la session
  (`st.session_state`), sans base de données ni fichier écrit sur le serveur.
- Les règles et seuils de tolérance sont volontairement simplifiés par rapport à
  l'application interne (seuils uniques, pas de règle par fournisseur).

## 11. Évolutions possibles

- Ajouter un second fournisseur fictif, avec un format de fichier différent.
- Ajouter un export du résultat du contrôle (Excel ou PDF).
- Permettre la correction manuelle du cours de l'or et du caratage dans le formulaire.
