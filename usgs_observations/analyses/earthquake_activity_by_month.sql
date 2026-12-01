-- what is the average magnitude recorded each month?
SELECT d.year, d.month, COUNT(*) AS earthquake_count, ROUND(AVG(f.magnitude), 2) AS avg_magnitude 
FROM {{ ref('fct_earthquakes') }} f JOIN {{ ref('dim_date') }} d 
ON f.date_key = d.date_key GROUP BY d.year, d.month ORDER BY d.year, d.month