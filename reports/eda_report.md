# Exploratory Data Analysis (EDA) Report
**Project:** International Debt Analysis System  
**Database:** `international_debt_db`  
**Prepared By:** International Debt Analysis Team  
**Analysis Period:** 2000 – 2024

---

## 1. Executive Summary

This report documents the Exploratory Data Analysis (EDA) conducted on the International Debt Statistics (IDS) dataset published by the World Bank. The primary objective was to uncover meaningful patterns, trends, and key insights related to **actual external debt borrowing** across real sovereign nations.

All analysis in this report is strictly filtered to:
- **Real countries only** — regional aggregates (e.g., "IDA total", "Low & middle income") are excluded
- **Actual debt indicators only** — GNI, imports, exports, and financial flows are excluded
- **Time period: 2000–2024** — future forecasted years (2025–2032) were removed due to extreme data sparsity (>80% null values)

---

## 2. Dataset Overview

| Attribute | Value |
|---|---|
| **Source** | World Bank — International Debt Statistics (IDS) |
| **Real Countries Analyzed** | 120 sovereign nations |
| **Supporting Metadata — Countries** | 134 records (including removed regional aggregates) |
| **Supporting Metadata — Indicators** | 574 series codes |
| **Debt Records in Database** | 61,790 rows |
| **Time Period** | 2000 – 2024 (25 years) |
| **Total Global External Debt Stock** | ~$125.55 Trillion (cumulative across all years) |
| **Primary Debt Indicator Used** | External debt stocks, total (DOD, current US$) |

---

## 3. Preprocessing Summary

The raw dataset required significant transformation before analysis. The following preprocessing steps were applied:

### 3.1 Main Dataset (`IDS_ALLCountries_Data.csv`)
- **Melt Transformation:** 33 individual year columns were unpivoted into a single `year` column for time-series analysis
- **Future Year Removal:** Forecasted years 2025–2032 were dropped due to >80% null values
- **Null Handling:** Rows with null `value` were dropped; only meaningful debt records retained
- **Column Standardization:** All column names converted to lowercase with underscores
- **Whitespace Cleaning:** Leading/trailing spaces stripped from all string columns
- **Duplicate Removal:** Exact duplicate rows removed

### 3.2 Country Metadata (`IDS_CountryMetaData.csv`)
- Missing categorical fields (region, income group) filled with "Unknown"
- Unnecessary metadata columns (30+ columns reduced to 7 key columns)
- Standardized column names

### 3.3 Series Metadata (`IDS_SeriesMetaData.csv`)
- Missing definition fields filled with "No definition available"
- Missing general comments filled with "No comments available"
- Duplicate series codes verified and removed

### 3.4 Footnote Metadata (`IDS_FootNoteMetaData.csv`)
- Country codes extracted from composite strings (e.g., `"Afghanistan (AFG)"` → `AFG`)
- Series codes extracted from composite indicator names using regex
- Year extracted from time codes (e.g., `YR2020` → `2020`)

---

## 4. Key EDA Findings

### 4.1 Top 10 Most Indebted Countries (Cumulative 2000–2024)

Based on the **External debt stocks, total (DOD, current US$)** indicator, excluding all regional aggregates:

| Rank | Country | Region | Total Debt (Cumulative, USD Billions) |
|---|---|---|---|
| 1 | **China** | East Asia & Pacific | $29,972B |
| 2 | **Brazil** | Latin America & Caribbean | $10,231B |
| 3 | **Mexico** | Latin America & Caribbean | $10,190B |
| 4 | **India** | South Asia | $9,105B |
| 5 | **Turkiye** | Europe & Central Asia | $8,147B |
| 6 | **Indonesia** | East Asia & Pacific | $6,483B |
| 7 | **Argentina** | Latin America & Caribbean | $4,521B |
| 8 | **Thailand** | East Asia & Pacific | $3,057B |
| 9 | **Kazakhstan** | Europe & Central Asia | $2,899B |
| 10 | **South Africa** | Sub-Saharan Africa | $2,860B |

> **Insight:** China alone accounts for approximately **23.87%** of total global external debt tracked in this dataset. Brazil, Mexico, and India together contribute a further ~23.5%. The top 6 countries account for over **59%** of global external debt.

---

### 4.2 Top 10 Least Indebted Countries (Cumulative 2000–2024)

Small island and developing nations consistently show the lowest debt burdens:

| Rank | Country | Region | Total Debt (Cumulative, USD Millions) |
|---|---|---|---|
| 1 | Timor-Leste | East Asia & Pacific | $2,354M |
| 2 | Tonga | East Asia & Pacific | $3,768M |
| 3 | Vanuatu | East Asia & Pacific | $6,401M |
| 4 | Solomon Islands | East Asia & Pacific | $6,617M |
| 5 | Sao Tome and Principe | Sub-Saharan Africa | $6,619M |
| 6 | Comoros | Sub-Saharan Africa | $6,664M |
| 7 | Samoa | East Asia & Pacific | $8,364M |
| 8 | Equatorial Guinea | Sub-Saharan Africa | $8,405M |
| 9 | St. Vincent and the Grenadines | Latin America & Caribbean | $8,657M |
| 10 | Dominica | Latin America & Caribbean | $9,761M |

> **Insight:** The least indebted countries are predominantly small island nations in East Asia & Pacific and Sub-Saharan Africa. Their low absolute debt reflects limited borrowing capacity rather than strong economic health.

---

### 4.3 Top 5 Debt Indicators by Contribution

| Rank | Indicator | Total (USD Trillions) |
|---|---|---|
| 1 | External debt stocks, total (DOD, current US$) | $125.55T |
| 2 | Principal repayments on external debt, long-term + IMF (AMT) | $12.34T |
| 3 | Principal repayments on external debt, long-term (AMT) | $12.01T |
| 4 | Principal repayments on external debt, private nonguaranteed (PNG) | $7.97T |
| 5 | Interest payments on external debt, total (INT) | $4.55T |

> **Insight:** The total external debt stock (DOD) is the dominant indicator by far. Principal repayments are collectively significant, indicating that countries are actively servicing large long-term obligations. Interest payments of $4.55 Trillion cumulative highlight the significant cost of debt servicing.

---

### 4.4 Global External Debt Trend (2000–2024)

The global external debt trend shows a **consistent upward trajectory** from 2000 to 2024:
- **2000s:** Moderate levels of external borrowing, primarily from developing economies
- **2008–2009 Global Financial Crisis:** A temporary dip followed by accelerated borrowing
- **2010s:** Strong growth in external debt across emerging markets
- **COVID-19 Impact (2020–2021):** Significant debt increase as governments borrowed heavily for economic recovery
- **2022–2024:** Continued high debt levels driven by interest rate pressures and restructuring

> **Insight:** External debt has grown substantially over the 25-year period, driven by increased borrowing from developing economies in Latin America, South Asia, and East Asia & Pacific.

---

### 4.5 Debt Classification of Countries

Based on total cumulative external debt stocks:

| Category | Number of Countries | Threshold |
|---|---|---|
| **High Debt** | 75 countries | > $100 Billion |
| **Medium Debt** | 35 countries | $10 Billion – $100 Billion |
| **Low Debt** | 10 countries | < $10 Billion |

> **Insight:** A significant majority (75 out of 120 countries) fall into the High Debt category, demonstrating the widespread reliance on external borrowing globally.

---

### 4.6 Regional Distribution

The dataset covers all major World Bank regions:
- **East Asia & Pacific** — Dominated by China, Indonesia, Thailand
- **Latin America & Caribbean** — Brazil, Mexico, Argentina are major borrowers
- **Europe & Central Asia** — Turkiye, Kazakhstan
- **South Asia** — India is the primary borrower
- **Sub-Saharan Africa** — South Africa leads; many small nations with lower debt
- **Middle East & North Africa** — Several oil-export-dependent economies

---

## 5. Database Design Summary

The cleaned data was inserted into a fully normalized MySQL relational database:

| Table | Primary Key | Foreign Keys | Rows |
|---|---|---|---|
| `countries` | `country_code` | — | 134 |
| `indicators` | `series_code` | — | 574 |
| `debt_data` | `id` (auto-increment) | `country_code`, `series_code` | 70,836 |
| `footnotes` | `id` (auto-increment) | `country_code`, `series_code` | 2,673 |

- All tables use `InnoDB` engine with proper `FOREIGN KEY` constraints
- Referential integrity maintained with `ON DELETE SET NULL ON UPDATE CASCADE`

---

## 6. Dashboard Summary

An interactive **Streamlit** dashboard was built on top of the MySQL database:

- **Executive Summary Tab:** Global KPIs, Top 10 Most Indebted Countries, Top 10 Least Indebted Countries, Primary Debt Indicators pie chart, and Debt Category Classification
- **Global Trends Tab:** Year-over-year global debt trend (area chart), Top 5 Indicator trend lines over time
- **Country Deep Dive Tab:** Country-specific total external debt, historical debt trend, top debt indicators, and filterable raw data table
- **Sidebar Filters:** Country selector, Year filter, Indicator filter — all fully interactive

---

## 7. Key Business Insights & Recommendations

1. **Developing economies dominate external borrowing:** Countries in Latin America, South Asia, and East Asia represent the largest absolute debt holders, reflecting heavy reliance on international capital markets for development financing.

2. **Long-term debt far exceeds short-term debt:** The dominance of long-term principal repayments ($12T+) over short-term obligations suggests most sovereign borrowing is structured for infrastructure and development, not short-term liquidity.

3. **China is the single largest external debtor:** At ~23.87% of total global debt tracked, China's borrowing patterns significantly influence global debt statistics and trends.

4. **Debt burden has grown substantially since 2000:** The 25-year upward trend in global external debt underscores the increasing reliance on external financing, particularly post-2008 and post-COVID-19.

5. **Small island nations face structural debt challenges:** Despite low absolute debt values, small nations like Timor-Leste and Tonga often face high debt-to-GDP ratios relative to their economic size, making debt sustainability a concern.

6. **Interest payments are a major fiscal burden:** Cumulative interest payments of $4.55 Trillion represent a significant ongoing cost of debt servicing that competes with development spending.

7. **Proper debt monitoring is critical:** Tracking both debt stocks and debt service (principal + interest) separately provides a more accurate picture of a country's true debt burden than aggregating all financial indicators.

---

*Report generated as part of the International Debt Analysis System project.*  
*Data Source: World Bank International Debt Statistics (IDS)*
