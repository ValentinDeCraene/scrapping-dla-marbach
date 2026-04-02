# DLA Marbach Metadata Scraper

## Description
Ce programme est un outil de collecte de données automatisé conçu pour extraire des informations bibliographiques structurées depuis le catalogue en ligne du **Deutsches Literaturarchiv Marbach** (DLA). 

Le script traite les données du fichier source, extrait les métadonnées spécifiques et fusionne ces résultats avec les colonnes d'origine tout en garantissant la résilience du processus via un système de reprise automatique.

---

## Structure du Projet

```text
.
├── input
│   └──input.tsv          # Fichier source principal (utilisé par le script)
├── main.py                # Script principal d'exécution
├── output
│   ├── final_results.tsv  # Résultat final avec fusion des données
│   └── output.tsv         # Fich1iers de sortie temporaires ou tests
├── README.md              # Documentation du projet
└── requirements.txt       # Liste des dépendances Python
```

---

## Fonctionnalités Principales

### 1. Préservation des Métadonnées
Le script conserve l'intégralité des colonnes présentes dans `input.tsv` (id, year, page, etc.) et ajoute les colonnes extraites (Urheber, Medium, etc.) à la suite de chaque ligne.

### 2. Système de Checkpoint (Reprise sur Interruption)
Le processus est conçu pour gérer des volumes importants :
* Il identifie les lignes déjà traitées dans `final_results.tsv`.
* Il filtre automatiquement le fichier d'entrée pour ne traiter que les lignes manquantes.
* En cas d'arrêt, la reprise est immédiate sans doublon.

### 3. Résilience et Sécurité
* **Gestion des Retries** : Tentatives automatiques avec attente exponentielle en cas de surcharge serveur.
* **Écriture Incrémentale** : Sauvegarde ligne par ligne pour prévenir toute perte de données en cas de crash.
* **Pauses de Sécurité** : Suspension du trafic toutes les 100 requêtes pour respecter les limites du serveur institutionnel.

---

## Installation et Dépendances

Assurez-vous d'avoir Python installé, puis installez les bibliothèques nécessaires via le fichier `requirements.txt` :

```bash
pip install -r requirements.txt
```

Les dépendances incluent notamment :
* **pandas** : Traitement des données tabulaires.
* **requests** : Gestion des requêtes HTTP.
* **beautifulsoup4** & **lxml** : Analyse et extraction du contenu HTML.

---

## Utilisation

1.  Placez votre fichier de données dans `input/input.tsv`. Ce fichier doit contenir au minimum les colonnes **id** et **url**.
2.  Lancez le traitement :
    ```bash
    python main.py
    ```
3.  Le résultat consolidé sera généré dans `output/final_results.tsv`.

---

## Champs Extraits
Pour chaque notice, le script tente de remplir les colonnes suivantes :
* **titre_notice** : Titre principal de la fiche.
* **Urheber** : Auteur ou créateur.
* **Medium** : Type de support physique ou numérique.
* **Titel** : Titre complet de l'ouvrage ou de l'article.
* **Beteiligt** : Collaborateurs ou contributeurs.
* **Enthalten in** : Source parente (périodique ou ouvrage collectif).
* **Inhalt** : Résumé ou description du contenu.
* **Erschienen** : Détails de publication.

---

## Notes sur les Performances
Le paramètre `MAX_WORKERS` est configuré sur 1. Il est impératif de ne pas augmenter cette valeur pour le domaine dla-marbach.de afin d'éviter un bannissement définitif de votre adresse IP. Le script privilégie la stabilité et la continuité du service sur la vitesse pure.