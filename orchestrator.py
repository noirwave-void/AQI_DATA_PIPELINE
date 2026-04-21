from bronze.extract import extract
from silver.clean import (
    transform_locations,
    transform_parameters,
    transform_sensors,
    transform_latest
)
from gold.load import load

def run_pipeline():
    print("pipeline started")

    try:
        print("\nrunnign bronze")
        extract()
    except Exception as e:
        print("failed:", e)
        return

    try:
        print("\nrunnigng silver")
        transform_locations()
        transform_parameters()
        transform_sensors()
        transform_latest()
    except Exception as e:
        print("silver failed:", e)
        return

    try:
        print("\nrunning gold")
        load()
    except Exception as e:
        print("gold failed:", e)
        return

    print("\npipeline completed successfully")

if __name__ == "__main__":
    run_pipeline()