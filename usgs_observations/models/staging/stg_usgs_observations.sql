SELECT
    f.value:id::VARCHAR AS earthquake_id,
    f.value:properties.mag::FLOAT AS magnitude,
    f.value:properties.alert::VARCHAR AS alert,
    f.value:properties.place::VARCHAR AS observation_location,
    TO_TIMESTAMP_NTZ(
    f.value:properties.time::NUMBER,
    3
    ) AS occurrence_time,
    TO_TIMESTAMP_NTZ(
    f.value:properties.updated::NUMBER,
    3
    ) AS updated_at,
    f.value:geometry.coordinates[0]::FLOAT AS longitude,
    f.value:geometry.coordinates[1]::FLOAT AS latitude,
    f.value:geometry.coordinates[2]::FLOAT AS depth_km,
    r.FILE_NAME,
    r.LOAD_TIME,
FROM {{ source('usgs_earthquake_observation', 'EARTHQUAKES_RAW') }} r,
LATERAL FLATTEN(INPUT => r.RAW_JSON:features) f
WHERE f.value:id::VARCHAR NOT IN (
    'earthquake_test_001',
    'test-001'
)