
-- =========================================================
-- 08_object_grants.sql
-- USGS Seismic Data Platform
-- Object Privileges and Role-Based Access Control (RBAC)
-- =========================================================

-- Execute after all referenced Snowflake objects exist.
-- Administrative role used to assign object privileges.

USE ROLE SECURITYADMIN;


-- =========================================================
-- 1. WAREHOUSE PRIVILEGES
-- =========================================================

GRANT USAGE ON WAREHOUSE USGS_WH
TO ROLE USGS_INGESTOR;

GRANT USAGE ON WAREHOUSE USGS_WH
TO ROLE USGS_TRANSFORMER;


-- =========================================================
-- 2. DATABASE PRIVILEGES
-- =========================================================

GRANT USAGE ON DATABASE USGS_DB
TO ROLE USGS_INGESTOR;

GRANT USAGE ON DATABASE USGS_DB
TO ROLE USGS_TRANSFORMER;


-- =========================================================
-- 3. SCHEMA PRIVILEGES
-- =========================================================

-- Ingestor accesses the RAW schema.

GRANT USAGE ON SCHEMA USGS_DB.RAW
TO ROLE USGS_INGESTOR;


-- Transformer accesses RAW, STAGING,
-- INTERMEDIATE and MARTS.

GRANT USAGE ON SCHEMA USGS_DB.RAW
TO ROLE USGS_TRANSFORMER;

GRANT USAGE ON SCHEMA USGS_DB.STAGING
TO ROLE USGS_TRANSFORMER;

GRANT USAGE ON SCHEMA USGS_DB.INTERMEDIATE
TO ROLE USGS_TRANSFORMER;

GRANT USAGE ON SCHEMA USGS_DB.MARTS
TO ROLE USGS_TRANSFORMER;


-- =========================================================
-- 4. RAW TABLE PRIVILEGES
-- =========================================================

-- Ingestor loads earthquake observations.

GRANT INSERT, SELECT
ON TABLE USGS_DB.RAW.EARTHQUAKES_RAW
TO ROLE USGS_INGESTOR;


-- Transformer reads raw observations
-- for downstream dbt transformations.

GRANT SELECT
ON TABLE USGS_DB.RAW.EARTHQUAKES_RAW
TO ROLE USGS_TRANSFORMER;


-- =========================================================
-- 5. STORAGE INTEGRATION PRIVILEGES
-- =========================================================

GRANT USAGE
ON INTEGRATION S3_USGS_INT
TO ROLE USGS_INGESTOR;


-- =========================================================
-- 6. EXTERNAL STAGE PRIVILEGES
-- =========================================================

GRANT USAGE
ON STAGE USGS_DB.RAW.USGS_S3_STAGE
TO ROLE USGS_INGESTOR;


-- =========================================================
-- 7. FILE FORMAT PRIVILEGES
-- =========================================================

GRANT USAGE
ON FILE FORMAT USGS_DB.RAW.USGS_JSON
TO ROLE USGS_INGESTOR;


-- =========================================================
-- 8. SNOWPIPE PRIVILEGES
-- =========================================================

-- Allows the ingestor role to monitor
-- and manage execution of its pipe.

GRANT MONITOR, OPERATE
ON PIPE USGS_DB.RAW.USGS_PIPE
TO ROLE USGS_INGESTOR;


-- =========================================================
-- 9. DBT TRANSFORMATION PRIVILEGES
-- =========================================================

-- STAGING: dbt staging models

GRANT CREATE TABLE, CREATE VIEW
ON SCHEMA USGS_DB.STAGING
TO ROLE USGS_TRANSFORMER;


-- INTERMEDIATE: source versions and latest events

GRANT CREATE TABLE, CREATE VIEW
ON SCHEMA USGS_DB.INTERMEDIATE
TO ROLE USGS_TRANSFORMER;


-- MARTS: fact and dimension models

GRANT CREATE TABLE, CREATE VIEW
ON SCHEMA USGS_DB.MARTS
TO ROLE USGS_TRANSFORMER;


-- =========================================================
-- 10. VERIFY ROLE PRIVILEGES
-- =========================================================

SHOW GRANTS TO ROLE USGS_INGESTOR;

SHOW GRANTS TO ROLE USGS_TRANSFORMER;

SHOW GRANTS TO USER USGS_PROJECT_USER;
