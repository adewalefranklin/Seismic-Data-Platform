-- This script creates the external stage for the USGS data pipeline.

CREATE STAGE usgs_s3_stage
  STORAGE_INTEGRATION = s3_usgs_int
  URL = 's3://usgs-earthquake-observation/usgs/raw/'
  FILE_FORMAT =  usgs_json