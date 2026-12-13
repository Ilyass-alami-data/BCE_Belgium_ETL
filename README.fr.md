🇬🇧 [English version](README.md)

# BCE_Belgium_ETL — Entreprises de la construction et de l'immobilier à Bruxelles

Projet de data engineering de bout en bout : l'instantané « Full » de l'Open Data de la Banque-Carrefour des Entreprises (BCE/KBO) belge (44,17 millions de lignes brutes réparties dans 7 fichiers CSV) est filtré et modélisé en Python, chargé dans un schéma en étoile PostgreSQL, transformé et testé avec dbt, orchestré avec Apache Airflow, publié sur Microsoft Azure (Blob Storage, Azure SQL, Azure Data Factory) et analysé dans un rapport Power BI.

**Auteur :** Ahmed Alami Marrouni · GitHub : [Ilyass-alami-data](https://github.com/Ilyass-alami-data) · LinkedIn : [ahmed-iliass-alami-marrouni](https://www.linkedin.com/in/ahmed-iliass-alami-marrouni)

![Rapport Power BI – Entreprises de la construction et de l'immobilier à Bruxelles](docs/images/powerbi_report.png)

**Points clés**
- **44,17 M de lignes brutes → 13 824 entreprises :** un ETL Python par morceaux qui réduit l'Open Data de la BCE aux entreprises bruxelloises de la construction et de l'immobilier.
- **Stack de bout en bout :** schéma en étoile PostgreSQL, modèles dbt avec 8 tests réussis, orchestration Airflow, Azure (Blob, SQL, Data Factory) et un rapport Power BI.
- **Enseignement clé :** la construction représente 54,4 % des entreprises de la région, mais seulement 37,5 % à Uccle, où l'immobilier domine.

---

## Problématique métier

> **Comment le tissu des entreprises de la construction et de l'immobilier est-il structuré, et comment évolue-t-il, dans la Région de Bruxelles-Capitale au 1er décembre 2026 ?**

L'analyse répond à quatre questions :

1. **Concentration :** comment ces entreprises sont-elles réparties entre les 19 communes de Bruxelles ?
2. **Forme juridique :** quelle est la part des entrepreneurs individuels par rapport aux sociétés ?
3. **Sous-secteurs :** quels sous-secteurs NACE dominent ?
4. **Rythme de création :** comment le nombre d'entreprises créées chaque année a-t-il évolué ?

## Ticket DATA-01

| Champ | Détail |
| --- | --- |
| Ticket | **DATA-01** (validé le 2 décembre 2026) |
| Source | Instantané **Full** de la BCE Open Data du **01-12-2026**, 7 fichiers CSV bruts, **44,17 M de lignes brutes** |
| Périmètre | Entreprises **actives** de la **construction** (codes NACE-BEL 2025 **41, 42, 43**) et de l'**immobilier** (code NACE-BEL 2025 **68**) dont le **siège social** (type d'adresse `REGO`) est à Bruxelles (codes postaux **1000–1299**), soit environ 13 800 entreprises |
| Règles métier | Conserver l'activité **MAIN** ; utiliser la **dénomination officielle** (type de dénomination `001`) ; utiliser les **libellés français** de `code.csv` ; **conserver les entrepreneurs individuels** (entreprises avec `JuridicalForm` NULL) |
| Livrable | Un schéma en étoile testé, des marts analytiques et un rapport Power BI répondant à la problématique métier |

**Feuille de route (6 étapes) :**

1. Analyse exploratoire des données et cadrage
2. ETL Python local, avec lecture des gros CSV par morceaux
3. Schéma en étoile PostgreSQL local (`dim_enterprise`, `dim_location`, `dim_nace`, `fact_enterprise_activity`) et analyse SQL
4. dbt + Apache Airflow + Docker
5. Microsoft Azure : Blob Storage, Azure SQL, Azure Data Factory
6. Rapport Power BI + DAX

## Source des données

- **Fournisseur :** SPF Économie, [Banque-Carrefour des Entreprises – Open Data](https://economie.fgov.be/fr/themes/entreprises/banque-carrefour-des/services-pour-tous/reutilisation-de-donnees/banque-carrefour-des-0).
- **Accès :** gratuit après inscription et acceptation des conditions d'utilisation. Le fichier Full contient toutes les entités et unités d'établissement **actives** et il est mis à jour chaque jour.
- **Instantané utilisé :** 01-12-2026, **44,17 millions de lignes brutes** réparties dans plusieurs fichiers CSV.
- **Fichiers conservés dans `data/raw/` :** `activity`, `address`, `code`, `denomination`, `enterprise`, `establishment`, `meta` (7 fichiers). `contact` et `branch` ont été écartés car inutiles pour le périmètre.
- **Version NACE :** le projet utilise les codes **NACE-BEL 2025**.

**Pourquoi filtrer au lieu de tout charger ?** L'instantané Full couvre toute la Belgique et compte des dizaines de millions de lignes, bien plus qu'une machine locale ne peut charger confortablement en une fois et bien plus que ce dont la question métier a besoin. L'ETL lit donc les fichiers par morceaux et ne garde que le périmètre bruxellois construction et immobilier dès le début du pipeline, ce qui ramène les données à environ 13 800 entreprises avant toute modélisation.

Principaux volumes intermédiaires mesurés pendant l'extraction :

| Contrôle d'extraction | Lignes |
| --- | --- |
| Adresses de siège social uniques à Bruxelles | 179 431 |
| Lignes d'activité MAIN NACE 2025 des entreprises cibles | 15 998 |
| Entreprises cibles uniques | 13 824 |
| Dénominations officielles de ces entreprises (dont 99 dénominations bilingues FR + NL) | 13 923 |
| Codes de référence en français | 10 641 |

## Architecture

```mermaid
flowchart LR
    SRC["BCE Open Data – Full snapshot<br/>01-12-2026 · 7 CSV files<br/>44.17M raw rows"]

    subgraph Local["Local pipeline (Docker)"]
        PY["Python extract / transform<br/>src/extract.py · src/transform.py · src/pipeline.py<br/>chunked read, Brussels scope"]
        CSV["data/processed/<br/>4 star-schema CSVs"]
        PG[("PostgreSQL 16 (Docker)<br/>bce_belgium<br/>star schema")]
        DBT["dbt<br/>bce_dbt · analytics schema<br/>4 marts + 8 tests"]
        AF["Airflow DAG<br/>bce_belgium_pipeline"]
    end

    subgraph Azure["Microsoft Azure (France Central)"]
        BLOB["Blob Storage<br/>stbcebelgiumahmed / bce-processed"]
        SQL[("Azure SQL Database (serverless)<br/>sql-bce-belgium-ahmed / bce_belgium")]
        ADF["Azure Data Factory<br/>pl_copy_all_marts (ForEach)"]
    end

    PBI["Power BI Desktop<br/>Import mode · star schema · DAX"]

    SRC --> PY --> CSV --> PG
    PG --> DBT
    AF -. orchestrates .-> PY
    AF -. orchestrates .-> PG
    AF -. orchestrates .-> DBT
    CSV -->|"src/upload_to_blob.py"| BLOB
    CSV -->|"src/load_to_azure_sql.py"| SQL
    BLOB --> ADF --> SQL
    SQL --> PBI
```

**Le flux en une phrase :** Python lit les CSV bruts de la BCE par morceaux et garde le périmètre bruxellois construction et immobilier, construit quatre tables en étoile exportées en CSV et les charge dans PostgreSQL ; dbt construit et teste les marts analytiques ; Airflow exécute toute la chaîne locale ; les CSV sont envoyés dans Azure Blob Storage et copiés dans Azure SQL (par Python et par le pipeline Data Factory `pl_copy_all_marts`) ; enfin, Power BI importe les tables Azure SQL.

Power BI lit les tables `dim_*` et `fact_enterprise_activity` chargées par `src/load_to_azure_sql.py`. Les tables `adf_*` chargées par Data Factory ont les mêmes comptages et valident le pipeline ADF.

## Stack technique

| Couche | Outils |
| --- | --- |
| Extraction et transformation | Python, pandas 3.1.1 (lecture par morceaux), python-dotenv |
| Entrepôt local | PostgreSQL 16 dans Docker (conteneur `retail_postgres_dw`), SQLAlchemy 2.1.9, psycopg2-binary |
| Modélisation et tests | dbt-core 1.11.17, dbt-postgres 1.11.0 |
| Orchestration | Apache Airflow 3.4.0 (standalone) dans Docker |
| Cloud | Azure Blob Storage, Azure SQL Database (offre gratuite serverless), Azure Data Factory ; pyodbc 5.5.0 + ODBC Driver 18, azure-storage-blob |
| Restitution | Power BI Desktop (mode Import, DAX) |
| Environnement | Windows, VS Code, Git |

## Modèle de données

Schéma en étoile dans PostgreSQL (`bce_belgium`), les dimensions étant chargées avant la table de faits :

| Table | Lignes | Description |
| --- | --- | --- |
| `dim_enterprise` | 13 824 | Une ligne par entreprise : numéro d'entreprise, dénomination officielle, forme / type juridique, date de début |
| `dim_location` | 22 | Codes postaux bruxellois et leur commune |
| `dim_nace` | 53 | Codes NACE-BEL 2025 du périmètre avec leurs libellés français |
| `fact_enterprise_activity` | 14 923 | Une ligne par entreprise × activité NACE distincte (clé primaire composite) |

La table de faits compte **1 099 lignes de plus que d'entreprises**, car certaines entreprises déclarent plusieurs codes NACE distincts dans le périmètre. Le comptage des entreprises utilise donc `COUNT(DISTINCT ...)` en SQL et `DISTINCTCOUNT` en DAX, jamais un simple comptage de lignes. (1 075 lignes en doublon TVA/ONSS ont été supprimées pendant l'étape Python.)

**Marts dbt** (schéma `analytics`, matérialisés en vues) : par commune, par type, par NACE (grain `nace_code`) et par année, protégés par **8 tests unique / not_null**, tous réussis.

**Mesures DAX dans Power BI :**

| Mesure | Valeur | Technique |
| --- | --- | --- |
| Total Enterprises | 13 824 | `DISTINCTCOUNT` sur la clé entreprise |
| Total Activities | 14 923 | comptage des lignes de faits |
| Avg Activities per Enterprise | 1,08 | `DIVIDE` |
| Construction Share | 54,4 % | `CALCULATE` + `ALL` |

## Résultats clés et enseignements

- **13 824 entreprises actives** dans le périmètre : **7 524 dans la construction** et **6 354 dans l'immobilier**. La somme des deux secteurs dépasse le total parce que **54 entreprises sont actives dans les deux secteurs** et ne sont comptées qu'une fois dans le total.
- **La construction domine :** 54,4 % des entreprises.
- **Concentration dans le centre-ville :** la commune de **Bruxelles représente à elle seule environ 19 %** des entreprises.
- **Les sous-secteurs de l'immobilier pèsent lourd :** les codes de l'immobilier occupent **6 des 10 premiers** codes NACE.
- **Uccle est davantage tournée vers l'immobilier :** **1 388 entreprises**, mais seulement **37,5 % dans la construction**, bien en dessous de la moyenne régionale de 54,4 %.
- **Communes en tête :** Bruxelles (2 595), Ixelles (1 701), Uccle (1 388) et Anderlecht (1 306). Les 22 codes postaux du périmètre correspondent à 19 communes.
- **Tendance par année de création :** le nombre d'entreprises (encore actives aujourd'hui) par année de création est passé de **299 en 2010 à 747 en 2025**.
- **Biais du survivant :** le graphique s'appelle volontairement **« Active Enterprises by Start Year »**. L'Open Data ne contient que les entreprises encore actives, donc les années anciennes sont sous-représentées : les entreprises créées il y a longtemps et qui ont depuis cessé leur activité sont absentes.

## Difficultés rencontrées et solutions

| Difficulté | Solution |
| --- | --- |
| **Fichiers source très volumineux** (44,17 M de lignes brutes pour toute la Belgique), impossibles à charger en une fois sur une machine locale | Lire les CSV par morceaux avec pandas et filtrer tôt sur le périmètre bruxellois (codes postaux 1000–1299, siège social) et sur les codes NACE 2025 41/42/43/68 |
| **Les personnes physiques n'ont pas d'adresse publique** dans l'Open Data, elles ne peuvent donc pas être localisées à Bruxelles | Périmètre limité aux entreprises ayant un siège social à Bruxelles ; `src/check_natural_persons.py` prouve que les 778 126 personnes physiques de la BCE n'ont pas d'adresse publiée |
| **Plusieurs lignes d'activité par entreprise** (doublons TVA/ONSS et plusieurs codes NACE distincts) | Dédoublonner les lignes TVA/ONSS (1 075 supprimées) et garder une ligne de faits par entreprise × code NACE distinct ; compter les entreprises avec `DISTINCTCOUNT` |
| **Dénominations officielles bilingues** (99 entreprises avec une dénomination en français et une en néerlandais) | Conserver la dénomination officielle (type `001`) de façon cohérente pour que chaque entreprise ait un seul nom |
| **Environnement dbt :** une version bêta de dbt 1.12 avait pollué l'installation Python globale | Environnement virtuel dédié au projet `.venv` avec dbt-core 1.11.17 et dbt-postgres 1.11.0 en versions figées |
| **Relancer le même pipeline ne doit pas dupliquer les données** (idempotence) | `src/load.py` vide les tables avant le chargement (la table de faits d'abord, puis les dimensions) ; les activités Copy d'ADF utilisent un script de pré-copie `TRUNCATE` ; l'envoi vers Blob écrase les fichiers existants |
| **Azure refusait les requêtes à cause de l'horloge du PC** (les requêtes décalées de plus de 15 minutes sont refusées, pour se protéger contre le rejeu de requêtes interceptées) | Synchroniser l'horloge de Windows |
| **Mise en pause automatique d'Azure SQL serverless :** la première connexion après une pause est lente ou expire | Délai de connexion plus long (timeout de 60 s dans `connect_args`) et nouvelle tentative une fois la base réveillée |
| **Le pare-feu d'Azure SQL / Power BI** bloquait la connexion | Ajouter l'adresse IP du client aux règles de pare-feu d'Azure SQL |
| **Erreur ADF `DelimitedTextMoreColumnsThanDefined`** sur `dim_enterprise` | pandas échappe les guillemets dans le texte en les doublant ; le dataset DelimitedText d'ADF doit utiliser le **guillemet double (`"`)** comme caractère d'échappement au lieu de l'antislash par défaut |
| **West Europe refusait les nouveaux clients** | Toutes les ressources Azure créées dans **France Central** |
| **Les secrets et les gros fichiers ne doivent pas arriver sur GitHub** | Les identifiants et chaînes de connexion sont dans un fichier `.env` ignoré par git ; `.env.example` documente les noms des variables ; les CSV bruts et traités sont ignorés par git |

## Limites des données

- **Bruxelles-Capitale uniquement :** les résultats ne peuvent pas être généralisés aux autres régions belges.
- **Pas de personnes physiques :** les 778 126 personnes physiques enregistrées à la BCE n'ont pas d'adresse publiée, donc les entrepreneurs individuels enregistrés comme personnes physiques ne peuvent pas être rattachés à Bruxelles. Le périmètre couvre les personnes morales et les entreprises qui ont bien une adresse de siège social.
- **Biais du survivant :** l'Open Data ne contient que les entreprises **actives**, donc la tendance par année de création sous-représente les années anciennes.
- **Instantané :** les données décrivent uniquement la situation au 1er décembre 2026.

## Captures d'écran

| Étape | Capture |
| --- | --- |
| Rapport Power BI | ![Rapport Power BI](docs/images/powerbi_report.png) |
| DAG Airflow `bce_belgium_pipeline` réussi | ![Succès du DAG Airflow](docs/images/airflow_dag_success.png) |
| Conteneur Azure Blob `bce-processed` avec les CSV envoyés | ![Conteneur Azure Blob](docs/images/azure_blob_container_uploaded.png) |
| Résultat dans l'éditeur de requêtes Azure SQL | ![Éditeur de requêtes Azure SQL](docs/images/azure_sql_query_editor_result.png) |
| Détails de l'activité Copy d'ADF pour `dim_nace` | ![Copy ADF dim_nace](docs/images/adf_copy_dim_nace_details.png) |
| Pipeline ADF `pl_copy_all_marts` (ForEach) réussi | ![Succès du ForEach ADF](docs/images/adf_foreach_all_marts_success.png) |

## Structure du projet

```
BCE_Belgium_ETL/
├── airflow/              # Dockerfile, docker-compose, DAG bce_belgium_pipeline, dbt_profiles/profiles.yml
├── bce_dbt/              # projet dbt : sources, 4 marts dans le schéma analytics, tests
├── data/
│   ├── raw/              # 7 fichiers CSV de la BCE (non versionnés)
│   └── processed/        # 4 CSV du schéma en étoile (non versionnés)
├── docs/                 # exports JSON des pipelines ADF et images/
│   └── images/           # captures d'écran de ce README
├── logs/                 # journaux du pipeline et d'Airflow (non versionnés)
├── powerbi/              # bce_belgium.pbix
├── scripts/              # 01_explore.py, 02_explore_details.py, 03_check_scope.py (analyse exploratoire)
├── sql/                  # 01_create_tables.sql, 02_checks.sql, 03_analysis.sql
├── src/                  # extract.py, transform.py, pipeline.py, load.py, check_natural_persons.py,
│                         # upload_to_blob.py, azure_sql.py, load_to_azure_sql.py
├── .env.example          # modèle des variables d'environnement (sans secret)
├── .gitignore
├── requirements.txt      # dépendances Python en versions figées
├── README.md             # version anglaise
└── README.fr.md          # version française
```

## Comment exécuter le projet

### 1. Récupérer les données

Inscrivez-vous sur le [portail Open Data de la BCE](https://economie.fgov.be/fr/themes/entreprises/banque-carrefour-des/services-pour-tous/reutilisation-de-donnees/banque-carrefour-des-0), téléchargez le fichier **Full** et décompressez les fichiers CSV dans `data/raw/`.

### 2. Environnement Python

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env   # then fill in your own values
```

`.env` contient les paramètres PostgreSQL (`DB_*`) et, pour les étapes Azure, `AZURE_STORAGE_CONNECTION_STRING` et les identifiants Azure SQL. Ne jamais versionner `.env`.
Variables Azure SQL : `AZURE_SQL_SERVER`, `AZURE_SQL_DATABASE`, `AZURE_SQL_USER`, `AZURE_SQL_PASSWORD`.

### 3. Pipeline local (Python → PostgreSQL)

Démarrez le conteneur PostgreSQL, créez la base `bce_belgium` et les tables :

```powershell
docker start retail_postgres_dw
docker exec -i retail_postgres_dw psql -U retail_user -d bce_belgium -f - < sql/01_create_tables.sql
python src/pipeline.py    # extract + transform -> data/processed/ (about 63 s)
python src/load.py        # load the 4 CSVs into PostgreSQL (about 4 s)
```

Lancez ensuite les contrôles et les requêtes métier de `sql/02_checks.sql` et `sql/03_analysis.sql`.

### 4. dbt

```powershell
cd bce_dbt
dbt run
dbt test
```

### 5. Airflow (facultatif, exécute les étapes 3 et 4)

```powershell
cd airflow
docker compose up --build
```

Ouvrez http://127.0.0.1:8080 et déclenchez le DAG `bce_belgium_pipeline` (`extract_transform` → `load_to_postgres` → `dbt_run` → `dbt_test` ; environ 2 min 43 s lors de la première exécution réussie).

### 6. Azure (facultatif)

```powershell
python src/upload_to_blob.py      # 4 CSVs -> container bce-processed
python src/load_to_azure_sql.py   # 4 tables -> Azure SQL
```

Lancez ensuite le pipeline ADF `pl_copy_all_marts` (publié sans déclencheur) pour copier les CSV du Blob dans les tables `dbo.adf_*`. Les définitions des pipelines sont exportées en JSON dans `docs/`.

### 7. Power BI

Ouvrez `powerbi/bce_belgium.pbix`. Le rapport importe les données depuis Azure SQL ; si les ressources Azure ont été supprimées, redirigez la source vers la base PostgreSQL locale `bce_belgium`.

## Note sur les coûts

Les ressources Azure (groupe de ressources `rg-bce-belgium` : compte de stockage, base Azure SQL serverless et Data Factory) ont été créées sur un compte Azure gratuit avec un budget mensuel de 10 USD et des alertes, et les pipelines ADF n'ont pas de déclencheur. **Elles sont supprimées après la démonstration**, donc les étapes cloud ne sont peut-être pas reproductibles telles quelles ; les définitions des pipelines restent disponibles en JSON dans `docs/`.

## Auteur

**Ahmed Alami Marrouni** — Data Engineer / Data Analyst  
GitHub : [Ilyass-alami-data](https://github.com/Ilyass-alami-data) · LinkedIn : [ahmed-iliass-alami-marrouni](https://www.linkedin.com/in/ahmed-iliass-alami-marrouni)

Source des données : Open Data de la Banque-Carrefour des Entreprises (BCE/KBO), SPF Économie, Belgique.
