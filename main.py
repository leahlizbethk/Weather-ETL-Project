from ETL.extract_knmi import extract_knmi
from ETL.transform_data import *
from ETL.loading import loading_data
from logs.etl_log import logger

if __name__ == "__main__":
    station_id = [240,260,270,280]
    start_date = "2023-01-01"
    end_date = "2024-12-31"
    logger.info("Starting ETL Project")
    ext=extract_knmi(station_id,start_date,end_date)
    print(ext)
    df_final=ext
    # print(df_final)
    trf=transform_data(df_final,station_id,start_date,end_date)
    print(trf)
    loading=loading_data(trf)
    logger.info("Extraction and tranformation successful")