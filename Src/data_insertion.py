import pandas as pd
import mysql.connector
from sqlalchemy import create_engine
import os

def insert_data():
    db_name = "international_debt_db"
    
    # Connect to MySQL server to create the DB first
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="root123"
        )
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")
        print(f"Database {db_name} ensured to exist.")
        conn.close()
    except Exception as e:
        print(f"Failed to connect to MySQL or create DB: {e}")
        return

    # Use SQLAlchemy to connect to the new database
    engine = create_engine(f'mysql+mysqlconnector://root:root123@localhost/{db_name}')

    # Directories
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    processed_dir = os.path.join(base_dir, 'DataSet', 'Processed')

    # 1. Load Countries Data
    print("Loading Countries data...")
    countries_path = os.path.join(processed_dir, 'Processed_IDS_CountryMetaData.csv')
    df_countries = pd.read_csv(countries_path)
    df_countries.to_sql('countries', con=engine, if_exists='replace', index=False)
    print("Countries inserted successfully.")

    # 2. Load Indicators Data
    print("Loading Indicators data...")
    indicators_path = os.path.join(processed_dir, 'Processed_IDS_SeriesMetaData.csv')
    df_indicators = pd.read_csv(indicators_path)
    df_indicators.to_sql('indicators', con=engine, if_exists='replace', index=False)
    print("Indicators inserted successfully.")

    # 3. Load Debt Data
    print("Loading Debt data...")
    debt_path = os.path.join(processed_dir, 'Processed_IDS_ALLCountries_Data.csv')
    df_debt = pd.read_csv(debt_path)
    # Ensure year is numeric and drop nulls in value
    df_debt['year'] = pd.to_numeric(df_debt['year'], errors='coerce')
    df_debt['value'] = pd.to_numeric(df_debt['value'], errors='coerce')
    df_debt.dropna(subset=['value'], inplace=True)
    
    df_debt.to_sql('debt_data', con=engine, if_exists='replace', index=False, chunksize=10000)
    print("Debt data inserted successfully.")

    print("Database population completed successfully!")

if __name__ == "__main__":
    insert_data()
