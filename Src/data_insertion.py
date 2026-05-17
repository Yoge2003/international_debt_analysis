import pandas as pd
import mysql.connector
from sqlalchemy import create_engine, text
import os
import sys

# ─────────────────────────────────────────────
# Configuration
# ─────────────────────────────────────────────
DB_HOST     = "localhost"
DB_USER     = "root"
DB_PASSWORD = "root123"
DB_NAME     = "international_debt_db"

BASE_DIR       = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROCESSED_DIR  = os.path.join(BASE_DIR, "DataSet", "Processed")

CSV_COUNTRIES  = os.path.join(PROCESSED_DIR, "cleaned_country_metadata.csv")
CSV_INDICATORS = os.path.join(PROCESSED_DIR, "cleaned_series_metadata.csv")
CSV_DEBT       = os.path.join(PROCESSED_DIR, "cleaned_ids_main_dataset.csv")
CSV_FOOTNOTES  = os.path.join(PROCESSED_DIR, "cleaned_footnote_metadata.csv")


# ─────────────────────────────────────────────
# Step 1: Create Database (if not exists)
# ─────────────────────────────────────────────
def create_database():
    print("\n[STEP 1] Creating database (if not exists)...")
    try:
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD
        )
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
        print(f"  ✅ Database '{DB_NAME}' is ready.")
        conn.close()
    except mysql.connector.Error as e:
        print(f"  ❌ Failed to connect to MySQL or create database: {e}")
        sys.exit(1)


# ─────────────────────────────────────────────
# Step 2: Create Normalized Tables with PKs & FKs
# ─────────────────────────────────────────────
def create_tables(engine):
    print("\n[STEP 2] Creating normalized tables with Primary & Foreign Keys...")

    create_countries_sql = """
    CREATE TABLE IF NOT EXISTS countries (
        country_code              VARCHAR(10)  NOT NULL,
        country_name              VARCHAR(150),
        region                    VARCHAR(100),
        income_group              VARCHAR(100),
        lending_category          VARCHAR(50),
        currency_unit             VARCHAR(100),
        external_debt_reporting_status VARCHAR(50),
        PRIMARY KEY (country_code)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """

    create_indicators_sql = """
    CREATE TABLE IF NOT EXISTS indicators (
        series_code          VARCHAR(50)  NOT NULL,
        indicator_name       VARCHAR(500),
        short_definition     TEXT,
        long_definition      TEXT,
        topic                VARCHAR(200),
        periodicity          VARCHAR(50),
        aggregation_method   VARCHAR(100),
        PRIMARY KEY (series_code)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """

    create_debt_sql = """
    CREATE TABLE IF NOT EXISTS debt_data (
        id           INT           NOT NULL AUTO_INCREMENT,
        country_code VARCHAR(10),
        country_name VARCHAR(150),
        series_code  VARCHAR(50),
        series_name  VARCHAR(500),
        year         SMALLINT,
        value        DOUBLE,
        PRIMARY KEY (id),
        FOREIGN KEY (country_code) REFERENCES countries(country_code) ON DELETE SET NULL ON UPDATE CASCADE,
        FOREIGN KEY (series_code)  REFERENCES indicators(series_code)  ON DELETE SET NULL ON UPDATE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """

    create_footnotes_sql = """
    CREATE TABLE IF NOT EXISTS footnotes (
        id           INT          NOT NULL AUTO_INCREMENT,
        country_code VARCHAR(10),
        series_code  VARCHAR(50),
        year         SMALLINT,
        description  TEXT,
        PRIMARY KEY (id),
        FOREIGN KEY (country_code) REFERENCES countries(country_code) ON DELETE SET NULL ON UPDATE CASCADE,
        FOREIGN KEY (series_code)  REFERENCES indicators(series_code)  ON DELETE SET NULL ON UPDATE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """

    try:
        with engine.connect() as conn:
            # Disable FK checks so we can drop and recreate in any order
            conn.execute(text("SET FOREIGN_KEY_CHECKS = 0;"))
            conn.execute(text("DROP TABLE IF EXISTS footnotes;"))
            conn.execute(text("DROP TABLE IF EXISTS debt_data;"))
            conn.execute(text("DROP TABLE IF EXISTS indicators;"))
            conn.execute(text("DROP TABLE IF EXISTS countries;"))
            conn.execute(text("SET FOREIGN_KEY_CHECKS = 1;"))
            conn.execute(text(create_countries_sql))
            conn.execute(text(create_indicators_sql))
            conn.execute(text(create_debt_sql))
            conn.execute(text(create_footnotes_sql))
            conn.commit()
        print("  ✅ All tables created with Primary Keys and Foreign Keys.")
    except Exception as e:
        print(f"  ❌ Error creating tables: {e}")
        sys.exit(1)


# ─────────────────────────────────────────────
# Step 3: Validate CSV file exists
# ─────────────────────────────────────────────
def validate_file(path):
    if not os.path.exists(path):
        print(f"  ❌ Missing file: {path}")
        sys.exit(1)


# ─────────────────────────────────────────────
# Step 4: Insert Countries
# ─────────────────────────────────────────────
def insert_countries(engine):
    print("\n[STEP 3] Inserting Countries...")
    validate_file(CSV_COUNTRIES)

    try:
        df = pd.read_csv(CSV_COUNTRIES, encoding="latin1")

        # Map source columns to table columns
        df_insert = pd.DataFrame()
        df_insert["country_code"]                     = df["code"].astype(str).str.strip()
        df_insert["country_name"]                     = df.get("short_name", df.get("table_name", None))
        df_insert["region"]                           = df.get("region", None)
        df_insert["income_group"]                     = df.get("income_group", None)
        df_insert["lending_category"]                 = df.get("lending_category", None)
        df_insert["currency_unit"]                    = df.get("currency_unit", None)
        df_insert["external_debt_reporting_status"]   = df.get("external_debt_reporting_status", None)

        # Remove duplicates on primary key
        df_insert.drop_duplicates(subset=["country_code"], inplace=True)

        df_insert.to_sql("countries", con=engine, if_exists="append", index=False)
        print(f"  ✅ {len(df_insert)} countries inserted successfully.")
    except Exception as e:
        print(f"  ❌ Error inserting countries: {e}")
        sys.exit(1)


# ─────────────────────────────────────────────
# Step 5: Insert Indicators
# ─────────────────────────────────────────────
def insert_indicators(engine):
    print("\n[STEP 4] Inserting Indicators...")
    validate_file(CSV_INDICATORS)

    try:
        df = pd.read_csv(CSV_INDICATORS, encoding="latin1")

        df_insert = pd.DataFrame()
        df_insert["series_code"]        = df["code"].astype(str).str.strip()
        df_insert["indicator_name"]     = df.get("indicator_name", None)
        df_insert["short_definition"]   = df.get("short_definition", None)
        df_insert["long_definition"]    = df.get("long_definition", None)
        df_insert["topic"]              = df.get("topic", None)
        df_insert["periodicity"]        = df.get("periodicity", None)
        df_insert["aggregation_method"] = df.get("aggregation_method", None)

        # Remove duplicates on primary key
        df_insert.drop_duplicates(subset=["series_code"], inplace=True)

        df_insert.to_sql("indicators", con=engine, if_exists="append", index=False)
        print(f"  ✅ {len(df_insert)} indicators inserted successfully.")
    except Exception as e:
        print(f"  ❌ Error inserting indicators: {e}")
        sys.exit(1)


# ─────────────────────────────────────────────
# Step 6: Insert Debt Data
# ─────────────────────────────────────────────
def insert_debt_data(engine):
    print("\n[STEP 5] Inserting Debt Data...")
    validate_file(CSV_DEBT)

    try:
        df = pd.read_csv(CSV_DEBT, encoding="latin1")

        df_insert = pd.DataFrame()
        df_insert["country_code"] = df["country_code"].astype(str).str.strip()
        df_insert["country_name"] = df["country_name"]
        df_insert["series_code"]  = df["series_code"].astype(str).str.strip()
        df_insert["series_name"]  = df["series_name"]
        df_insert["year"]         = pd.to_numeric(df["year"], errors="coerce")
        # Handle column name difference (debt_value vs value)
        value_col = "debt_value" if "debt_value" in df.columns else "value"
        df_insert["value"] = pd.to_numeric(df[value_col], errors="coerce")

        # Drop rows where value is completely null (no meaningful data)
        df_insert.dropna(subset=["value"], inplace=True)

        # Insert in chunks to handle large datasets efficiently
        df_insert.to_sql("debt_data", con=engine, if_exists="append", index=False, chunksize=5000)
        print(f"  ✅ {len(df_insert):,} debt records inserted successfully.")
    except Exception as e:
        print(f"  ❌ Error inserting debt data: {e}")
        sys.exit(1)


# ─────────────────────────────────────────────
# Step 7: Insert Footnotes
# ─────────────────────────────────────────────
def insert_footnotes(engine):
    print("\n[STEP 6] Inserting Footnotes...")
    if not os.path.exists(CSV_FOOTNOTES):
        print("  ⚠️  Footnote file not found. Skipping.")
        return

    try:
        df = pd.read_csv(CSV_FOOTNOTES, encoding="latin1")

        df_insert = pd.DataFrame()

        # country_code column contains "CountryName (ABC)" — extract the 3-letter code inside ()
        df_insert["country_code"] = df["country_code"].astype(str).str.extract(r'\(([A-Z]{3})\)').iloc[:, 0]

        # series_code column contains "Indicator Name (UNIT) (XX.XX.XX.XX)"
        # The LAST pair of parentheses always holds the machine-readable series code
        df_insert["series_code"] = df["series_code"].astype(str).str.extract(r'\(([^)]+)\)\s*$').iloc[:, 0]

        df_insert["year"]        = pd.to_numeric(df.get("year", None), errors="coerce")
        df_insert["description"] = df.get("description", None)

        # Only keep rows where we successfully extracted valid codes
        df_insert.dropna(subset=["country_code", "series_code"], inplace=True)

        df_insert.to_sql("footnotes", con=engine, if_exists="append", index=False)
        print(f"  ✅ {len(df_insert):,} footnotes inserted successfully.")
    except Exception as e:
        print(f"  ❌ Error inserting footnotes: {e}")


# ─────────────────────────────────────────────
# Step 8: Validate Row Counts
# ─────────────────────────────────────────────
def validate_insertion(engine):
    print("\n[STEP 7] Validating row counts in database...")
    tables = ["countries", "indicators", "debt_data", "footnotes"]
    try:
        with engine.connect() as conn:
            for table in tables:
                result = conn.execute(text(f"SELECT COUNT(*) FROM `{table}`"))
                count = result.fetchone()[0]
                print(f"  📊 {table:<15} → {count:>8,} rows")
    except Exception as e:
        print(f"  ❌ Validation error: {e}")


# ─────────────────────────────────────────────
# Main Entry Point
# ─────────────────────────────────────────────
def insert_data():
    print("=" * 55)
    print("   International Debt DB — Data Insertion Pipeline")
    print("=" * 55)

    # Step 1: Create database
    create_database()

    # Step 2: Build SQLAlchemy engine to target DB
    try:
        engine = create_engine(
            f"mysql+mysqlconnector://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}",
            echo=False
        )
    except Exception as e:
        print(f"  ❌ Failed to create SQLAlchemy engine: {e}")
        sys.exit(1)

    # Step 3: Create normalized tables
    create_tables(engine)

    # Steps 4–7: Insert data in dependency order
    insert_countries(engine)
    insert_indicators(engine)
    insert_debt_data(engine)
    insert_footnotes(engine)

    # Step 8: Validate
    validate_insertion(engine)

    print("\n" + "=" * 55)
    print("   ✅ Database population completed successfully!")
    print("=" * 55)


if __name__ == "__main__":
    insert_data()
