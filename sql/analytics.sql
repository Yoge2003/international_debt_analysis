-- =========================================================
-- INTERNATIONAL DEBT ANALYSIS - SQL QUERIES (30)
-- =========================================================
USE international_debt_db;

-- ---------------------------------------------------------
-- 🔹 Basic Queries
-- ---------------------------------------------------------

-- 1. Retrieve all distinct country names from the dataset.
SELECT DISTINCT country_name FROM debt_data;

-- 2. Count the total number of countries available.
SELECT COUNT(DISTINCT country_code) AS total_countries FROM debt_data;

-- 3. Find the total number of indicators present.
SELECT COUNT(DISTINCT series_code) AS total_indicators FROM indicators;

-- 4. Display the first 10 records of the dataset.
SELECT * FROM debt_data LIMIT 10;

-- 5. Calculate the total global debt.
SELECT SUM(value) AS total_global_debt FROM debt_data;

-- 6. List all unique indicator names.
SELECT DISTINCT series_name FROM debt_data;

-- 7. Find the number of records for each country.
SELECT country_name, COUNT(*) AS record_count 
FROM debt_data 
GROUP BY country_name 
ORDER BY record_count DESC;

-- 8. Display all records where debt is greater than 1 billion USD.
SELECT * FROM debt_data WHERE value > 1000000000;

-- 9. Find the minimum, maximum, and average debt values.
SELECT MIN(value) AS min_debt, MAX(value) AS max_debt, AVG(value) AS avg_debt FROM debt_data;

-- 10. Count total number of records in the dataset.
SELECT COUNT(*) AS total_records FROM debt_data;


-- ---------------------------------------------------------
-- 🔹 Intermediate Level
-- ---------------------------------------------------------

-- 1. Find the total debt for each country.
SELECT country_name, SUM(value) AS total_debt 
FROM debt_data 
GROUP BY country_name 
ORDER BY total_debt DESC;

-- 2. Display the top 10 countries with the highest total debt.
SELECT country_name, SUM(value) AS total_debt 
FROM debt_data 
GROUP BY country_name 
ORDER BY total_debt DESC 
LIMIT 10;

-- 3. Find the average debt per country.
SELECT country_name, AVG(value) AS avg_debt 
FROM debt_data 
GROUP BY country_name 
ORDER BY avg_debt DESC;

-- 4. Calculate total debt for each indicator.
SELECT series_name, SUM(value) AS total_debt 
FROM debt_data 
GROUP BY series_name 
ORDER BY total_debt DESC;

-- 5. Identify the indicator contributing the highest total debt.
SELECT series_name, SUM(value) AS total_debt 
FROM debt_data 
GROUP BY series_name 
ORDER BY total_debt DESC 
LIMIT 1;

-- 6. Find the country with the lowest total debt.
SELECT country_name, SUM(value) AS total_debt 
FROM debt_data 
GROUP BY country_name 
ORDER BY total_debt ASC 
LIMIT 1;

-- 7. Calculate total debt for each country and indicator combination.
SELECT country_name, series_name, SUM(value) AS total_debt 
FROM debt_data 
GROUP BY country_name, series_name 
ORDER BY country_name, total_debt DESC;

-- 8. Count how many indicators each country has.
SELECT country_name, COUNT(DISTINCT series_code) AS indicator_count 
FROM debt_data 
GROUP BY country_name 
ORDER BY indicator_count DESC;

-- 9. Display countries whose total debt is above the global average total debt per country.
SELECT country_name, SUM(value) AS total_debt 
FROM debt_data 
GROUP BY country_name 
HAVING total_debt > (
    SELECT AVG(country_debt) FROM (
        SELECT SUM(value) AS country_debt 
        FROM debt_data 
        GROUP BY country_code
    ) AS avg_table
)
ORDER BY total_debt DESC;

-- 10. Rank countries based on total debt (highest to lowest).
SELECT country_name, SUM(value) AS total_debt, 
       RANK() OVER (ORDER BY SUM(value) DESC) AS debt_rank 
FROM debt_data 
GROUP BY country_name;


-- ---------------------------------------------------------
-- 🔹 Advanced Level
-- ---------------------------------------------------------

-- 1. Find the top 5 indicators contributing most to global debt.
SELECT series_name, SUM(value) AS total_debt 
FROM debt_data 
GROUP BY series_name 
ORDER BY total_debt DESC 
LIMIT 5;

-- 2. Calculate percentage contribution of each country to total global debt.
SELECT country_name, 
       SUM(value) AS total_debt,
       (SUM(value) / (SELECT SUM(value) FROM debt_data)) * 100 AS percentage_contribution 
FROM debt_data 
GROUP BY country_name 
ORDER BY percentage_contribution DESC;

-- 3. Identify the top 3 countries for each indicator based on debt.
WITH RankedData AS (
    SELECT series_name, country_name, SUM(value) AS total_debt,
           RANK() OVER (PARTITION BY series_name ORDER BY SUM(value) DESC) as rnk
    FROM debt_data
    GROUP BY series_name, country_name
)
SELECT series_name, country_name, total_debt, rnk 
FROM RankedData 
WHERE rnk <= 3;

-- 4. Find the difference between maximum and minimum debt for each country.
SELECT country_name, MAX(value) - MIN(value) AS debt_diff 
FROM debt_data 
GROUP BY country_name 
ORDER BY debt_diff DESC;

-- 5. Create a view for the top 10 countries with highest debt.
CREATE OR REPLACE VIEW Top10Debtors AS 
SELECT country_name, SUM(value) AS total_debt 
FROM debt_data 
GROUP BY country_name 
ORDER BY total_debt DESC 
LIMIT 10;

-- 6. Categorize countries into High, Medium, or Low Debt based on thresholds.
SELECT country_name, SUM(value) AS total_debt,
    CASE 
        WHEN SUM(value) > 1000000000000 THEN 'High Debt'   -- > 1 Trillion
        WHEN SUM(value) > 100000000000 THEN 'Medium Debt'  -- > 100 Billion
        ELSE 'Low Debt' 
    END AS debt_category
FROM debt_data 
GROUP BY country_name
ORDER BY total_debt DESC;

-- 7. Use window functions to calculate cumulative debt per country.
WITH YearlyData AS (
    SELECT country_name, year, SUM(value) AS yearly_debt 
    FROM debt_data 
    GROUP BY country_name, year
)
SELECT country_name, year, yearly_debt,
       SUM(yearly_debt) OVER (PARTITION BY country_name ORDER BY year) AS cumulative_debt
FROM YearlyData;

-- 8. Find indicators where average debt is higher than overall average debt.
SELECT series_name, AVG(value) AS avg_indicator_debt
FROM debt_data 
GROUP BY series_name 
HAVING AVG(value) > (SELECT AVG(value) FROM debt_data)
ORDER BY avg_indicator_debt DESC;

-- 9. Identify countries contributing more than 5% of global debt.
SELECT country_name, 
       (SUM(value) / (SELECT SUM(value) FROM debt_data)) * 100 AS percentage_contribution
FROM debt_data 
GROUP BY country_name 
HAVING percentage_contribution > 5
ORDER BY percentage_contribution DESC;

-- 10. Find the most dominant indicator (highest contribution) for each country.
WITH RankedIndicators AS (
    SELECT country_name, series_name, SUM(value) AS total_debt,
           RANK() OVER(PARTITION BY country_name ORDER BY SUM(value) DESC) as rnk
    FROM debt_data
    GROUP BY country_name, series_name
)
SELECT country_name, series_name AS dominant_indicator, total_debt 
FROM RankedIndicators 
WHERE rnk = 1;
