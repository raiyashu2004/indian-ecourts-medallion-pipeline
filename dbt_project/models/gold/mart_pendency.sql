{{ config(materialized='table', schema='gold') }}

WITH current_cases AS (
    SELECT
        c.cnr_number,
        c.case_type,
        c.filing_date,
        c.court_id,
        c.current_status,
        EXTRACT(YEAR FROM c.filing_date) AS filing_year,
        DATE_DIFF('day', c.filing_date, CURRENT_DATE) AS days_pending
    FROM {{ ref('dim_cases') }} c
    WHERE c.is_current = TRUE
      AND c.current_status != 'Disposed' -- Assuming disposed aren't pending
)

SELECT
    cc.court_id,
    dc.court_name,
    cc.case_type,
    cc.filing_year,
    COUNT(cc.cnr_number) AS total_pending_cases,
    AVG(cc.days_pending) AS avg_days_pending,
    MAX(cc.days_pending) AS max_days_pending
FROM current_cases cc
LEFT JOIN {{ ref('dim_courts') }} dc
    ON cc.court_id = dc.court_id
GROUP BY 1, 2, 3, 4
