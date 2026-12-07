
# USGS Seismic Data Platform

### End-to-End Data Engineering & Analytics Engineering Project

## Project Overview

The USGS Seismic Data Platform is an end-to-end data engineering project designed to extract, preserve, process, and analyze earthquake observations from the United States Geological Survey (USGS).

The platform demonstrates API ingestion, incremental data extraction, AWS cloud storage, automated Snowflake ingestion, dimensional modelling with dbt, and software engineering practices including automated testing and continuous integration.

**Primary objective:** Build a reliable data pipeline that preserves USGS earthquake source updates while delivering structured analytical datasets for seismic trend and geographical analysis.

## Business Problem

Earthquake observations can change after their initial publication as USGS revises measurements and event details.

A useful data platform must therefore support more than simply collecting new records.

The solution is designed to:

- Ingest earthquake observations from the USGS API.
- Identify records using their unique earthquake IDs and source update timestamps.
- Preserve source updates for traceability.
- Support incremental extraction using a persistent watermark.
- Process observations into analytical fact and dimension models.
- Enable analysis of earthquake magnitude, occurrence time, geographical distribution, and source revisions.

## Architecture

    USGS Earthquake API
             |
             v
    Python Extraction Pipeline
      Pagination + Retries
             |
             v
       Data Validation
             |
             v
      AWS S3 Raw Storage
          (JSON)
             |
             +---- S3 Watermark Checkpoint
             |
             v
    Snowflake Storage Integration
             |
             v
       External Stage
             |
             v
    Snowpipe (Auto-Ingest)
             |
             v
    USGS_DB.RAW.EARTHQUAKES_RAW
             |
             v
       dbt Transformations
             |
             +-- STAGING
             |
             +-- INTERMEDIATE
             |
             +-- MARTS
                  |
                  +-- fct_earthquakes
                  +-- dim_date
                  +-- dim_location
                          |
                          v
                   Analytical Queries

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Extraction, validation, and pipeline orchestration |
| Requests | HTTP communication, sessions, and retry handling |
| AWS S3 | Raw observations and persistent watermark storage |
| Boto3 | AWS S3 interaction |
| Snowflake | Cloud data warehouse and analytical processing |
| Snowpipe | Automated ingestion from S3 |
| SQL | Data transformation, querying, and analysis |
| dbt | Transformation, modelling, and data quality |
| Pytest | Automated unit testing |
| unittest.mock | Simulation of API and AWS interactions |
| Git & GitHub | Version control and collaboration |
| GitHub Actions | Automated Python testing and formatting checks |
| Black | Python code formatting |

## Project Structure

    usgs_earthquakes_project/
    |
    |-- .github/
    |   `-- workflows/
    |       `-- ci.yml
    |
    |-- src/
    |   |-- usgs_pipeline/
    |   |   |-- config.py
    |   |   |-- extract.py
    |   |   |-- validate.py
    |   |   |-- watermark.py
    |   |   |-- load.py
    |   |   |-- pipeline.py
    |   |   |-- exceptions.py
    |   |   `-- logger.py
    |   |
    |   `-- tests/
    |       |-- conftest.py
    |       |-- test_extract.py
    |       |-- test_validate.py
    |       |-- test_watermark.py
    |       |-- test_load.py
    |       `-- test_pipeline.py
    |
    |-- snowflake_governance/
    |   |-- 01_rbac.sql
    |   |-- 02_database_schemas.sql
    |   |-- 03_storage_integration.sql
    |   |-- 04_file_format.sql
    |   |-- 05_external_stage.sql
    |   |-- 06_raw_tables.sql
    |   |-- 07_snowpipe.sql
    |   |-- 08_object_grants.sql
    |   `-- README.md
    |
    |-- usgs_observations/
    |   |-- dbt_project.yml
    |   `-- models/
    |
    |-- main.py
    |-- requirements.txt
    |-- .gitignore
    `-- README.md

## Pipeline Implementation

### 1. API Extraction

The platform retrieves earthquake observations from the USGS Earthquake API.

**API endpoint:**

https://earthquake.usgs.gov/fdsnws/event/1/query

The Python extractor implements:

- Reusable HTTP sessions
- Retry handling with exponential backoff
- Request timeouts
- Pagination using `limit` and `offset`
- Minimum magnitude filtering
- Incremental requests using `updatedafter`

The extraction layer requests earthquake observations with a minimum magnitude of 4.

### 2. Data Validation

The pipeline validates essential fields before processing the API response.

Validation includes:

- Response structure and `features` list
- Valid earthquake records and nonempty source IDs
- Required event properties
- Positive integer source update timestamps

Invalid responses raise custom exceptions rather than being silently accepted.

### 3. Incremental Extraction

The platform uses an S3-based watermark to track the latest successfully processed source update timestamp.

For subsequent executions, the pipeline uses the previous watermark with a 30-minute overlap to reduce the risk of missing observations near extraction boundaries.

A new checkpoint is saved only after the raw batch has been successfully uploaded to S3.

The pipeline also prevents the stored watermark from moving backwards.

This is an at-least-once-oriented extraction design. Repeated source updates or retries can produce overlapping batches, so duplicate handling is performed downstream.

### 4. Raw Data Storage

Extracted observations are stored as JSON objects in Amazon S3.

The raw layer preserves source payloads before analytical transformation.

S3 object keys include timestamps to distinguish extraction batches.

The watermark checkpoint is stored separately from raw earthquake batches.

### 5. Snowflake Ingestion

Snowflake connects to S3 through a storage integration backed by an AWS IAM role.

An external stage and Snowpipe support automated ingestion into:

`USGS_DB.RAW.EARTHQUAKES_RAW`

Source JSON is stored in a `VARIANT` column alongside ingestion metadata.

The Snowflake infrastructure includes:

- Virtual warehouse and database configuration
- RAW, STAGING, INTERMEDIATE, and MARTS schemas
- Ingestion and transformation roles
- AWS storage integration
- JSON file format and external stage
- Raw ingestion table
- Automated Snowpipe
- Object-level access grants

Infrastructure configuration and RBAC scripts are maintained in the [Snowflake Governance Directory](snowflake_governance/).

For detailed documentation, see the [Snowflake README](snowflake_governance/README.md).

### 6. dbt Transformation

dbt organizes the earthquake observations into three analytical layers.

#### Staging

`stg_usgs_observations`

Extracts and standardizes earthquake attributes from raw JSON using Snowflake's `LATERAL FLATTEN`.

#### Intermediate

`int_usgs_event_versions`

Retains distinct earthquake source versions using earthquake ID and source update timestamp.

`int_usgs_latest_events`

Selects the latest known version of each earthquake.

#### Analytical Marts

`fct_earthquakes`

An incremental fact model using Snowflake `MERGE` with earthquake ID as its unique key.

`dim_date`

A calendar dimension supporting time-based analysis.

`dim_location`

A geographical dimension using latitude and longitude grid cells.

## Data Modelling

The analytical layer uses a dimensional model consisting of a central earthquake fact table and supporting date and location dimensions.

This supports analysis of:

- Earthquake frequency over time
- Magnitude trends
- Regional earthquake distribution
- Geographical concentration
- Latest earthquake observations

Historical revision analysis can use the preserved source versions to compare changes in earthquake properties over time.

## Testing and Reliability

The Python pipeline includes **31 automated pytest tests** covering:

- API response validation
- Successful and failed HTTP extraction
- Pagination and offset boundaries
- Incremental request parameters
- Mocked S3 uploads and AWS errors
- Watermark retrieval, saving, and overlap calculation
- Pipeline execution and failure handling

External systems are mocked during unit testing so tests can run without connecting to live USGS or AWS services.

### Run Tests

    python -m pytest -q

### Check Formatting

    black --check .

### GitHub Actions

The repository includes a GitHub Actions workflow for Python CI.

The workflow performs:

- Python dependency installation
- Black formatting checks
- Automated pytest execution

Feature development is performed through Git branches and pull requests before changes are merged into `main`.

The current CI workflow does not automatically validate Snowflake SQL or deploy cloud infrastructure.

## Running the Python Pipeline

Create and activate a Python virtual environment, then install dependencies:

    python -m pip install -r requirements.txt

Configure the required environment variables:

    USGS_URL=https://earthquake.usgs.gov/fdsnws/event/1/query
    AWS_REGION=<aws-region>
    S3_BUCKET=<s3-bucket>
    S3_PREFIX=usgs/raw/

Configure the environment variables for the target AWS environment. The S3 bucket must exist, and the execution role must have the required permissions.

Run the entry point:

    python main.py

The environment must have access to the configured S3 resources.

Do not commit `.env` files containing credentials or other sensitive values.

## Engineering Decisions

**Raw-data preservation:** Source data is retained in S3 and Snowflake before analytical transformations.

**Source-version tracking:** Earthquake source versions are distinguished using event IDs and USGS update timestamps.

**Incremental watermark:** A persistent S3 checkpoint supports incremental extraction.

**Retry strategy:** Transient HTTP failures can be retried with exponential backoff.

**Failure handling:** Custom exceptions, logging, and tests make failures visible.

**Separation of responsibilities:** Extraction, validation, storage, state management, and modelling are implemented as distinct components.

**Role-based security:** Snowflake ingestion and transformation responsibilities are separated using RBAC.

**Automated ingestion:** Snowpipe loads new raw-data files from the configured S3 location.

**Version control:** Infrastructure scripts, Python source code, tests, and transformation models are maintained in Git.

## Known Limitations and Future Improvements

The implementation demonstrates core data engineering practices but is not presented as a fully production-hardened platform.

Further considerations include:

- Reviewing the interaction between occurrence-date filters and `updatedafter`, particularly for older earthquakes revised recently.
- Strengthening recovery behaviour when raw upload succeeds but checkpoint persistence fails.
- Improving integration testing for AWS and Snowflake.
- Ensuring Snowflake deployment scripts run in the correct dependency and privilege order.
- Optimizing incremental transformations as data volume grows.
- Adding production monitoring and alerting.
- Performing deeper analysis of historical earthquake source revisions.

## Project Outcome

The project demonstrates the implementation of a data platform spanning external API ingestion, AWS S3 storage, Snowflake ingestion, dbt transformations, and automated software testing.

It provides a practical foundation for data engineering tasks involving incremental ingestion, cloud data warehousing, data quality, historical tracking, dimensional modelling, and analytical processing.
