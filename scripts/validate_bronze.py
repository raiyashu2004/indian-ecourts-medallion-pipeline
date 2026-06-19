import os
import datetime
import pandas as pd
import great_expectations as gx

BRONZE_CASES_DIR = os.path.join(os.path.dirname(__file__), '..', 'data', 'bronze', 'raw_cases')
BRONZE_AGG_DIR = os.path.join(os.path.dirname(__file__), '..', 'data', 'bronze', 'raw_pendency_agg')

def validate_cases_schema():
    """
    Validates that the latest Bronze Parquet file for cases matches the expected schema.
    """
    today = datetime.datetime.now().strftime('%Y-%m-%d')
    file_path = os.path.join(BRONZE_CASES_DIR, f"ingestion_date={today}", f"raw_cases_{today}.parquet")
    
    if not os.path.exists(file_path):
        print(f"Skipping validation. No cases data for {today}.")
        return

    df = pd.read_parquet(file_path)
    context = gx.get_context(mode="ephemeral")
    validator = context.sources.pandas_default.read_dataframe(df)

    # Schema Expectations
    validator.expect_column_to_exist("cnr_number")
    validator.expect_column_to_exist("current_status")
    validator.expect_column_values_to_not_be_null("cnr_number")
    
    results = validator.save_expectation_suite()
    validation_result = validator.validate()
    
    if not validation_result["success"]:
        raise ValueError(f"Data Quality Validation Failed for Bronze Cases: {validation_result}")
    print("Great Expectations: Bronze Cases schema validation passed.")

def validate_agg_schema():
    """
    Validates that the latest Bronze Parquet file for NJDG aggregates matches the expected schema.
    """
    today = datetime.datetime.now().strftime('%Y-%m-%d')
    file_path = os.path.join(BRONZE_AGG_DIR, f"ingestion_date={today}", f"njdg_states_agg_{today}.parquet")
    
    if not os.path.exists(file_path):
        print(f"Skipping validation. No agg data for {today}.")
        return

    df = pd.read_parquet(file_path)
    context = gx.get_context(mode="ephemeral")
    validator = context.sources.pandas_default.read_dataframe(df)

    validator.expect_column_to_exist("state_code")
    validator.expect_column_to_exist("state_name")
    validator.expect_column_values_to_not_be_null("state_code")
    
    validation_result = validator.validate()
    
    if not validation_result["success"]:
        raise ValueError(f"Data Quality Validation Failed for Bronze Aggregates: {validation_result}")
    print("Great Expectations: Bronze Aggregates schema validation passed.")

if __name__ == "__main__":
    print("Starting Bronze Layer Data Quality Validation...")
    validate_cases_schema()
    validate_agg_schema()
    print("Data Quality Validation Completed.")
