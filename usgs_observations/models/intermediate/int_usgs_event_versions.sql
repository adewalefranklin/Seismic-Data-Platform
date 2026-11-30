select*
from {{ ref ('stg_usgs_observations') }},
qualify row_number() over (partition by earthquake_id, updated_at
order by load_time desc) = 1