-- =============================================================================
-- INTERNATIONAL DEBT ANALYSIS SYSTEM
-- SQL ANALYTICAL QUERIES (30 Total)
-- Database: international_debt_db
-- Tables: countries, indicators, debt_data, footnotes
-- =============================================================================
-- 
-- SCHEMA REFERENCE:
--   countries  : country_code (PK), country_name, region, income_group,
--                lending_category, currency_unit, external_debt_reporting_status
--   indicators : series_code (PK), indicator_name, short_definition,
--                long_definition, topic, periodicity, aggregation_method
--   debt_data  : id (PK), country_code (FK), country_name, series_code (FK),
--                series_name, year, value
--   footnotes  : id (PK), country_code (FK), series_code (FK), year, description
--
-- DEBT FILTER: Only real debt indicators and real countries are used.
--   Real debt indicators: WHERE series_name LIKE '%debt%' (excludes GNI, imports, exports)
--   Real countries only:  JOIN countries c ON c.country_code = d.country_code
--                         WHERE c.region IS NOT NULL
-- =============================================================================

USE international_debt_db;


-- =============================================================================
-- SECTION 1: BASIC QUERIES (10)
-- =============================================================================


-- Query 1: Retrieve all distinct country names from the debt dataset (real countries only).
SELECT DISTINCT d.country_name
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE c.region IS NOT NULL
ORDER BY d.country_name;


-- Query 2: Count the total number of real countries in the database.
SELECT COUNT(DISTINCT d.country_code) AS total_real_countries
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE c.region IS NOT NULL;


-- Query 3: Find the total number of distinct debt indicators in the database.
SELECT COUNT(DISTINCT series_code) AS total_debt_indicators
FROM indicators
WHERE LOWER(indicator_name) LIKE '%debt%';


-- Query 4: Display the first 10 records from the debt dataset with country info.
SELECT d.id, d.country_name, c.region, d.series_name, d.year, d.value
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE c.region IS NOT NULL
ORDER BY d.id
LIMIT 10;


-- Query 5: Calculate total global external debt stock across all real countries and years.
SELECT SUM(d.value) AS total_global_external_debt
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
AND   c.region IS NOT NULL;


-- Query 6: List all unique debt indicator names available in the dataset.
SELECT DISTINCT i.indicator_name
FROM indicators i
JOIN debt_data  d ON i.series_code = d.series_code
WHERE LOWER(i.indicator_name) LIKE '%debt%'
ORDER BY i.indicator_name;


-- Query 7: Find the number of debt records available for each country.
SELECT d.country_name, COUNT(*) AS record_count
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name LIKE '%debt%'
AND   c.region IS NOT NULL
GROUP BY d.country_name
ORDER BY record_count DESC;


-- Query 8: Display all countries where total external debt exceeds 1 billion USD.
SELECT DISTINCT d.country_name, d.value AS debt_value
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
AND   d.value > 1000000000
AND   c.region IS NOT NULL
ORDER BY d.value DESC;


-- Query 9: Find the minimum, maximum, and average external debt stock values.
SELECT
    MIN(d.value) AS min_debt,
    MAX(d.value) AS max_debt,
    AVG(d.value) AS avg_debt
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
AND   c.region IS NOT NULL;


-- Query 10: Count the total number of debt-related records in the dataset.
SELECT COUNT(*) AS total_debt_records
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name LIKE '%debt%'
AND   c.region IS NOT NULL;


-- =============================================================================
-- SECTION 2: INTERMEDIATE QUERIES (10)
-- =============================================================================


-- Query 11: Find the total accumulated external debt stock for each country (all years).
SELECT d.country_name, c.region, SUM(d.value) AS total_debt
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
AND   c.region IS NOT NULL
GROUP BY d.country_name, c.region
ORDER BY total_debt DESC;


-- Query 12: Display the top 10 countries with the highest total external debt stock.
SELECT d.country_name, c.region, c.income_group, SUM(d.value) AS total_debt
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
AND   c.region IS NOT NULL
GROUP BY d.country_name, c.region, c.income_group
ORDER BY total_debt DESC
LIMIT 10;


-- Query 13: Find the average annual external debt per country.
SELECT d.country_name, c.region, AVG(d.value) AS avg_annual_debt
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
AND   c.region IS NOT NULL
GROUP BY d.country_name, c.region
ORDER BY avg_annual_debt DESC;


-- Query 14: Calculate the total debt contribution for each debt indicator type.
SELECT d.series_name, i.topic, SUM(d.value) AS total_debt
FROM debt_data  d
JOIN indicators i ON d.series_code = i.series_code
JOIN countries  c ON d.country_code = c.country_code
WHERE d.series_name LIKE '%debt%'
AND   c.region IS NOT NULL
GROUP BY d.series_name, i.topic
ORDER BY total_debt DESC;


-- Query 15: Identify the single debt indicator contributing the highest total debt globally.
SELECT d.series_name, SUM(d.value) AS total_debt
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name LIKE '%debt%'
AND   c.region IS NOT NULL
GROUP BY d.series_name
ORDER BY total_debt DESC
LIMIT 1;


-- Query 16: Find the country with the lowest total external debt stock (among positive values).
SELECT d.country_name, c.region, SUM(d.value) AS total_debt
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
AND   d.value > 0
AND   c.region IS NOT NULL
GROUP BY d.country_name, c.region
ORDER BY total_debt ASC
LIMIT 1;


-- Query 17: Calculate the total debt for each country and each indicator combination.
SELECT d.country_name, d.series_name, SUM(d.value) AS total_debt
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name LIKE '%debt%'
AND   c.region IS NOT NULL
GROUP BY d.country_name, d.series_name
ORDER BY d.country_name, total_debt DESC;


-- Query 18: Count how many distinct debt indicators are tracked per country.
SELECT d.country_name, c.region, COUNT(DISTINCT d.series_code) AS indicator_count
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name LIKE '%debt%'
AND   c.region IS NOT NULL
GROUP BY d.country_name, c.region
ORDER BY indicator_count DESC;


-- Query 19: Show countries whose total external debt is above the global average per country.
SELECT d.country_name, c.region, SUM(d.value) AS total_debt
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
AND   c.region IS NOT NULL
GROUP BY d.country_name, c.region
HAVING total_debt > (
    SELECT AVG(country_total)
    FROM (
        SELECT SUM(d2.value) AS country_total
        FROM debt_data d2
        JOIN countries c2 ON d2.country_code = c2.country_code
        WHERE d2.series_name = 'External debt stocks, total (DOD, current US$)'
        AND   c2.region IS NOT NULL
        GROUP BY d2.country_code
    ) AS avg_sub
)
ORDER BY total_debt DESC;


-- Query 20: Rank all countries by total external debt from highest to lowest using RANK().
SELECT
    d.country_name,
    c.region,
    SUM(d.value) AS total_debt,
    RANK() OVER (ORDER BY SUM(d.value) DESC) AS debt_rank
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
AND   c.region IS NOT NULL
GROUP BY d.country_name, c.region;


-- =============================================================================
-- SECTION 3: ADVANCED QUERIES (10)
-- =============================================================================


-- Query 21: Find the top 5 debt indicators contributing the most to global total debt.
SELECT d.series_name, i.topic, SUM(d.value) AS total_debt
FROM debt_data  d
JOIN indicators i ON d.series_code = i.series_code
JOIN countries  c ON d.country_code = c.country_code
WHERE d.series_name LIKE '%debt%'
AND   c.region IS NOT NULL
GROUP BY d.series_name, i.topic
ORDER BY total_debt DESC
LIMIT 5;


-- Query 22: Calculate each real country's percentage contribution to total global external debt.
SELECT
    d.country_name,
    c.region,
    SUM(d.value)                                                            AS total_debt,
    ROUND(
        (SUM(d.value) /
         (SELECT SUM(d2.value)
          FROM debt_data d2
          JOIN countries c2 ON d2.country_code = c2.country_code
          WHERE d2.series_name = 'External debt stocks, total (DOD, current US$)'
          AND   c2.region IS NOT NULL)
        ) * 100, 4
    )                                                                        AS pct_contribution
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
AND   c.region IS NOT NULL
GROUP BY d.country_name, c.region
ORDER BY pct_contribution DESC;


-- Query 23: Identify the top 3 most indebted countries for each debt indicator using RANK().
WITH RankedData AS (
    SELECT
        d.series_name,
        d.country_name,
        c.region,
        SUM(d.value) AS total_debt,
        RANK() OVER (PARTITION BY d.series_name ORDER BY SUM(d.value) DESC) AS rnk
    FROM debt_data d
    JOIN countries c ON d.country_code = c.country_code
    WHERE d.series_name LIKE '%debt%'
    AND   c.region IS NOT NULL
    GROUP BY d.series_name, d.country_name, c.region
)
SELECT series_name, country_name, region, total_debt, rnk
FROM RankedData
WHERE rnk <= 3
ORDER BY series_name, rnk;


-- Query 24: Find the difference between maximum and minimum external debt for each country.
SELECT
    d.country_name,
    c.region,
    MAX(d.value) - MIN(d.value) AS debt_range,
    MAX(d.value)                AS max_debt,
    MIN(d.value)                AS min_debt
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
AND   d.value > 0
AND   c.region IS NOT NULL
GROUP BY d.country_name, c.region
ORDER BY debt_range DESC;


-- Query 25: Create (or replace) a SQL view for the top 10 most indebted countries.
CREATE OR REPLACE VIEW Top10ExternalDebtors AS
SELECT
    d.country_name,
    c.region,
    c.income_group,
    SUM(d.value) AS total_debt
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
AND   c.region IS NOT NULL
GROUP BY d.country_name, c.region, c.income_group
ORDER BY total_debt DESC
LIMIT 10;

-- Verify the view
SELECT * FROM Top10ExternalDebtors;


-- Query 26: Classify all countries into High, Medium, or Low debt categories.
SELECT
    d.country_name,
    c.region,
    c.income_group,
    SUM(d.value) AS total_debt,
    CASE
        WHEN SUM(d.value) > 100000000000  THEN 'High Debt (> $100B)'
        WHEN SUM(d.value) >= 10000000000  THEN 'Medium Debt ($10B - $100B)'
        ELSE                                   'Low Debt (< $10B)'
    END AS debt_category
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
AND   c.region IS NOT NULL
GROUP BY d.country_name, c.region, c.income_group
ORDER BY total_debt DESC;


-- Query 27: Use window functions to calculate cumulative external debt per country over years.
WITH YearlyDebt AS (
    SELECT
        d.country_name,
        c.region,
        d.year,
        SUM(d.value) AS yearly_debt
    FROM debt_data d
    JOIN countries c ON d.country_code = c.country_code
    WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
    AND   c.region IS NOT NULL
    GROUP BY d.country_name, c.region, d.year
)
SELECT
    country_name,
    region,
    year,
    yearly_debt,
    SUM(yearly_debt) OVER (PARTITION BY country_name ORDER BY year) AS cumulative_debt
FROM YearlyDebt
ORDER BY country_name, year;


-- Query 28: Find debt indicators where average value is higher than the overall dataset average.
SELECT
    d.series_name,
    i.topic,
    i.periodicity,
    AVG(d.value) AS avg_indicator_debt
FROM debt_data  d
JOIN indicators i ON d.series_code = i.series_code
JOIN countries  c ON d.country_code = c.country_code
WHERE d.series_name LIKE '%debt%'
AND   c.region IS NOT NULL
GROUP BY d.series_name, i.topic, i.periodicity
HAVING AVG(d.value) > (
    SELECT AVG(value)
    FROM debt_data
    WHERE series_name LIKE '%debt%'
)
ORDER BY avg_indicator_debt DESC;


-- Query 29: Identify countries that contribute more than 5% of total global external debt.
SELECT
    d.country_name,
    c.region,
    SUM(d.value) AS total_debt,
    ROUND(
        (SUM(d.value) /
         (SELECT SUM(d2.value)
          FROM debt_data d2
          JOIN countries c2 ON d2.country_code = c2.country_code
          WHERE d2.series_name = 'External debt stocks, total (DOD, current US$)'
          AND   c2.region IS NOT NULL)
        ) * 100, 2
    ) AS pct_contribution
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
WHERE d.series_name = 'External debt stocks, total (DOD, current US$)'
AND   c.region IS NOT NULL
GROUP BY d.country_name, c.region
HAVING pct_contribution > 5
ORDER BY pct_contribution DESC;


-- Query 30: Find the dominant (highest contributing) debt indicator for each country.
WITH RankedIndicators AS (
    SELECT
        d.country_name,
        c.region,
        d.series_name,
        i.topic,
        SUM(d.value) AS total_debt,
        RANK() OVER (PARTITION BY d.country_name ORDER BY SUM(d.value) DESC) AS rnk
    FROM debt_data  d
    JOIN countries  c ON d.country_code = c.country_code
    JOIN indicators i ON d.series_code  = i.series_code
    WHERE d.series_name LIKE '%debt%'
    AND   c.region IS NOT NULL
    GROUP BY d.country_name, c.region, d.series_name, i.topic
)
SELECT country_name, region, series_name AS dominant_indicator, topic, total_debt
FROM RankedIndicators
WHERE rnk = 1
ORDER BY total_debt DESC;


-- =============================================================================
-- BONUS: FOOTNOTE JOIN QUERY
-- Shows countries with documented footnotes about their debt data
-- =============================================================================
SELECT
    d.country_name,
    c.region,
    f.description,
    f.year
FROM footnotes f
JOIN countries c ON f.country_code = c.country_code
JOIN debt_data d ON d.country_code = f.country_code
              AND  d.series_code   = f.series_code
              AND  d.year          = f.year
WHERE c.region IS NOT NULL
  AND d.series_name LIKE '%debt%'
GROUP BY d.country_name, c.region, f.description, f.year
ORDER BY f.year DESC, d.country_name
LIMIT 20;
