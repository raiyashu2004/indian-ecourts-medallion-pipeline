{{ config(materialized='table', schema='gold') }}

WITH cases_filed AS (
    SELECT
        court_id,
        EXTRACT(YEAR FROM filing_date) AS period_year,
        EXTRACT(MONTH FROM filing_date) AS period_month,
        COUNT(cnr_number) AS cases_instituted
    FROM {{ ref('dim_cases') }}
    GROUP BY 1, 2, 3
),
-- Cases disposed means they transitioned to 'Disposed' status
cases_disposed AS (
    SELECT
        court_id,
        transition_year AS period_year,
        transition_month AS period_month,
        SUM(transition_count) AS cases_disposed
    FROM {{ ref('mart_case_transitions') }}
    WHERE to_status = 'Disposed'
    GROUP BY 1, 2, 3
),
periods AS (
    SELECT DISTINCT court_id, period_year, period_month FROM cases_filed
    UNION
    SELECT DISTINCT court_id, period_year, period_month FROM cases_disposed
)

SELECT
    p.court_id,
    c.district,
    c.state,
    p.period_year,
    p.period_month,
    COALESCE(f.cases_instituted, 0) AS cases_instituted,
    COALESCE(d.cases_disposed, 0) AS cases_disposed,
    CASE 
        WHEN COALESCE(f.cases_instituted, 0) = 0 THEN NULL 
        ELSE CAST(COALESCE(d.cases_disposed, 0) AS FLOAT) / f.cases_instituted 
    END AS clearance_ratio
FROM periods p
LEFT JOIN cases_filed f 
    ON p.court_id = f.court_id 
    AND p.period_year = f.period_year 
    AND p.period_month = f.period_month
LEFT JOIN cases_disposed d 
    ON p.court_id = d.court_id 
    AND p.period_year = d.period_year 
    AND p.period_month = d.period_month
LEFT JOIN {{ ref('dim_courts') }} c
    ON p.court_id = c.court_id
