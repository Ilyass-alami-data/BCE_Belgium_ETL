-- Row count per table, to confirm the load from PostgreSQL's side
SELECT 'dim_location' AS table_name, COUNT(*) AS row_count FROM dim_location
UNION ALL
SELECT 'dim_nace', COUNT(*) FROM dim_nace
UNION ALL
SELECT 'dim_enterprise', COUNT(*) FROM dim_enterprise
UNION ALL
SELECT 'fact_enterprise_activity', COUNT(*) FROM fact_enterprise_activity;