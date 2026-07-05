# Système de Gestion de Concours et Résultats Officiels

Application Django permettant l'organisation complète d'un concours national :
inscription en ligne, gestion des candidats, saisie des notes, calcul automatique
des moyennes, classement national, publication sécurisée des résultats et
génération d'attestations PDF.

## Installation

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo   # crée le concours, les épreuves et 15 candidats de démo
python manage.py runserver
```

Ouvrir http://127.0.0.1:8000/

## Comptes de démonstration

| Rôle          | Utilisateur              | Mot de passe    |
|---------------|---------------------------|-----------------|
| Administrateur| `sokhna`                  | `Cat2026*`      |
| Candidat démo | `candidat01` … `candidat15` | `Candidat2026*` |

L'administration Django native reste disponible sur `/django-admin/`.

## Fonctionnalités

- **Inscription en ligne** : `/inscription/<id_concours>/`
- **Gestion des candidats** : `/administration/candidats/` (recherche, filtres par région/concours)
- **Saisie des notes** : `/administration/candidats/<id>/notes/`
- **Calcul automatique des moyennes** : moyenne pondérée par les coefficients d'épreuves
- **Classement national** : `/administration/concours/<id>/classement/`
- **Publication sécurisée** : les résultats ne sont visibles qu'après publication,
  via `/resultats/verifier/` (matricule + date de naissance)
- **Attestations PDF** : générées avec ReportLab, téléchargeables par le candidat
  admis ou par l'administrateur

## Structure

- `concours/models.py` — Concours, Épreuve, Candidat, Note, Résultat
- `concours/views.py` — logique métier (inscription, notes, classement, publication)
- `concours/pdf_utils.py` — génération de l'attestation PDF
- `static/concours/css/style.css` — design glassmorphism (palette émeraude/teal)
- `templates/` — gabarit de base et pages
