SELECT DISTINCT
    CONCAT(
        FLOOR(latitude)::VARCHAR,
        '_',
        FLOOR(longitude)::VARCHAR
    ) AS location_key,

    FLOOR(latitude) AS latitude_band,
    FLOOR(longitude) AS longitude_band,

    CASE
    WHEN latitude IS NULL THEN 'Unknown'
    WHEN FLOOR(latitude) > 0 THEN 'Northern'
    WHEN FLOOR(latitude) < 0 THEN 'Southern'
    ELSE 'Equatorial band'

END AS hemisphere

FROM {{ ref('int_usgs_latest_events') }}

WHERE latitude IS NOT NULL
AND longitude IS NOT NULL