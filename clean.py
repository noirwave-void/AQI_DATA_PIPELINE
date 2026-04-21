import os
import glob
import json
import pandas as pd
from datetime import datetime

root = r"C:/Users/sinha/OneDrive/Desktop/_Hub/college/projects/de/air_api"

def get_latest_file(endpoint):
    folder = os.path.join(root, "data", "bronze", endpoint)
    files = glob.glob(os.path.join(folder, "**", "*.json"), recursive=True)
    if not files:
        return None
    return max(files, key=os.path.getctime)

def ensure_dir(path):
    if not os.path.exists(path):
        os.makedirs(path)

def transform_locations():
    file_path = get_latest_file("locations")
    if not file_path:
        return None

    with open(file_path, "r") as f:
        data = json.load(f)

    df = pd.json_normalize(data.get("results", []))
    if df.empty:
        return None

    df.columns = [c.replace(".", "_").lower() for c in df.columns]

    if "id" in df.columns:
        df = df.drop_duplicates(subset=["id"]).rename(columns={"id": "location_id"})

    df = df.drop(columns=["sensors", "instruments"], errors="ignore")

    df = df.convert_dtypes()

    silver_dir = os.path.join(root, "data", "silver")
    ensure_dir(silver_dir)

    df.to_parquet(os.path.join(silver_dir, "locations.parquet"), index=False, engine="pyarrow")
    return df

def transform_sensors():
    file_path = get_latest_file("locations")
    if not file_path:
        return None

    with open(file_path, "r") as f:
        data = json.load(f)

    rows = []

    for loc in data.get("results", []):
        loc_id = loc.get("id")

        for s in loc.get("sensors", []):
            param = s.get("parameter", {})
            rows.append({
                "location_id": loc_id,
                "sensor_id": s.get("id"),
                "sensor_name": s.get("name"),
                "parameter_name": param.get("name"),
                "unit": param.get("units")
            })

    df = pd.DataFrame(rows)
    if df.empty:
        return None

    df = df.drop_duplicates(subset=["sensor_id"])
    df = df.convert_dtypes()

    silver_dir = os.path.join(root, "data", "silver")
    ensure_dir(silver_dir)

    df.to_parquet(os.path.join(silver_dir, "sensors.parquet"), index=False, engine="pyarrow")
    return df

def transform_parameters():
    file_path = get_latest_file("parameters")
    if not file_path:
        return None

    with open(file_path, "r") as f:
        data = json.load(f)

    df = pd.json_normalize(data.get("results", []))
    if df.empty:
        return None

    df.columns = [c.replace(".", "_").lower() for c in df.columns]

    if "id" in df.columns:
        df = df.drop_duplicates(subset=["id"]).rename(columns={"id": "parameter_id"})

    df = df.convert_dtypes()

    silver_dir = os.path.join(root, "data", "silver")
    ensure_dir(silver_dir)

    df.to_parquet(os.path.join(silver_dir, "parameters.parquet"), index=False, engine="pyarrow")
    return df

def transform_latest():
    file_path = get_latest_file("latest")
    if not file_path:
        return None

    with open(file_path, "r") as f:
        data = json.load(f)

    df = pd.json_normalize(data.get("results", []))
    if df.empty:
        return None

    df.columns = [c.replace(".", "_").lower() for c in df.columns]

    if "value" in df.columns:
        df["value"] = pd.to_numeric(df["value"], errors="coerce")
        df = df.dropna(subset=["value"])

    df["load_timestamp"] = datetime.now()

    df = df.convert_dtypes()

    s_dir = os.path.join(root, "data", "silver")
    ensure_dir(s_dir)

    df.to_parquet(os.path.join(s_dir, "latest_measurements.parquet"), index=False, engine="pyarrow")
    return df

if __name__ == "__main__":
    print("starting silver")

    transform_locations()
    transform_parameters()
    transform_sensors()
    transform_latest()

    print("done")