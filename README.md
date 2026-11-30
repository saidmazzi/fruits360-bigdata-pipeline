# Fruits-360 Big Data Pipeline : PySpark, MongoDB Atlas, MySQL et Machine Learning

![Python](https://img.shields.io/badge/Python-3-blue) ![PySpark](https://img.shields.io/badge/PySpark-3.5-orange) ![TensorFlow](https://img.shields.io/badge/TensorFlow-MobileNetV2-ff6f00) ![MongoDB](https://img.shields.io/badge/MongoDB-Atlas-47A248) ![MySQL](https://img.shields.io/badge/MySQL-8.0-4479A1) ![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-F7931E) ![Colab](https://img.shields.io/badge/Google-Colab-F9AB00)

Pipeline Big Data de bout en bout sur un jeu d'images de fruits. Il couvre l'extraction des données, l'extraction de features distribuée avec PySpark et le transfer learning, le stockage dans deux bases (document et relationnel), les pipelines d'agrégation, la visualisation et le machine learning.

> Projet réalisé seul dans le cadre de la formation Data Analyst (AJC Formation), novembre-décembre 2026.

---

## Sommaire
1. [Contexte et objectifs](#1-contexte-et-objectifs)
2. [Architecture](#2-architecture)
3. [Stack technique](#3-stack-technique)
4. [Données](#4-données)
5. [Étapes du pipeline](#5-étapes-du-pipeline)
6. [Résultats](#6-résultats)
7. [Structure du dépôt](#7-structure-du-dépôt)
8. [Reproduire le projet](#8-reproduire-le-projet)
9. [Limites et pistes d'amélioration](#9-limites-et-pistes-damélioration)
10. [Compétences démontrées](#10-compétences-démontrées)

---

## 1. Contexte et objectifs

Une start-up AgriTech veut classer des images de fruits. Le volume d'images va croître fortement, donc la chaîne de traitement doit pouvoir passer à l'échelle.

Objectifs :
- Extraire automatiquement des features visuelles avec un réseau pré-entraîné (MobileNetV2), de façon distribuée avec PySpark.
- Réduire la dimension (PCA) pour un stockage et un calcul efficaces.
- Stocker les données dans **MongoDB Atlas** (documents) et **MySQL** (relationnel), et les interroger avec des pipelines d'agrégation et du SQL.
- Appliquer au moins deux algorithmes de machine learning : **clustering** et **régression**.

Le projet s'inspire d'un notebook de référence (PySpark sur AWS EMR et S3). AWS a été remplacé par **Google Colab** et **Google Drive**, avec une architecture 100% gratuite.

## 2. Architecture

![Schéma du workflow](docs/schema_workflow.png)

```
 Kaggle (Open Data)
       │  API Kaggle
       ▼
 Google Colab ── PySpark (binaryFile, MobileNetV2, pandas UDF, PCA)
       │                     │
       │ Parquet             │ pymongo
       ▼                     ▼
 Google Drive          MongoDB Atlas (M0) ◄── MongoDB Compass (pipelines GUI)
 (persistance)         collections images / classes
       │
       │ CSV + script SQL généré
       ▼
 MySQL 8.0 local ◄── MySQL Workbench (requêtes, fonction, procédure)
       │
       ▼
 scikit-learn : K-means, Ridge, RandomForest  →  matplotlib
```

| Étape | Environnement | Outils |
|---|---|---|
| 1. Extraction | Cloud (Colab) | API Kaggle, Python |
| 2. Traitement | Cloud (Colab) | PySpark, TensorFlow/Keras, Spark ML |
| 2. Stockage et requêtes | Cloud + local | MongoDB Atlas, Compass, pymongo, MySQL, Workbench |
| 3. Visualisation | Cloud (Colab) | matplotlib |
| 4. Machine learning | Cloud (Colab) | scikit-learn |

**Nombre de nœuds** : Spark tourne en mode `local[2]` sur la VM unique de Colab (1 driver, 2 cœurs d'exécution, cluster simulé comme dans la phase locale du notebook de référence). MongoDB Atlas M0 est un replica set de **3 nœuds** géré par MongoDB. MySQL est un serveur local unique.

## 3. Stack technique

| Domaine | Technologies |
|---|---|
| Langage | Python 3, SQL, MQL (MongoDB Query Language) |
| Big Data | PySpark 3.5 (DataFrame API, `binaryFile`, pandas UDF, broadcast, Spark ML PCA), Parquet / PyArrow |
| Deep learning | TensorFlow / Keras, MobileNetV2 (ImageNet), transfer learning |
| NoSQL | MongoDB Atlas, MongoDB Compass, pymongo (`aggregate`, `bulk_write`, index) |
| SQL | MySQL 8.0, MySQL Workbench, fonction et procédure stockées, `mysqldump` |
| Machine learning | scikit-learn : KMeans, Ridge, RandomForestRegressor, GroupKFold, silhouette, ARI |
| Visualisation | matplotlib |
| Environnement | Google Colab, Google Drive, Git / GitHub |

## 4. Données

- **Source** : [Fruits-360](https://www.kaggle.com/datasets/moltean/fruits) (Mihai Oltean), licence CC BY 4.0.
- **Archive téléchargée** : 9,0 Go, 369 070 fichiers (5 branches), le 27/11/2026.
- **Branche utilisée** : `fruits-360_100x100`, 278 classes, 199 252 images (la page Kaggle annonce 200 201 ; l'écart vient de l'archive elle-même, vérifié avec `unzip -l`).
- **Échantillon** : 25 classes tirées au hasard, 200 images maximum par classe, graine `42` → **4 944 images**.

Les images ne sont pas versionnées dans ce dépôt (voir `.gitignore`) : elles sont téléchargées par l'API Kaggle directement dans Colab.

## 5. Étapes du pipeline

### Étape 1 : Extraction
- Téléchargement par l'API Kaggle dans le disque de la VM Colab (pas d'upload manuel de 9 Go).
- Contrôle d'intégrité (`unzip -t`, comptage des fichiers).
- Constitution d'un échantillon reproductible (`src/make_sample.py`).

### Étape 2 : Traitement distribué (PySpark)
- Lecture des images en binaire avec `spark.read.format("binaryFile")`, label extrait du dossier parent.
- **MobileNetV2** sans sa couche de classification → vecteur de **1 280 features** par image.
- Poids du modèle **diffusés** aux workers (`sc.broadcast`) et inférence par **pandas UDF** (Iterator de `pd.Series`) : le modèle est chargé une fois par worker.
- Écriture en **Parquet**, sur le disque de la VM puis copie sur Drive.
- **PCA Spark ML** : 1 280 → 50 composantes, **79,5% de variance expliquée**.
- Temps : 4 944 images en **304 s** (≈ 16 images/s) sur Colab gratuit.

### Étape 2 bis : MongoDB Atlas
- Collection `images` : `path`, `label`, `features` (50 valeurs), `cluster`. **4 944 documents, 3,5 Mo**.
- Collection `classes` : `label`, `famille`, `calories_100g` (25 documents).
- Index sur `label` et index unique sur `path`.
- **3 pipelines d'agrégation**, réalisés dans **Compass** (GUI) et en **pymongo** (code) :
  1. Effectifs et moyenne de la 1re composante par classe (`$group`, `$sort`).
  2. Norme moyenne des vecteurs pour des classes filtrées (`$match`, `$addFields`, `$reduce`, `$group`).
  3. Jointure avec les métadonnées des classes (`$group`, `$lookup`, `$unwind`, `$project`).

Voir [`mongo/`](mongo/).

### Étape 2 ter : MySQL
- Base `fruits` : tables `classes` (PK `label`) et `images_cluster` (PK `path`, FK `label`).
- Import par **script SQL généré en Python** (insertions par lots de 500), l'assistant d'import n'étant pas disponible dans Workbench 26.10.
- **Fonction stockée** `nb_images(label)` et **procédure stockée** `resume_cluster(cluster)`.
- Requêtes de jointure et d'agrégation par cluster et par famille.
- Sauvegarde complète avec `mysqldump --routines`.

Voir [`sql/`](sql/).

### Étape 3 et 4 : Machine learning et visualisation
- **Clustering K-means** sur les 50 composantes, k de 5 à 30, évalué par silhouette et ARI.
- **Régression** avec validation croisée **groupée par classe** (`GroupKFold`, 5 plis) pour mesurer la généralisation à des fruits jamais vus, avec un `DummyRegressor` comme référence.

## 6. Résultats

### Clustering K-means

| k | Silhouette | ARI |
|---|---|---|
| 5 | 0,176 | 0,217 |
| 10 | 0,244 | 0,364 |
| 15 | 0,282 | 0,618 |
| 20 | 0,318 | 0,743 |
| **25** | **0,324** | **0,807** |
| 30 | 0,343 | 0,769 |

Modèle retenu : **k = 25**. L'ARI est maximal pour k = 25, le nombre réel de classes : les clusters retrouvent largement les variétés de fruits sans utiliser les étiquettes. La silhouette reste modeste (< 0,35), ce qui est attendu en dimension 50 et pour des classes visuellement proches (variétés de pommes par exemple).

![Clusters](screenshots/clusters_2d.png)

### Régression

| Cible | Modèle | R² | RMSE |
|---|---|---|---|
| Calories / 100 g | Ridge | −0,706 | 144,5 |
| Calories / 100 g | RandomForest | −0,584 | 139,2 |
| Luminosité moyenne | Dummy (référence) | −0,090 | 35,8 |
| Luminosité moyenne | **Ridge** | **0,468** | **25,0** |
| Luminosité moyenne | RandomForest | 0,156 | 31,5 |

- **Calories** : expérience négative assumée. Avec seulement 25 valeurs distinctes et une validation par classe, l'apparence d'un fruit inconnu ne permet pas de prédire sa valeur calorique.
- **Luminosité** : la cible est présente dans les pixels. Ridge explique 47% de la variance sur des classes inédites et réduit l'erreur d'environ 30% par rapport à la référence. Le modèle linéaire dépasse RandomForest sur ces composantes PCA denses.

![Ridge réel vs prédit](screenshots/scatter_ridge_luminosite.png)

## 7. Structure du dépôt

```
├── README.md
├── requirements.txt
├── .gitignore
├── .env.example
├── docs/
│   └── schema_workflow.png
├── notebooks/
│   ├── 01_extraction_features_spark.ipynb
│   └── 02_mongodb_ml_visualisation.ipynb
├── src/
│   ├── make_sample.py
│   ├── featurize_spark.py
│   ├── load_mongo.py
│   └── export_mysql.py
├── mongo/
│   ├── pipelines.json        # pipelines au format Compass
│   ├── pipelines.py          # mêmes pipelines en pymongo
│   └── resultats/            # exports JSON / CSV de Compass
├── sql/
│   ├── schema.sql
│   ├── routines.sql
│   ├── requetes.sql
│   └── dump_fruits.sql       # mysqldump --routines
└── screenshots/              # Atlas, Compass, Workbench, Colab, graphiques
```

## 8. Reproduire le projet

**Prérequis** : compte Google (Colab, Drive), compte Kaggle (jeton API), cluster MongoDB Atlas M0, MySQL 8.0 + Workbench, MongoDB Compass.

1. Dans Colab, ajouter les secrets `MONGO_URI`, `KAGGLE_USERNAME`, `KAGGLE_KEY` (panneau Secrets).
2. Dans Atlas > Network Access, autoriser l'IP utilisée (Colab n'a pas d'IP fixe : entrée temporaire).
3. Exécuter `notebooks/01_extraction_features_spark.ipynb` (téléchargement, échantillon, features, PCA, Parquet).
4. Exécuter `notebooks/02_mongodb_ml_visualisation.ipynb` (ingestion Atlas, pipelines, ML, export SQL).
5. Dans Workbench : exécuter `sql/schema.sql`, puis le script `import_data.sql` généré, puis `sql/routines.sql` et `sql/requetes.sql`.
6. Dans Compass : coller les pipelines de `mongo/pipelines.json` (mode Text de l'onglet Aggregations).

Aucun identifiant n'est stocké dans le code : voir `.env.example`.

## 9. Limites et pistes d'amélioration

- Spark en mode local sur une VM unique : l'architecture est prête pour un vrai cluster (même code, `master` différent), mais le gain de distribution n'est pas mesuré ici.
- Échantillon de 4 944 images sur 199 252, contraint par les ressources gratuites de Colab.
- Silhouette modeste : tester DBSCAN, HDBSCAN ou un K-means sur plus de composantes.
- Régression : explorer d'autres cibles visuelles (couleur dominante, taille de l'objet) ou un fine-tuning du réseau.
- Pistes : ajouter Neo4j pour un graphe de similarité entre classes, un tableau de bord Power BI ou Tableau connecté à MySQL.

## 10. Compétences démontrées

- Concevoir une architecture de données hybride cloud / local et justifier chaque choix de base.
- Traiter des données non structurées à grande échelle avec PySpark (UDF vectorisées, broadcast, Parquet).
- Utiliser le transfer learning pour transformer des images en données exploitables.
- Modéliser et interroger une base NoSQL (MQL, pipelines d'agrégation, `$lookup`, index) en GUI et en code.
- Modéliser une base relationnelle, écrire du SQL avancé, des fonctions et procédures stockées, sauvegarder une base.
- Évaluer rigoureusement des modèles (référence, validation groupée, interprétation des échecs).
- Sécuriser un projet (secrets, `.gitignore`, accès réseau) et le documenter pour qu'il soit reproductible.

---

**Auteur** : Said Mazzi, Data Analyst en formation · [LinkedIn](https://www.linkedin.com/in/VOTRE-PROFIL) · [GitHub](https://github.com/VOTRE-COMPTE)

Données : Fruits-360, Mihai Oltean, CC BY 4.0.
