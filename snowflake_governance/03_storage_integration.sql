-- This script creates the storage integration for the USGS data pipeline.

USE ROLE ACCOUNTADMIN;

CREATE STORAGE INTEGRATION s3_usgs_int
TYPE =  EXTERNAL_STAGE
STORAGE_PROVIDER = 'S3'
ENABLED = TRUE
STORAGE_ALLOWED_LOCATIONS = ('s3://usgs-earthquake-observation/usgs/raw/')
STORAGE_AWS_ROLE_ARN = 'arn:aws:iam::972775291781:role/USGS_SNOWFLAKE_S3_ROLE'
;

DESC INTEGRATION s3_usgs_int;
