import os

import pandas as pd
# from ydata_profiling import ProfileReport
# Create folder if it doesn't exist
import requests
# import matplotlib.pyplot as plt    
print("data/raw")
os.makedirs("data/raw", exist_ok=True)
from logs.etl_log import logger



 
def read_knmi_raw_csv_into_df(filepath: str) -> pd.DataFrame:
    # Read all lines
    with open(filepath, 'r') as f:
        lines = f.readlines()

    # Extract the last line that starts with '#'
    header_line = None
    for line in reversed(lines):
        if line.startswith('#'):
            header_line = line
            break

    # Clean and split column names
    columns = [col.strip().strip('#').strip() for col in header_line.split(',')]

    # Find which line number data actually starts at
    data_start_index = len(lines) - lines[::-1].index(header_line)  # position after header

    # Read CSV again, skipping all lines before data
    df = pd.read_csv(
        filepath,
        skiprows=data_start_index,
        names=columns
    )
    return df

    
       
        

def extract_knmi(station_id: list, start_date: str, end_date: str) -> pd.DataFrame:
    
    try:
        logger.info(f"Starting extraction for stations {station_id} from {start_date} to {end_date}")

        df_final = pd.DataFrame()

        for i in station_id:
            url = f"https://www.daggegevens.knmi.nl/klimatologie/uurgegevens?stns={i}&start={start_date.replace('-','')}&end={end_date.replace('-','')}"
            logger.info(f"Requesting data for station {i} from URL: {url}")


            response = requests.get(url)
            file_path = f"data/raw/{i}_{start_date}_{end_date}.csv"

            if response.status_code == 200:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(response.text)
                logger.info(f"Saved raw CSV file to {file_path}")
            else:
                logger.error(f"Failed to download data for station {i}. Status code: {response.status_code}")
                continue

            df_temp = read_knmi_raw_csv_into_df(file_path)
            logger.info(f"Read raw CSV into dataframe for station {i}, shape: {df_temp.shape}")

            df_final = pd.concat([df_final, df_temp], ignore_index=True)

            

        logger.info(f"Extraction complete. Final dataframe shape: {df_final.shape}")
    except Exception as e:
                logger.exception(f"Error while extracting data : {e} ")
                raise e
    return df_final
