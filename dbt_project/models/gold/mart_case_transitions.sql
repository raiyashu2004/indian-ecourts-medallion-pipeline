{{ config(materialized='table', schema='gold') }}

WITH status_history AS (
    SELECT
        cnr_number,
        court_id,
        current_status AS status,
        valid_from,
        valid_to,
        LEAD(current_status) OVER (PARTITION BY cnr_number ORDER BY valid_from) AS next_status,
        LEAD(valid_from) OVER (PARTITION BY cnr_number ORDER BY valid_from) AS transition_date
    FROM {{ ref('dim_cases') }}
),
transitions AS (
    SELECT
        cnr_number,
        court_id,
        status AS from_status,
        next_status AS to_status,
        transition_date,
        EXTRACT(YEAR FROM transition_date) AS transition_year,
        EXTRACT(MONTH FROM transition_date) AS transition_month
    FROM status_history
    WHERE next_status IS NOT NULL
      AND status != next_status
)

SELECT
    court_id,
    from_status,
    to_status,
    transition_year,
    transition_month,
    COUNT(cnr_number) AS transition_count
FROM transitions
GROUP BY 1, 2, 3, 4, 5
