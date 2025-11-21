
import os
import pandas as pd


def loading_data(trf):
    # Load CSV with datetime index
    # df = pd.read_csv(
    #     r"C:\Users\l.kurian\Desktop\WeatherETL\Data\Processed\knmi_cleaned.csv",
    #     index_col=0,
    #     parse_dates=True
    # )
    df=trf

    year_list = df.index.year.unique().tolist()
    month_list = df.index.month.unique().tolist()

    print("Years found:", year_list)
    print("Months found:", month_list)

    #%%
    base_folder = r"C:\Users\l.kurian\Desktop\WeatherETL\Data\Final"
    os.makedirs(base_folder, exist_ok=True)




    for year in year_list:

        
        year_folder = os.path.join(base_folder, f"year_{year}")
        os.makedirs(year_folder, exist_ok=True)

        
        df_year = df[df.index.year == year]
        

        #print(df[df.index.year == year].unique)


        for month in month_list:

            
            df_month = df_year[df_year.index.month == month]
            #print(f"Month: {df_month}")
            
            if df_month.empty:
                continue

            month_folder = os.path.join(year_folder, f"month_{month}")
            os.makedirs(month_folder, exist_ok=True)

            save_path = os.path.join(month_folder, f"month_{month}.parquet")
            df_month.to_parquet(save_path)


            print(f"Saved: {save_path}")