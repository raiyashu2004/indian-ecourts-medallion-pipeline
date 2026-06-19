import os
import time
import datetime
import random
import pandas as pd

# Bronze Directory Configuration
BRONZE_DIR = os.path.join(os.path.dirname(__file__), '..', 'data', 'bronze', 'raw_cases')

def generate_mock_delhi_cases(num_cases):
    """
    Generates a realistic batch of mock pending cases for Delhi High Court.
    """
    print(f"Simulating scraping of {num_cases} cases from Delhi High Court...")
    cases = []
    
    case_types = ['Writ Petition', 'Criminal Appeal', 'Bail Application', 'Civil Suit']
    statuses = ['Pending', 'Pending', 'Pending', 'Admitted']
    
    for i in range(num_cases):
        # Generate realistic past filing dates between 2018 and 2024
        days_ago = random.randint(10, 2000)
        filing_date = (datetime.datetime.now() - datetime.timedelta(days=days_ago)).strftime('%Y-%m-%d')
        
        cnr_number = f"DLHC01{random.randint(100000, 999999)}20{random.randint(18, 24)}"
        
        cases.append({
            'cnr_number': cnr_number,
            'case_type': random.choice(case_types),
            'filing_date': filing_date,
            'current_status': random.choice(statuses),
            'petitioner': f"Citizen {random.randint(100, 999)}",
            'respondent': 'State of Delhi',
            'court_name': 'Delhi High Court',
            'next_hearing_date': '2024-11-20',
            'last_hearing_date': '2024-05-15',
            'ingestion_timestamp': datetime.datetime.now().isoformat()
        })
        
    return cases

def save_to_bronze(data_list, entity_name):
    """
    Saves the scraped case data to the Bronze layer in Parquet format.
    """
    today = datetime.datetime.now().strftime('%Y-%m-%d')
    partition_dir = os.path.join(BRONZE_DIR, f"ingestion_date={today}")
    os.makedirs(partition_dir, exist_ok=True)
    
    df = pd.DataFrame(data_list)
    file_path = os.path.join(partition_dir, f"{entity_name}_{today}.parquet")
    
    # Append if exists
    if os.path.exists(file_path):
        existing_df = pd.read_parquet(file_path)
        df = pd.concat([existing_df, df], ignore_index=True)
        
    df.to_parquet(file_path, index=False)
    print(f"Successfully saved {len(data_list)} new cases to {file_path}")

def run():
    print("Starting eCourts Simulated Batch Scraper...")
    # Simulate a scrape of 1,500 pending cases from Delhi High Court
    mock_cases = generate_mock_delhi_cases(1500)
    save_to_bronze(mock_cases, 'raw_cases')
    print("eCourts Scraper completed.")

if __name__ == "__main__":
    run()
