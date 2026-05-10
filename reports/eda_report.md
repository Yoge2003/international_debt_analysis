# Exploratory Data Analysis (EDA) Report
**Project:** International Debt Analysis System
**Database:** `international_debt_db`

---

## 1. Executive Summary
This report summarizes the findings from the Exploratory Data Analysis (EDA) conducted on the International Debt Statistics dataset. The primary objective was to uncover patterns, trends, and key insights related to global borrowing, debt accumulation, and major economic indicators.

## 2. Dataset Overview
- **Total Countries & Regions Analyzed:** ~134 
- **Time Period:** 2000 - 2024 (Future forecasted years 2025-2032 were pruned due to sparsity).
- **Total Global Debt Value Recorded:** ~$12.3 Quadrillion (Note: This includes aggregated regional data such as "Low & middle income").

## 3. Key Findings

### 3.1. Top Debtor Entities (Including Regions)
The dataset includes both individual countries and aggregated economic regions. 
The highest accumulated "debt" values (including GNI and major financial aggregates) belong to:
1. **Low & middle income** (~$2.35 Quadrillion)
2. **Middle income** (~$2.28 Quadrillion)
3. **Upper middle income** (~$1.68 Quadrillion)

*Insight:* The vast majority of international financial flow is concentrated within middle-income brackets, highlighting that absolute debt scales proportionately with economic capacity and development borrowing.

### 3.2. Dominant Debt Indicators
The highest recorded values in the dataset correspond to broad economic denominators rather than strict loan principal amounts:
1. **GNI (current US$)**: ~$2.63 Quadrillion
2. **Imports of goods, services and primary income**: ~$717 Trillion
3. **Exports of goods, services and primary income**: Significant contributor as a balance to imports.

*Insight:* The dataset is heavily weighted by Gross National Income (GNI) and trade balances (Imports/Exports), which are crucial denominators for calculating Debt-to-GNI ratios and assessing a country's capacity to service its external debt.

## 4. Structural Data Quality & Transformations
During the preprocessing phase, the following actions significantly improved the dataset's quality for this analysis:
- **Melting (Unpivoting):** 33 separate "Year" columns were melted into a single temporal axis. This allowed for seamless time-series aggregations using SQL window functions.
- **Sparsity Handling:** Forecasted years (2025-2032) contained over 80% `NULL` values and were subsequently dropped to reduce database bloat.
- **Categorical Pruning:** Obscure metadata columns with >98% missing data (e.g., `license_type`, `general_comments`) were stripped.

## 5. Next Steps & Recommendations
- **Granular Country Analysis:** Exclude aggregate regions (like "Low & middle income") in SQL queries when aiming to find the highest individual sovereign debtors (e.g., China, Brazil, India).
- **Indicator Focusing:** For strict "Debt" analysis, filter the Streamlit dashboard explicitly to indicators containing the keyword "Debt" (e.g., *External debt stocks, total (DOD, current US$)*) rather than GNI.
- **Ratio Development:** Utilize SQL joins to compute custom KPIs, such as calculating the *Total Debt / GNI* ratio per country, to measure true economic burden.
