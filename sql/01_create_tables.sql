-- Drop tables if they already exist (fact first, because it depends on the dimensions)
DROP TABLE IF EXISTS fact_enterprise_activity;
DROP TABLE IF EXISTS dim_enterprise;
DROP TABLE IF EXISTS dim_nace;
DROP TABLE IF EXISTS dim_location;

-- Dimension: Brussels locations
CREATE TABLE dim_location (
   zipcode VARCHAR(4) PRIMARY KEY,
   municipality_fr VARCHAR(100) NOT NULL,
   region VARCHAR(50) NOT NULL
);

-- Dimension: NACE 2025 business activities
CREATE TABLE dim_nace (
  nace_code VARCHAR(10) PRIMARY KEY,
  nace_label_fr VARCHAR(255) NOT NULL,
  division_code VARCHAR(2) NOT NULL,
  sector VARCHAR(20) NOT NULL
);

-- Dimension: enterprises
CREATE TABLE dim_enterprise (
  enterprise_number VARCHAR(12) PRIMARY KEY,
  company_name VARCHAR(255) NOT NULL,
  enterprose_type VARCHAR(50),
  juridical_form VARCHAR(255) NOT NULL,
  start_date  DATE,
  start_year INTEGER
);


-- Fact table: links each enterprise to its location and NACE activity
CREATE TABLE fact_enterprise_activity (
 enterprise_number VARCHAR(12) NOT NULL REFERENCES dim_enterprise (enterprise_number),
 zipcode VARCHAR(4) NOT NULL REFERENCES dim_location (zipcode),
 nace_code  VARCHAR(10) NOT NULL REFERENCES dim_nace (nace_code),
 PRIMARY KEY (enterprise_number, nace_code)
); 