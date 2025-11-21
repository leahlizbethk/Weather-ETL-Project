import os
import pandas as pd
import requests
# import matplotlib.pyplot as plt  
from logs.etl_log import logger

def transform_data(df_final: pd.DataFrame, station_id: list, start_date: str, end_date: str) -> pd.DataFrame:
    try:    
        logger.info("Starting transformation step")
        logger.info(f"Input dataframe shape: {df_final.shape}")

        df_final.rename(columns={
            "STN": "Station_ID",
            "YYYYMMDD": "Date",
            "HH": "Hour",
            "DD": "Wind_Direction",
            "FH": "Wind_Speed_10min_avg",
            "FF": "Wind_Speed_hourly_avg",
            "FX": "Max_Wind_Speed",
            "T": "Temperature_Celsius",
            "T10N": "Min_Temp_10cm",
            "TD": "Dew_Point_Temp",
            "SQ": "Sunshine_Duration",
            "Q": "Global_Radiation",
            "DR": "Precipitation_Duration",
            "RH": "Precipitation_Hourly",
            "P": "Air_Pressure",
            "VV": "Visibility",
            "N": "Cloud_Cover",
            "U": "Cloud_Base_Height",
            "WW": "Weather_Code",
            "IX": "Weather_Index",
            "M": "Measurement_Flag",
            "R": "Rain_Flag",
            "S": "Snow_Flag",
            "O": "Other_Flag",
            "Y": "Year_Flag"
        }, inplace=True)

        logger.info("Columns renamed successfully")


        df_final['datetime'] = pd.to_datetime(df_final.Date, format='%Y%m%d')+ pd.to_timedelta(df_final.Hour.astype(int), unit='h')
        df_final.set_index('datetime', inplace=True)
        

        
        df_final['datetime'] = pd.to_datetime(df_final.Date, format='%Y%m%d') + pd.to_timedelta(df_final.Hour.astype(int), unit='h')
        logger.info("Datetime column created successfully")
        
                        
        df_final = df_final.drop(["Date","Hour"], axis=1)
        logger.info("Datetime set as index & Date/Hour columns dropped")



        def spell_compute_list(input_lst:list) -> list:

            tempvar=0

            temp=0
            lst=[]
            for i in input_lst:
                if i==1:
                    tempvar+=1
                    temp=tempvar
                    
                else:
                    temp=tempvar
                    tempvar=0
                lst.append(tempvar)
            return lst   



        #########
        # final=pd.DataFrame(index=df_final.index.unique())
        temp_df=pd.DataFrame()
        temp_df1=pd.DataFrame(index=df_final.index.unique())




        for i in station_id:

            temp_df1=pd.DataFrame(index=df_final.index.unique())
            df_temp = df_final[df_final['Station_ID'] == i]
            temp_df1["Station_Id"] =i

            temp_df1["Rolling_Mean"]=df_temp['Precipitation_Duration'].rolling(window=5).mean()
        
            df_temp["Rain_occurance_flag"]=(df_temp["Precipitation_Hourly"]>0).astype(int)
        
            #%%                                                                        
        
            temp_df1["WetSpell"]= spell_compute_list(df_temp["Rain_occurance_flag"].tolist())
            logger.info(f"Spell computations completed for iteration of {i} for Wetspell ")
                                                                                    
            df_temp["Dry_flag"]=(df_temp["Precipitation_Hourly"]==0).astype(int)
            
            temp_df1["DrySpell"]= spell_compute_list(df_temp["Dry_flag"].tolist())
            logger.info(f"Spell computations completed for iteration of {i} for Dryspell ")

            if len(temp_df)>1:
                temp_df = pd.concat([temp_df, temp_df1])
            else:
                temp_df = temp_df1
            del temp_df1
            
        for i in station_id:   
            output_file=f"data/processed/{i}_{start_date}_{end_date}.csv"
            temp_df.to_csv(output_file)
            logger.info(f"station {i} csv successfully in processed folder")
        # temp=temp_df.loc[temp_df['Station_Id'] == station_id[0],['Station_Id',"Rolling_Mean"]]
        logger.info(f"Transformation complete. Output dataframe shape: {temp_df.shape}")
    except Exception as e:
            logger.exception(f"Error while Doing Transformation : {e}")
            raise e   
    return temp_df



