import os
import json
import yaml
import requests
from datetime import datetime 


with open("C:/Users/sinha/OneDrive/Desktop/_Hub/college/projects/de/air_api/config/config.yaml",'r') as file:
    config = yaml.safe_load(file)
api=config['api']['key']
base_url=config['api']['base_url']

def extract():
    header={ "X-API-KEY": api, "accept":"application/json"}
    root=r"C:/Users/sinha/OneDrive/Desktop/_Hub/college/projects/de/air_api"
    

    def save(data, endfile):
        now=datetime.now()
        date=now.strftime("%Y-%m-%d")
        time = now.strftime("%H%M%S")
        path=os.path.join(root,"data","bronze",endfile,date)
        os.makedirs(path,exist_ok=True)

        file_name= f"{endfile}_{date}_{time}.json"
        full_path=os.path.join(path,file_name)
        

        with open(full_path, "w") as json_file:
            json.dump(data,json_file, indent=4)


    #location
    url = f"{base_url}/locations"
    print(f"Fetching data from: {url}")
    response = requests.get(url, headers=header)
    response.raise_for_status()
    data = response.json()
    save(data, "locations")


    #paramerters
    parameter_url = f"{base_url}/parameters"
    print(f"Fetching data from: {parameter_url}")
    paramete_res = requests.get(parameter_url, headers=header)
    paramete_res.raise_for_status()
    parameter_data = paramete_res.json()
    save(parameter_data, "parameters")


    sensors=[]
    for i in data.get("results", []):
        location_id = i.get("id")
        for sensor in i.get("sensors", []):
            sensor["location_id"] = location_id
            sensors.append(sensor)
    save({"results": sensors},"sensors")

    latest = []
    for i in data.get("results", []):
        location_id = i.get("id")
        latest_url = f"{base_url}/locations/{location_id}/latest"

        try:
            response_latest = requests.get(latest_url, headers=header)
            if response_latest.status_code == 200:
                latest.extend(response_latest.json().get("results", []))
        except:
            pass
    save({"results":latest}, "latest")
        
        


if __name__=="__main__":
    extract()
    print("done")
