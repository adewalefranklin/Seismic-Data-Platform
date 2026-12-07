
# Snowflake Infrastructure & Data Ingestion

## Overview

This directory contains SQL scripts used to configure the Snowflake environment for the **USGS Seismic Data Platform**.

The implementation covers:

- Role-Based Access Control (RBAC)
- Virtual warehouse, database, and schema creation
- Secure AWS S3 storage integration
- JSON file format and external stage configuration
- Raw earthquake data storage
- Automated data ingestion using Snowpipe
- Object-level access privileges

The objective is to provide a secure and organized Snowflake environment for ingesting raw earthquake observations and supporting downstream transformations using dbt.

## Architecture

    USGS Earthquake API
             |
             v
    Python Extraction Pipeline
             |
             v
    Amazon S3 (Raw JSON)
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
                  +-- Fact Tables
                  +-- Dimension Tables

## SQL Scripts

The Snowflake infrastructure is organized into eight SQL scripts.

| Script | Purpose |
|---|---|
| `01_rbac.sql` | Create ingestion and transformation roles, the project user, and role-to-user assignments |
| `02_database_schemas.sql` | Create the virtual warehouse, database, and RAW, STAGING, INTERMEDIATE, and MARTS schemas |
| `03_storage_integration.sql` | Configure secure AWS S3 access through a Snowflake storage integration |
| `04_file_format.sql` | Define the JSON file format used for raw earthquake observations |
| `05_external_stage.sql` | Create the external stage referencing the S3 raw-data location |
| `06_raw_tables.sql` | Create the raw earthquake ingestion table |
| `07_snowpipe.sql` | Configure automated ingestion from S3 into Snowflake |
| `08_object_grants.sql` | Assign warehouse, database, schema, table, stage, integration, and Snowpipe privileges |

### Deployment Dependencies

The SQL scripts are organized according to their responsibilities.

The numbering does not guarantee that all eight scripts can execute sequentially in a new Snowflake account.

Some privileges must be granted before dependent objects can be created. In particular, the role creating Snowpipe requires appropriate privileges on the destination schema, target table, and external stage.

The consolidated `08_object_grants.sql` documents the intended permissions. Required grants must be applied at the appropriate stage of deployment.

Object ownership, existing resources, and account-specific identifiers must also be reviewed before executing the scripts.

## Snowflake Environment

**Virtual Warehouse:** `USGS_WH`

**Database:** `USGS_DB`

The warehouse is configured with:

- Warehouse size: `XSMALL`
- Auto-suspend: 60 seconds
- Auto-resume: Enabled

### Database Schemas

| Schema | Purpose |
|---|---|
| `RAW` | Store original earthquake observations and ingestion metadata |
| `STAGING` | Extract and standardize fields from raw JSON |
| `INTERMEDIATE` | Deduplicate source observations and identify latest earthquake versions |
| `MARTS` | Store analytical fact and dimension models |

## Raw Data Table

**Table:** `USGS_DB.RAW.EARTHQUAKES_RAW`

| Column | Data Type | Description |
|---|---|---|
| `RAW_JSON` | VARIANT | Original USGS JSON payload |
| `FILE_NAME` | VARCHAR | Source S3 object filename |
| `LOAD_TIME` | TIMESTAMP_LTZ | Snowflake ingestion timestamp |

The raw layer preserves source observations before analytical transformation.

This supports traceability, historical analysis, auditing, and reprocessing.

## Security and Access Control

Snowflake RBAC separates ingestion responsibilities from analytical transformation responsibilities.

### USGS_INGESTOR

Responsible for raw-data ingestion infrastructure.

Its configured privileges include:

- Warehouse usage
- RAW database schema access
- Raw table insertion and querying
- External stage access
- Storage integration usage
- Snowpipe monitoring and operation

### USGS_TRANSFORMER

Responsible for downstream data transformation using dbt.

Its configured privileges include:

- Warehouse usage
- Reading raw earthquake observations
- Access to STAGING, INTERMEDIATE, and MARTS
- Creating tables and views in transformation schemas

### USGS_PROJECT_USER

The project user is assigned the ingestion and transformation roles.

Administrative operations use appropriately privileged Snowflake roles.

### AWS Security

AWS S3 access is configured through the Snowflake storage integration:

`S3_USGS_INT`

The integration references an AWS IAM role and restricts access to the configured S3 location.

No AWS access keys or Snowflake passwords are embedded in the repository.

Sensitive credentials, session tokens, and private keys are excluded from version control.

## AWS S3 Integration

**S3 bucket:** `usgs-earthquake-observation`

**Raw-data prefix:** `usgs/raw/`

**Storage integration:** `S3_USGS_INT`

**External stage:** `USGS_DB.RAW.USGS_S3_STAGE`

**JSON file format:** `USGS_DB.RAW.USGS_JSON`

The storage integration establishes the Snowflake-to-AWS access mechanism.

The external stage identifies the S3 location containing the raw JSON files.

The AWS IAM trust relationship and Snowflake-generated integration identifiers must be configured correctly before Snowflake can access the bucket.

## Automated Ingestion with Snowpipe

**Pipe:** `USGS_DB.RAW.USGS_PIPE`

Snowpipe is configured with:

`AUTO_INGEST = TRUE`

When new earthquake JSON files arrive in the configured S3 location, AWS event notifications support automated ingestion into Snowflake.

The pipe loads:

- Original JSON payload into `RAW_JSON`
- Source object filename into `FILE_NAME`
- File scan timestamp into `LOAD_TIME`

S3 event-notification configuration is required in addition to the Snowpipe SQL definition.

## dbt Transformation Layers

After ingestion into the raw table, dbt transforms the earthquake observations into analytical datasets.

### STAGING

`STG_USGS_OBSERVATIONS`

Extracts earthquake attributes from the nested JSON using Snowflake's `LATERAL FLATTEN`.

### INTERMEDIATE

`INT_USGS_EVENT_VERSIONS`

Preserves distinct source versions based on earthquake ID and source update timestamp.

`INT_USGS_LATEST_EVENTS`

Selects the latest known version of each earthquake observation.

### MARTS

`FCT_EARTHQUAKES`

Incremental earthquake fact model using Snowflake MERGE.

`DIM_DATE`

Calendar dimension supporting time-based analysis.

`DIM_LOCATION`

Geographical dimension supporting earthquake distribution analysis.

## Verification and Monitoring

### Check Storage Integration

    DESC INTEGRATION S3_USGS_INT;

### Verify Raw Data

    SELECT COUNT(*) AS TOTAL_BATCHES
    FROM USGS_DB.RAW.EARTHQUAKES_RAW;

### Inspect Recently Loaded Data

    SELECT *
    FROM USGS_DB.RAW.EARTHQUAKES_RAW
    ORDER BY LOAD_TIME DESC
    LIMIT 10;

### Inspect JSON Structure

    SELECT
        FILE_NAME,
        TYPEOF(RAW_JSON) AS ROOT_TYPE,
        TYPEOF(RAW_JSON:features) AS FEATURES_TYPE,
        ARRAY_SIZE(RAW_JSON:features) AS EARTHQUAKE_COUNT
    FROM USGS_DB.RAW.EARTHQUAKES_RAW;

### Check Snowpipe Status

    SELECT SYSTEM$PIPE_STATUS('USGS_DB.RAW.USGS_PIPE');

### Check Copy History

    SELECT *
    FROM TABLE(
        USGS_DB.INFORMATION_SCHEMA.COPY_HISTORY(
            TABLE_NAME => 'USGS_DB.RAW.EARTHQUAKES_RAW',
            START_TIME => DATEADD('day', -1, CURRENT_TIMESTAMP())
        )
    );

### Verify RBAC

    SHOW GRANTS TO ROLE USGS_INGESTOR;

    SHOW GRANTS TO ROLE USGS_TRANSFORMER;

    SHOW GRANTS TO USER USGS_PROJECT_USER;

## Testing and CI/CD

Python pipeline unit tests are implemented using pytest and mocking.

GitHub Actions runs:

- Python dependency installation
- Black formatting checks
- Automated pytest execution

The Snowflake infrastructure SQL scripts are maintained in Git, but the current Python CI workflow does not automatically deploy or validate them against a Snowflake account.

## Notes and Limitations

These scripts document the Snowflake environment implemented for the USGS Seismic Data Platform.

Before reproducing the environment:

- Review SQL execution dependencies and object ownership.
- Replace environment-specific AWS account identifiers.
- Configure IAM trust and S3 event notifications.
- Apply the required privileges before creating dependent resources.
- Avoid executing creation statements against existing objects without reviewing their effects.
- Verify Snowpipe ingestion and downstream dbt transformations.

The implementation provides a foundation for secure ingestion, data transformation, source-version tracking, and analytical modelling.

## Related Documentation

See the [main project README](../README.md) for the complete USGS Seismic Data Platform architecture, Python ingestion pipeline, incremental watermark strategy, testing approach, and dbt transformation workflow.
