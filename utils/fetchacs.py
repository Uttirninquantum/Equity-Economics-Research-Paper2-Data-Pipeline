import requests
import pandas as pd
from concurrent.futures import ThreadPoolExecutor, as_completed

API_KEY = "cca8f1664dfe5fb5296b9d21c7e2bf261759863a"
BASE_URL = "https://api.census.gov/data/2024/acs/acs5/pums"

# Variables you want
variables = [
    "PWGTP","HINS4","ADJINC","NWAB","ESP","NWLA",
    "NWAV","NWLK","NWRE","SCHL","OCPIP","FINCP",
    "HINCP","OIP","PAP","PINCP","SSIP","SSP",
    "WAGP","INTP","SEMP","GRPIP"
]


states = [f"{i:02d}" for i in range(1, 57)]

def fetch_state(state):
    url = f"{BASE_URL}?get={','.join(variables)}&for=state:{state}&key={API_KEY}"
    resp = requests.get(url, timeout=60)
    resp.raise_for_status()
    data = resp.json()
    df = pd.DataFrame(data[1:], columns=data[0])
    print(f"Finished state {state} with {len(df)} rows")
    return df

all_data = []


with ThreadPoolExecutor(max_workers=8) as executor:
    futures = {executor.submit(fetch_state, state): state for state in states}
    for future in as_completed(futures):
        try:
            df = future.result()
            all_data.append(df)
        except Exception as e:
            print(f"Error fetching state {futures[future]}: {e}")


final_df = pd.concat(all_data, ignore_index=True)

final_df.to_csv("acs5_pums.csv", index=False)
print("Saved acs5_pums.csv")
