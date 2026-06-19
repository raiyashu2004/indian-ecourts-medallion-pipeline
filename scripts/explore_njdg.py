import requests
from bs4 import BeautifulSoup

def explore_njdg_hierarchy():
    """
    A short script to map the NJDG dashboard hierarchy.
    """
    url = "https://njdg.ecourts.gov.in/njdgnew/index.php"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        print("Successfully fetched NJDG homepage.")
        
        # Look for state selection dropdowns or links
        # This will need to be adapted based on the actual HTML structure
        state_links = soup.find_all('a', href=True)
        print(f"Found {len(state_links)} links on the page.")
        
        # Example logic to find state drop downs (assuming standard select or list)
        selects = soup.find_all('select')
        for select in selects:
            print(f"Dropdown found: id={select.get('id')}, name={select.get('name')}")
            options = select.find_all('option')
            print(f"  - Contains {len(options)} options")
            if options:
                print(f"  - First few options: {[o.text.strip() for o in options[:3]]}")
                
    except Exception as e:
        print(f"Error connecting to NJDG: {e}")

if __name__ == "__main__":
    explore_njdg_hierarchy()
