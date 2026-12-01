SELECT *
FROM {{ ref('int_usgs_event_versions') }}
QUALIFY ROW_NUMBER() OVER (
    PARTITION BY earthquake_id
    ORDER BY updated_at DESC, load_time DESC, file_name DESC
) = 1

