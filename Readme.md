# Projet E-commerce

Bienvenue dans le projet3 **E-commerce**, une application web développée dans le cadre du cours de Méthodes de Tests & Validation de Logiciels, avec Django pour gérer une boutique en ligne. Ce projet permet aux utilisateurs de parcourir des produits, de s'inscrire en tant que vendeur, de gérer un panier, et de passer des commandes.

---

## Fonctionnalités principales

- **Gestion des utilisateurs** :
  - Inscription et connexion des utilisateurs.
  - Inscription spécifique pour les vendeurs avec un champ `is_seller`.
  - Authentification sécurisée avec Django.

- **Gestion des produits** :
  - Affichage des produits disponibles.
  - Gestion des produits par les vendeurs.

- **Panier d'achat** :
  - Ajout, modification et suppression de produits dans le panier.
  - Calcul automatique du total.

- **Passage de commande** :
  - Création de commandes à partir du panier.
  - Gestion des articles de commande (`OrderItem`).

- **Interface utilisateur** :
  - Pages responsives et modernes grâce à Bootstrap.
  - Messages d'erreur et de validation affichés dynamiquement.

---

## Technologies utilisées

- **Backend** : Django (Python)
- **Base de données** : SQLite (par défaut, peut être remplacée par PostgreSQL/MySQL)
- **Frontend** : HTML, CSS, Bootstrap
- **Tests** : Pytest, pytest-django, pytest-html
- **Autres outils** :
  - Django Widget Tweaks (pour personnaliser les formulaires)
  - Django Stubs (pour le typage statique)
  - pytest-html (pour les rapports de tests)

---

## Installation et configuration

### Prérequis

- Python 3.8 ou supérieur(ex: 3.12.5)
- Pipenv ou virtualenv (optionnel mais recommandé)
- Git

### pip install
pip install django pytest-django pytest-html

### Étapes d'installation

1. Clonez le dépôt :
   ```bash
   git clone https://github.com/votre-utilisateur/projet_ecommerce.git
   cd projet_ecommerce

### Structure du projet
users/ : Gestion des utilisateurs (inscription, connexion, etc.).
products/ : Gestion des produits.
orders/ : Gestion des commandes et du panier.
templates/ : Fichiers HTML pour les pages du site.
assets/ : Fichiers CSS, JavaScript, et images.

### Tests
Pour exécuter les tests, utilisez la commande suivante :
pytest
### Pour générer un rapport HTML des tests :
pytest --html=report.html
