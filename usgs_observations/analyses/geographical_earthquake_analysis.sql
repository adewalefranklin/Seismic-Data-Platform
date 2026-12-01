SELECT
    l.location_key,
    l.latitude_band,
    l.longitude_band,
    COUNT(*) AS earthquake_count,
    ROUND(AVG(f.magnitude), 2) AS avg_magnitude
FROM {{ ref('fct_earthquakes') }} f
INNER JOIN {{ ref('dim_location') }} l
    ON f.location_key = l.location_key
GROUP BY
    l.location_key,
    l.latitude_band,
    l.longitude_band
ORDER BY earthquake_count DESC
LIMIT 10;