🇫🇷 [Version française](README.fr.md)

# BCE_Belgium_ETL — Brussels Construction & Real Estate Companies

End-to-end data engineering project: the Belgian Crossroads Bank for Enterprises (BCE/KBO) Open Data "Full" snapshot (44.17 million raw rows across 7 CSV files) is filtered and modelled in Python, loaded into a PostgreSQL star schema, transformed and tested with dbt, orchestrated with Apache Airflow, published to Microsoft Azure (Blob Storage, Azure SQL, Azure Data Factory) and analysed in a Power BI report.

**Author:** Ahmed Alami Marrouni · GitHub: [Ilyass-alami-data](https://github.com/Ilyass-alami-data) · LinkedIn: [ahmed-iliass-alami-marrouni](https://www.linkedin.com/in/ahmed-iliass-alami-marrouni)

![Power BI report – Brussels Construction & Real Estate Companies](docs/images/powerbi_report.png)

**Highlights**
- **44.17M raw rows → 13,824 enterprises:** chunked Python ETL filtering the BCE Open Data down to Brussels Construction & Real Estate companies.
- **End-to-end stack:** PostgreSQL star schema, dbt models with 8 passing tests, Airflow orchestration, Azure (Blob, SQL, Data Factory) and a Power BI report.
- **Key insight:** Construction makes up 54.4% of enterprises region-wide, but only 37.5% in Uccle, where Real Estate dominates.

---

## Business problem

> **How is the Construction and Real Estate business fabric structured, and how is it evolving, in the Brussels-Capital Region as of 1 December 2026?**

The analysis answers four questions:

1. **Concentration:** how are these enterprises spread across the 19 municipalities of Brussels?
2. **Legal form:** what is the share of sole proprietors versus companies?
3. **Sub-sectors:** which NACE sub-sectors dominate?
4. **Pace of creation:** how has the number of enterprises started each year evolved?

## Ticket DATA-01

| Field | Detail |
| --- | --- |
| Ticket | **DATA-01** (validated on 2 December 2026) |
| Source | BCE Open Data **Full** snapshot of **01-12-2026**, 7 raw CSV files, **44.17M raw rows** |
| Scope | **Active** enterprises in **Construction** (NACE-BEL 2025 codes **41, 42, 43**) and **Real Estate** (NACE-BEL 2025 code **68**) whose **registered office** (address type `REGO`) is in Brussels (zip codes **1000–1299**), about 13,800 enterprises |
| Business rules | Keep the **MAIN** activity; use the **official name** (denomination type `001`); use the **French labels** from `code.csv`; **keep sole proprietors** (enterprises with `JuridicalForm` NULL) |
| Deliverable | A tested star schema, analytical marts and a Power BI report answering the business problem |

**Roadmap (6 steps):**

1. Exploratory data analysis and framing
2. Local Python ETL, reading the large CSVs in chunks
3. Local PostgreSQL star schema (`dim_enterprise`, `dim_location`, `dim_nace`, `fact_enterprise_activity`) and SQL analysis
4. dbt + Apache Airflow + Docker
5. Microsoft Azure: Blob Storage, Azure SQL, Azure Data Factory
6. Power BI + DAX report

## Data source

- **Provider:** FPS Economy (SPF Économie), [Crossroads Bank for Enterprises – Open Data](https://economie.fgov.be/fr/themes/entreprises/banque-carrefour-des/services-pour-tous/reutilisation-de-donnees/banque-carrefour-des-0).
- **Access:** free after registration and acceptance of the terms of use. The Full file contains all **active** entities and establishment units and is refreshed daily.
- **Snapshot used:** 01-12-2026, **44.17 million raw rows** spread over several CSV files.
- **Files kept in `data/raw/`:** `activity`, `address`, `code`, `denomination`, `enterprise`, `establishment`, `meta` (7 files). `contact` and `branch` were dropped because they are not needed for the scope.
- **NACE version:** the project uses **NACE-BEL 2025** codes.

**Why filter instead of loading everything?** The Full snapshot covers the whole of Belgium and tens of millions of rows, far more than a local machine can comfortably load at once and far more than the business question needs. The ETL therefore reads the files in chunks and keeps only the Brussels Construction and Real Estate scope early in the pipeline, which reduces the data to about 13,800 enterprises before any modelling.

Key intermediate volumes measured during extraction:

| Extraction check | Rows |
| --- | --- |
| Unique Brussels registered-office addresses | 179,431 |
| MAIN NACE 2025 activity rows for the target enterprises | 15,998 |
| Unique target enterprises | 13,824 |
| Official names for those enterprises (including 99 bilingual FR + NL names) | 13,923 |
| French reference codes | 10,641 |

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

**Flow in one sentence:** Python reads the raw BCE CSVs in chunks and keeps the Brussels Construction and Real Estate scope, builds four star-schema tables exported as CSV, loads them into PostgreSQL, dbt builds and tests analytical marts, Airflow runs the whole local chain, the CSVs are uploaded to Azure Blob Storage and copied into Azure SQL (by Python and by the Data Factory pipeline `pl_copy_all_marts`), and Power BI imports the Azure SQL tables.

Power BI reads the `dim_*` and `fact_enterprise_activity` tables loaded by `src/load_to_azure_sql.py`. The `adf_*` tables loaded by Data Factory hold the same row counts and validate the ADF pipeline.

## Tech stack

| Layer | Tools |
| --- | --- |
| Extraction & transformation | Python, pandas 3.1.1 (chunked reads), python-dotenv |
| Local warehouse | PostgreSQL 16 in Docker (container `retail_postgres_dw`), SQLAlchemy 2.1.9, psycopg2-binary |
| Modelling & testing | dbt-core 1.11.17, dbt-postgres 1.11.0 |
| Orchestration | Apache Airflow 3.4.0 (standalone) in Docker |
| Cloud | Azure Blob Storage, Azure SQL Database (serverless free offer), Azure Data Factory; pyodbc 5.5.0 + ODBC Driver 18, azure-storage-blob |
| Reporting | Power BI Desktop (Import mode, DAX) |
| Environment | Windows, VS Code, Git |

## Data model

Star schema in PostgreSQL (`bce_belgium`), dimensions loaded before the fact table:

| Table | Rows | Description |
| --- | --- | --- |
| `dim_enterprise` | 13,824 | One row per enterprise: `enterprise_number`, `company_name`, `enterprise_type`, `juridical_form`, `start_date`, `start_year` |
| `dim_location` | 22 | Brussels zip codes: `zipcode`, `municipality_fr`, `region` |
| `dim_nace` | 53 | NACE-BEL 2025 codes of the scope: `nace_code`, `nace_label_fr`, `division_code`, `sector` |
| `fact_enterprise_activity` | 14,923 | One row per enterprise × distinct NACE activity: `enterprise_number`, `nace_code`, `zipcode` |


The fact table has **1,099 more rows than there are enterprises** because some enterprises declare several distinct NACE codes in the scope. Enterprise counts therefore use `COUNT(DISTINCT ...)` in SQL and `DISTINCTCOUNT` in DAX, never a plain row count. (1,075 duplicate TVA/ONSS rows were removed during the Python step.)

**dbt marts** (`analytics` schema, materialised as views): by municipality, by type, by NACE (grain `nace_code`) and by year, protected by **8 unique / not_null tests**, all passing.

**DAX measures in Power BI:**

| Measure | Value | Technique |
| --- | --- | --- |
| Total Enterprises | 13,824 | `DISTINCTCOUNT` on the enterprise key |
| Total Activities | 14,923 | count of fact rows |
| Avg Activities per Enterprise | 1.08 | `DIVIDE` |
| Construction Share | 54.4% | `CALCULATE` + `ALL` |

## Key results and insights

- **13,824 active enterprises** in scope: **7,524 in Construction** and **6,354 in Real Estate**. The two sector counts add up to more than the total because **54 enterprises are active in both sectors** and are counted once in the total.
- **Construction dominates:** 54.4% of the enterprises.
- **Concentration in the city centre:** the municipality of **Bruxelles alone holds about 19%** of the enterprises.
- **Real Estate sub-sectors are large:** Real Estate codes occupy **6 of the top 10** NACE codes.
- **Uccle is more Real Estate oriented:** **1,388 enterprises**, but only **37.5% in Construction**, well below the 54.4% regional average.
- **Top municipalities:** Bruxelles (2,595), Ixelles (1,701), Uccle (1,388) and Anderlecht (1,306). The 22 zip codes of the scope map to 19 municipalities.
- **Start-year trend:** the number of enterprises (still active today) by start year rose from **299 in 2010 to 747 in 2025**.
- **Survivorship bias:** the chart is named **"Active Enterprises by Start Year"** on purpose. The Open Data only contains enterprises that are still active, so older years are under-represented: enterprises started long ago that have since ceased their activity are missing.
- **2026 is a partial year:** the snapshot is dated 1 December 2026, so 2026 only covers January to November.

## Challenges and solutions

| Challenge | Solution |
| --- | --- |
| **Very large source files** (44.17M raw rows for all of Belgium) that cannot be loaded at once on a local machine | Read the CSVs in chunks with pandas and filter early on the Brussels scope (zip codes 1000–1299, registered office) and on NACE 2025 codes 41/42/43/68 |
| **Natural persons have no public address** in the Open Data, so they cannot be located in Brussels | Scope limited to enterprises with a Brussels registered office; `src/check_natural_persons.py` proves that the 778,126 natural persons in the BCE have no published address |
| **Several activity rows per enterprise** (TVA/ONSS duplicates and multiple distinct NACE codes) | Deduplicate the TVA/ONSS rows (1,075 removed) and keep one fact row per enterprise × distinct NACE code; count enterprises with `DISTINCTCOUNT` |
| **Bilingual official names** (99 enterprises with a French and a Dutch name) | Keep the official name (type `001`) consistently so each enterprise has a single name |
| **dbt environment:** a dbt 1.12 beta had polluted the global Python installation | Dedicated project virtual environment `.venv` with pinned dbt-core 1.11.17 and dbt-postgres 1.11.0 |
| **Running the same pipeline repeatedly must not duplicate data** (idempotence) | `src/load.py` truncates the tables before loading (fact first, then dimensions); the ADF Copy activities use a `TRUNCATE` pre-copy script; the Blob upload overwrites existing files |
| **Azure rejected requests because of the PC clock** (requests more than 15 minutes off are refused, as protection against replayed requests) | Synchronise the Windows clock |
| **Azure SQL serverless auto-pause:** the first connection after a pause is slow or times out | Longer connection timeout (`connect_args` timeout of 60 s) and retry once the database has woken up |
| **Azure SQL / Power BI firewall** blocked the connection | Add the client IP to the Azure SQL firewall rules |
| **ADF error `DelimitedTextMoreColumnsThanDefined`** on `dim_enterprise` | pandas escapes quotes inside text by doubling them; the ADF DelimitedText dataset must use **double quote (`"`)** as escape character instead of the default backslash |
| **West Europe refused new customers** | All Azure resources created in **France Central** |
| **Secrets and large files must not reach GitHub** | Credentials and connection strings live in a git-ignored `.env`; `.env.example` documents the variable names; raw and processed CSVs are git-ignored |

## Data limitations

- **Brussels-Capital only:** results cannot be generalised to other Belgian regions.
- **No natural persons:** the 778,126 natural persons registered in the BCE have no published address, so sole proprietors registered as natural persons cannot be assigned to Brussels. The scope covers legal entities and enterprises that do have a registered-office address.
- **Survivorship bias:** the Open Data only contains **active** enterprises, so the start-year trend under-represents older years.
- **Snapshot:** the data describes the situation on 1 December 2026 only.

## Screenshots

| Step | Screenshot |
| --- | --- |
| Power BI report | ![Power BI report](docs/images/powerbi_report.png) |
| Airflow DAG `bce_belgium_pipeline` succeeded | ![Airflow DAG success](docs/images/airflow_dag_success.png) |
| Azure Blob container `bce-processed` with the uploaded CSVs | ![Azure Blob container](docs/images/azure_blob_container_uploaded.png) |
| Azure SQL query editor result | ![Azure SQL query editor](docs/images/azure_sql_query_editor_result.png) |
| ADF Copy activity details for `dim_nace` | ![ADF copy dim_nace](docs/images/adf_copy_dim_nace_details.png) |
| ADF pipeline `pl_copy_all_marts` (ForEach) succeeded | ![ADF ForEach success](docs/images/adf_foreach_all_marts_success.png) |


## Project structure

```
BCE_Belgium_ETL/
├── airflow/              # Dockerfile, docker-compose, DAG bce_belgium_pipeline, dbt_profiles/profiles.yml
├── bce_dbt/              # dbt project: sources, 4 marts in the analytics schema, tests
├── data/
│   ├── raw/              # 7 BCE CSV files (not committed)
│   └── processed/        # 4 star-schema CSVs (not committed)
├── docs/                 # ADF pipeline JSON exports and images/
│   ├── pl_copy_dim_nace.json
│   ├── pl_copy_all_marts.json
│   └── images/           # Screenshots for this README
├── logs/                 # Pipeline and Airflow logs (not committed)
├── powerbi/              # bce_belgium.pbix
├── scripts/              # 01_explore.py, 02_explore_details.py, 03_check_scope.py (EDA)
├── sql/                  # 01_create_tables.sql, 02_checks.sql, 03_analysis.sql
├── src/                  # extract.py, transform.py, pipeline.py, load.py, check_natural_persons.py,
│                         # upload_to_blob.py, azure_sql.py, load_to_azure_sql.py
├── .env.example          # Template of environment variables (no secrets)
├── .gitignore
├── requirements.txt      # Pinned Python dependencies
├── README.md             # English version
└── README.fr.md          # French version
```

## How to run

### 1. Get the data

Register on the [BCE Open Data portal](https://economie.fgov.be/fr/themes/entreprises/banque-carrefour-des/services-pour-tous/reutilisation-de-donnees/banque-carrefour-des-0), download the **Full** file and unzip the CSV files into `data/raw/`.

### 2. Python environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env   # then fill in your own values
```

`.env` holds the PostgreSQL settings (`DB_*`) and, for the Azure steps, `AZURE_STORAGE_CONNECTION_STRING` and the Azure SQL credentials. Never commit `.env`.
Azure SQL variables: `AZURE_SQL_SERVER`, `AZURE_SQL_DATABASE`, `AZURE_SQL_USER`, `AZURE_SQL_PASSWORD`.

### 3. Local pipeline (Python → PostgreSQL)

Start the PostgreSQL container, create the database `bce_belgium` and the tables:

```powershell
docker start retail_postgres_dw
docker exec -i retail_postgres_dw psql -U retail_user -d bce_belgium -f - < sql/01_create_tables.sql
python src/pipeline.py    # extract + transform -> data/processed/ (about 63 s)
python src/load.py        # load the 4 CSVs into PostgreSQL (about 4 s)
```

Then run the checks and the business queries in `sql/02_checks.sql` and `sql/03_analysis.sql`.

### 4. dbt

```powershell
cd bce_dbt
dbt run
dbt test
```

### 5. Airflow (optional, runs steps 3 and 4)

```powershell
cd airflow
docker compose up --build
```

Open http://127.0.0.1:8080 and trigger the DAG `bce_belgium_pipeline` (`extract_transform` → `load_to_postgres` → `dbt_run` → `dbt_test`; about 2 min 43 s on the first successful run).

### 6. Azure (optional)

```powershell
python src/upload_to_blob.py      # 4 CSVs -> container bce-processed
python src/load_to_azure_sql.py   # 4 tables -> Azure SQL
```

Then run the ADF pipeline `pl_copy_all_marts` (published without a trigger) to copy the Blob CSVs into the `dbo.adf_*` tables. The pipeline definitions are exported as JSON in `docs/`.

### 7. Power BI

Open `powerbi/bce_belgium.pbix`. The report imports from Azure SQL; if the Azure resources have been deleted, point the source to the local PostgreSQL database `bce_belgium` instead.

## Cost note

The Azure resources (resource group `rg-bce-belgium`: storage account, Azure SQL serverless database and Data Factory) were created on an Azure free account with a 10 USD monthly budget and alerts, and the ADF pipelines have no trigger. **They are deleted after the demo**, so the cloud steps may not be reproducible as-is; the pipeline definitions remain available as JSON in `docs/`.

## Author

**Ahmed Alami Marrouni** — Data Engineer / Data Analyst  
GitHub: [Ilyass-alami-data](https://github.com/Ilyass-alami-data) · LinkedIn: [ahmed-iliass-alami-marrouni](https://www.linkedin.com/in/ahmed-iliass-alami-marrouni)

Data source: Crossroads Bank for Enterprises (BCE/KBO) Open Data, FPS Economy, Belgium.
