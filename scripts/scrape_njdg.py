import os
import datetime
import pandas as pd
import requests
from bs4 import BeautifulSoup
import boto3
from io import BytesIO

# S3 configuration (Using local endpoint or mocked for now, as S3 will be configured later)
# For the local portfolio, we can save to local Bronze first, then upload to S3.
BRONZE_DIR = os.path.join(os.path.dirname(__file__), '..', 'data', 'bronze', 'raw_pendency_agg')

def get_njdg_states():
    """
    Scrapes the NJDG dashboard to get the list of states.
    In a full implementation, this would iterate through states to get pendency numbers.
    """
    url = "https://njdg.ecourts.gov.in/njdgnew/index.php"
    headers = {"User-Agent": "Mozilla/5.0"}
    
    response = requests.get(url, headers=headers, verify=False)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, 'html.parser')
    
    states = []
    state_dropdown = soup.find('select', id='state_code')
    if state_dropdown:
        for option in state_dropdown.find_all('option'):
            if option.get('value'):  # Skip 'Select State'
                states.append({
                    'state_code': option.get('value'),
                    'state_name': option.text.strip(),
                    'source_url': url,
                    'ingestion_timestamp': datetime.datetime.now().isoformat()
                })
    return states

def save_to_bronze(data, entity_name):
    """
    Saves the scraped data to the Bronze layer in Parquet format, partitioned by date.
    """
    today = datetime.datetime.now().strftime('%Y-%m-%d')
    partition_dir = os.path.join(BRONZE_DIR, f"ingestion_date={today}")
    os.makedirs(partition_dir, exist_ok=True)
    
    df = pd.DataFrame(data)
    file_path = os.path.join(partition_dir, f"{entity_name}_{today}.parquet")
    df.to_parquet(file_path, index=False)
    print(f"Saved {len(df)} records to {file_path}")

def run():
    print("Starting NJDG Bronze Ingestion...")
    states_data = get_njdg_states()
    if states_data:
        save_to_bronze(states_data, 'njdg_states_agg')
    print("NJDG Bronze Ingestion completed.")

if __name__ == "__main__":
    run()
