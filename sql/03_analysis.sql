-- Q1: Which municipalities have the most enterprises?
SELECT
  l.municipality_fr,
  l.region,
  COUNT(DISTINCT f.enterprise_number) AS nb_enterprises
FROM fact_enterprise_activity AS f 
JOIN dim_location AS l 
    ON f.zipcode = l.zipcode
GROUP BY l.municipality_fr, l.region
ORDER BY nb_enterprises DESC
LIMIT 10;     

-- Check: how many zipcodes per region in our dataset?
SELECT region, COUNT(*) AS nb_zipcodes
FROM dim_location
GROUP BY region;

-- Q2: Natural persons vs legal entities
SELECT 
  enterprise_type,
  COUNT(*) AS nb_enterprises,
  ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct
FROM dim_enterprise
GROUP BY enterprise_type
ORDER BY nb_enterprises DESC;  

-- Q3: Top 10 NACE activities by number of enterprises
SELECT
    n.sector,
    n.nace_code,
    n.nace_label_fr,
    COUNT(DISTINCT f.enterprise_number) AS nb_enterprises
FROM fact_enterprise_activity AS f
JOIN dim_nace AS n
    ON f.nace_code = n.nace_code
GROUP BY n.sector, n.nace_code, n.nace_label_fr
ORDER BY nb_enterprises DESC
LIMIT 10;

-- Q4: Number of enterprises created per year (since 2010)
SELECT
  start_year,
  COUNT(*) AS nb_created
FROM dim_enterprise
WHERE start_year >= 2010
GROUP BY start_year
ORDER BY start_year;  