import os
import yaml
import pandas as pd
from sqlalchemy import create_engine
import urllib.parse

root_dir = r"C:/Users/sinha/OneDrive/Desktop/_Hub/college/projects/de/air_api"
conf_file = os.path.join(root_dir, "config", "config.yaml")
with open(conf_file, 'r') as f:
    cfg = yaml.safe_load(f)

db = cfg['database']
usr = db['user']
pswd = db['password']
h = db['host']
dbn = db['db_name']

def load():
    print("starting Gold Layer")
    pswd_ = urllib.parse.quote_plus(pswd)
    conn_str = f"mysql+pymysql://{usr}:{pswd_}@{h}/{dbn}"
    
    eng = create_engine(conn_str)
    silver = os.path.join(root_dir, "data", "silver")
    tables = {
        'locations': 'locations.parquet',
        'parameters': 'parameters.parquet',
        'sensors': 'sensors.parquet',
        'latest_measurements': 'latest_measurements.parquet'
    }

    for tbl, fname in tables.items():
        curr_file = os.path.join(silver, fname)
        
        if os.path.exists(curr_file):
            data = pd.read_parquet(curr_file)
            data.to_sql(name=tbl, con=eng, if_exists='replace', index=False)
            print(f"loaded {len(data)} rows into {tbl}")
        else:
            print(f"Could not find {fname} in Silver folder.")
            
    print("\nloading done. ")

if __name__ == '__main__':
    load()


    