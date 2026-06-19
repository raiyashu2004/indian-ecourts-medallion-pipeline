{{ config(materialized='table', schema='silver') }}

WITH court_mapping AS (
    SELECT * FROM {{ ref('court_name_aliases') }}
)

SELECT DISTINCT
    court_id,
    canonical_court_name as court_name,
    district,
    state
FROM court_mapping
