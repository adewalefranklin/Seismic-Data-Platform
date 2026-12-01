
{{ config( materialized='incremental',
    unique_key=['earthquake_id'],
    incremental_strategy='merge'
) }}

SELECT earthquake_id,
       magnitude,
       CASE
         WHEN latitude IS NOT NULL AND longitude IS NOT NULL
         THEN CONCAT(
                FLOOR(latitude)::VARCHAR,
                '_',
                FLOOR(longitude)::VARCHAR
            )
END AS location_key,
       observation_location,
       TO_NUMBER(TO_CHAR(occurrence_time, 'YYYYMMDD')) AS date_key,
       occurrence_time,
       updated_at,
       longitude,
       latitude,
       depth_km
FROM {{ ref('int_usgs_latest_events')}}

-- WHERE updated_at > (
--     SELECT MAX(updated_at)
--     FROM {{ this }}
-- )

