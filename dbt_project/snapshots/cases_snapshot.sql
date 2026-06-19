{% snapshot cases_snapshot %}

  {{
    config(
      unique_key='cnr_number',
      strategy='check',
      check_cols=['current_status', 'next_hearing_date', 'last_hearing_date'],
      target_schema='silver'
    )
  }}

  SELECT 
    cnr_number,
    case_type,
    CAST(filing_date AS DATE) as filing_date,
    current_status,
    petitioner,
    respondent,
    court_name,
    CAST(next_hearing_date AS DATE) as next_hearing_date,
    CAST(last_hearing_date AS DATE) as last_hearing_date,
    ingestion_timestamp
  FROM read_parquet('../data/bronze/raw_cases/*/*.parquet')
  QUALIFY ROW_NUMBER() OVER (PARTITION BY cnr_number ORDER BY ingestion_timestamp DESC) = 1

{% endsnapshot %}
