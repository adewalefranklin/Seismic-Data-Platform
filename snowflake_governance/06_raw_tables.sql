
-- This script creates the raw tables for the USGS data pipeline.

CREATE TABLE USGS_DB.RAW.EARTHQUAKES_RAW (
    RAW_JSON VARIANT,
    FILE_NAME VARCHAR,
    LOAD_TIME TIMESTAMP_LTZ
);
