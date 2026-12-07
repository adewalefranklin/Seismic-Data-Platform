-- This script creates the external stage for the USGS data pipeline.

CREATE STAGE USGS_DB.RAW.USGS_S3_STAGE
    STORAGE_INTEGRATION = S3_USGS_INT
    URL = 's3://usgs-earthquake-observation/usgs/raw/'
    FILE_FORMAT = USGS_DB.RAW.USGS_JSON;