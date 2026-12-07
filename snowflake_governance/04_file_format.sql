-- This script creates the file format for the USGS data pipeline.

CREATE OR REPLACE FILE FORMAT USGS_DB.RAW.USGS_JSON;
TYPE = JSON
;
