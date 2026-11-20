
# Seismic Data Platform

## 1. Business Case & Requirements

### 1.1 Client Scenario

**Client:** A hypothetical international infrastructure and risk intelligence company.

The company monitors earthquake activity to assess seismic exposure across its operating regions.

### 1.2 Business Problem

The company currently relies on publicly available earthquake reports from the United States Geological Survey (USGS).

However, earthquake records are continuously updated as new scientific observations become available.

This creates several challenges:

- Difficulty tracking earthquake activity over time.
- Limited visibility into historical revisions of earthquake records.
- Difficulty identifying geographical patterns and severity trends.
- Lack of a centralised, reliable analytical data platform.
- Risk of inconsistent reporting due to updated or duplicated observations.

The client requires an automated data platform that collects earthquake observations, preserves historical revisions and provides reliable analytical datasets for reporting and decision-making.

---

## 2. Business Questions

The platform should answer the following questions.

### 2.1 Earthquake Activity

- How many earthquakes occur daily, monthly and annually?
- Which periods experience the highest recorded earthquake activity?
- How does earthquake frequency change over time?

### 2.2 Geographical Exposure

- Which countries or geographical regions experience the highest earthquake activity?
- How are earthquakes distributed across geographical locations?
- Which monitored regions experience the most significant seismic events?

### 2.3 Severity Analysis

- How does earthquake magnitude vary across regions and time periods?
- What proportion of recorded earthquakes fall within different magnitude ranges?
- How does recorded earthquake depth relate to earthquake magnitude?

### 2.4 Historical Revisions

- How frequently does USGS revise previously reported earthquake events?
- Which earthquake attributes are revised most frequently?
- How significantly do magnitude, depth and other attributes change between observations?
- What was the reported state of an earthquake at a particular point in time?

### 2.5 Trend Analysis

- Are recorded earthquake frequencies increasing or decreasing within specific regions?
- How do magnitude distributions change across historical periods?
- What geographical and temporal patterns can be identified?

### 2.6 Operational Monitoring

- When was the platform last successfully updated?
- How many new and updated observations were ingested?
- Are there missing, duplicate or invalid records?
- Have any ingestion processes failed?

---

## 3. Functional Requirements

### FR-01: Automated Data Ingestion

The platform must extract earthquake observations from the USGS Earthquake API through an automated Python ingestion pipeline.

### FR-02: Incremental Processing

The platform must support incremental ingestion of newly reported and updated earthquake events without repeatedly retrieving the complete historical dataset.

### FR-03: Historical Preservation

The platform must preserve distinct source revisions of earthquake events.

Previously observed versions must remain available for historical analysis and auditing.

### FR-04: Data Validation

The ingestion pipeline must validate incoming observations according to defined data quality rules.

Validation should address:

- Missing required identifiers.
- Invalid or missing timestamps.
- Invalid data structures.
- Duplicate observations.
- Required attributes and applicable data constraints.

### FR-05: Raw Data Persistence

Extracted observations must be stored durably in AWS S3.

The raw layer should preserve source information and support reproducible downstream processing.

### FR-06: Reliable Recovery

The pipeline must support safe recovery from extraction, validation and loading failures.

Incremental processing must not silently skip source observations after a failed execution.

### FR-07: Analytical Data Modelling

The platform must transform source observations into analytical datasets using Snowflake and dbt.

The proposed modelling approach includes:

- Staging models for standardisation and source alignment.
- Intermediate models for deduplication, revision tracking and business transformations.
- Fact tables representing earthquake activity and, where needed, historical revisions.
- Dimension tables supporting geographical, temporal and other relevant analyses.

The final grain and structure of each model will be determined during dimensional modelling.

### FR-08: Analytical Reporting

The platform must provide trustworthy datasets for dashboards and analysis covering earthquake frequency, severity, geographical exposure, trends and historical revisions.

---

## 4. Non-Functional Requirements

### NFR-01: Idempotency

Reprocessing the same source observation must not produce unintended duplicate records or inconsistent analytical results.

### NFR-02: Traceability

The platform must support tracing analytical records back to their source observations and ingestion runs.

### NFR-03: Maintainability

The ingestion pipeline should have clearly separated responsibilities for:

- Configuration and entry-point execution.
- Pipeline orchestration.
- API extraction.
- Data validation.
- S3 persistence.
- Incremental state and watermark management.
- Logging and error handling.

### NFR-04: Reliability

Failures must be detectable through appropriate logging and execution monitoring.

### NFR-05: Scalability

The platform should support increasing data volumes without requiring a complete redesign of its ingestion and modelling architecture.

### NFR-06: Data Freshness

The platform should provide visibility into source-update latency, ingestion completion and the freshness of analytical datasets.

Specific freshness targets will be agreed upon during technical design.

---

## 5. Proposed High-Level Architecture

```text
               USGS Earthquake API
                        |
                        v
               Python Ingestion
                        |
             +----------+----------+
             |          |          |
             v          v          v
          Extract    Validate    Watermark
             |          |       Management
             +----------+
                        |
                        v
                    AWS S3
                 (Raw Layer)
                        |
                        v
                   Snowflake
                        |
                        v
                       dbt
                        |
             +----------+----------+
             |          |          |
             v          v          v
           Staging  Intermediate  Marts
                                   |
                            +------+------+
                            |             |
                            v             v
                       Fact Tables   Dimensions
                            |             |
                            +------+------+
                                   |
                                   v
                          Analytics & Reporting
```

**Technology Stack**

| Component | Technology | Responsibility |
|---|---|---|
| Source | USGS Earthquake API | Earthquake observations and updates |
| Ingestion | Python | Extraction, validation, loading and execution control |
| Raw Storage | AWS S3 | Durable preservation of source observations |
| Data Warehouse | Snowflake | Storage and analytical processing |
| Transformation | dbt | Data cleaning, historisation and dimensional modelling |
| Reporting | To be determined | Analytical dashboards and visualisation |

---

## 6. Initial Acceptance Criteria

The platform will be considered functionally successful when the following requirements can be demonstrated:

- [ ] New earthquake events are ingested successfully.
- [ ] Updated earthquake observations are identified and preserved.
- [ ] Previous source revisions remain accessible.
- [ ] Reprocessing existing observations does not introduce unintended duplicates.
- [ ] Invalid observations are handled according to defined validation rules.
- [ ] Failed ingestion runs can recover without silently losing data.
- [ ] Incremental state is advanced only after the required processing has succeeded.
- [ ] Analytical models distinguish current earthquake records from historical revisions.
- [ ] Earthquake activity can be analysed across time, magnitude and geographical dimensions.
- [ ] Pipeline execution and data freshness can be monitored.

---

## 7. Key Architectural Principles

### 7.1 Preserve Source History

The raw ingestion layer should retain distinct source updates rather than overwrite previously observed versions.

### 7.2 Separate Ingestion from Business Modelling

The ingestion layer is responsible for collecting, validating and preserving source data.

Downstream transformation models determine which changes are analytically meaningful.

### 7.3 Distinguish Event Time, Update Time and Ingestion Time

The platform should distinguish:

- **Event Time:** When the earthquake occurred.
- **Source Update Time:** When USGS last updated the earthquake record.
- **Ingestion Time:** When the pipeline received the observation.

These timestamps support different analytical and operational purposes.

### 7.4 Design for Recovery and Idempotency

The system must tolerate retries, repeated observations and partial failures without creating inconsistent downstream results.

### 7.5 Model According to Business Questions

Fact-table grain, dimension design and historisation strategies should be justified by analytical requirements rather than selected solely because a modelling technique is available.

---

## 8. Project Objective

Design and implement an automated, incremental seismic data platform using USGS earthquake observations, AWS S3, Snowflake and dbt.

The platform must preserve source revision history, maintain data quality and support reliable geographical, temporal, severity and historical-change analysis for infrastructure risk intelligence.

---

## 9. Project Status

**Current phase:** Requirements definition and source-system investigation.

**Next milestone:** Investigate the USGS Earthquake API, including its response structure, identifiers, timestamps, update behaviour, pagination and supported extraction filters.

Implementation decisions will be documented as the project progresses.
