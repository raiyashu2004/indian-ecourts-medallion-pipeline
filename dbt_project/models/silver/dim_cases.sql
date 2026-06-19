{{ config(materialized='table', schema='silver') }}

WITH snapshot_data AS (
    SELECT * FROM {{ ref('cases_snapshot') }}
),
court_mapping AS (
    SELECT * FROM {{ ref('court_name_aliases') }}
)

SELECT
    s.dbt_scd_id as case_surrogate_key,
    s.cnr_number,
    s.case_type,
    s.filing_date,
    s.current_status,
    s.petitioner,
    s.respondent,
    c.court_id,
    s.dbt_valid_from as valid_from,
    s.dbt_valid_to as valid_to,
    CASE WHEN s.dbt_valid_to IS NULL THEN TRUE ELSE FALSE END as is_current,
    s.ingestion_timestamp as ingested_at
FROM snapshot_data s
LEFT JOIN court_mapping c ON s.court_name = c.raw_court_name
