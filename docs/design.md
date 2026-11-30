Aravali Estates – Service Analytics Platform Design Document

Project: CivicPulse Phase 1 – Data Foundation and Service Analytics
Client: Aravali Estates Facility Services Private Limited
Version: 1.0.0
Status: Draft – Pending Mentor/Client Approval

1. Purpose

This document describes the proposed DuckDB data model, validation rules, row-check reason codes, and analytical tables for the Aravali Estates service analytics platform.

The system will process twelve months of service request data from November 2025 to October 2026.

The design will preserve original source data, identify invalid records, prevent duplicate loading, and provide reliable reporting.

2. Design Principles

Original source files must never be modified.

Each monthly file must be loaded independently.

Loading the same month twice must not create duplicates.

Every source row must be accounted for as loaded or set aside.

Invalid records must have a documented reason code.

Personal information must not appear in analytical outputs.

All measures must be calculated consistently using documented SQL.

3. Tables

3.1 raw_requests

Stores original request records from monthly source files.

Column

Data Type

Description

source_file

VARCHAR

Original source filename

source_row_number

INTEGER

Row number in source file

request_id

VARCHAR

Request number

raised_on

TIMESTAMP

Request creation timestamp

completed_on

TIMESTAMP

Completion timestamp

category

VARCHAR

Service category

site

VARCHAR

Site name

status

VARCHAR

Request status

source

VARCHAR

Request channel

resident

VARCHAR

Resident name (restricted raw data)

mobile

VARCHAR

Mobile number (restricted raw data)

flat

VARCHAR

Flat number

priority

VARCHAR

Source priority

load_month

DATE

Month of the source file

run_id

VARCHAR

Loading run identifier

3.2 rejects_requests

Stores records that fail validation, with their source references and reason codes.

Column

Data Type

Description

source_file

VARCHAR

Original filename

source_row_number

INTEGER

Original row number

request_id

VARCHAR

Request identifier, if available

reason_code

VARCHAR

Validation failure code

reason_description

VARCHAR

Explanation of the failure

run_id

VARCHAR

Loading run identifier

rejected_at

TIMESTAMP

Rejection timestamp

3.3 run_log

Stores information about every monthly loading run.

Column

Data Type

Description

run_id

VARCHAR

Unique run identifier

source_file

VARCHAR

Source filename

load_month

DATE

Month being loaded

started_at

TIMESTAMP

Run start time

completed_at

TIMESTAMP

Run completion time

rows_read

INTEGER

Total source rows read

rows_loaded

INTEGER

Rows accepted into the pipeline

rows_set_aside

INTEGER

Rows rejected or excluded

run_status

VARCHAR

Success or failure

3.4 fact_service_request

Stores validated and deduplicated service request records for analysis.

Column

Data Type

Description

request_id

VARCHAR

Unique request identifier

raised_on

TIMESTAMP

Request raised timestamp

completed_on

TIMESTAMP

Request completion timestamp

category_id

INTEGER

Category reference

site_id

INTEGER

Site reference

status

VARCHAR

Standardised request status

priority

VARCHAR

Approved reporting priority

source

VARCHAR

Request channel

flat

VARCHAR

Flat reference where required

load_month

DATE

Request reporting month

source_file

VARCHAR

Source filename

Resident names and mobile numbers will not be included in this analytical table.

3.5 dim_site_targets

Stores site-specific SLA and contract target information.

Column

Data Type

Description

site_id

INTEGER

Unique site identifier

site_name

VARCHAR

Site name

p1_hrs

DOUBLE

P1 SLA target hours

p2_hrs

DOUBLE

P2 SLA target hours

p3_hrs

DOUBLE

P3 SLA target hours

hours_basis

VARCHAR

Working hours or calendar hours

p1_rate

DOUBLE

P1 penalty rate

p2_rate

DOUBLE

P2 penalty rate

p3_rate

DOUBLE

P3 penalty rate

monthly_cap_rs

DOUBLE

Monthly penalty cap in rupees

3.6 dim_category_priority

Stores the approved mapping between service categories and reporting priorities.

Column

Data Type

Description

category_id

INTEGER

Unique category identifier

category_name

VARCHAR

Service category

reporting_priority

VARCHAR

P1, P2 or P3

mapping_status

VARCHAR

Confirmed or pending

effective_from

DATE

Mapping start date

The final mapping will be confirmed with the client before SLA calculations are finalised.

3.7 daily_site_summary

Stores daily analytical measures grouped by site and category.

Column

Data Type

Description

report_date

DATE

Reporting date

site_id

INTEGER

Site reference

category_id

INTEGER

Category reference

total_requests

INTEGER

Total requests raised

completed_requests

INTEGER

Completed requests

open_backlog

INTEGER

Requests still open

median_close_hours

DOUBLE

Median time to close

p90_close_hours

DOUBLE

90th percentile close time

sla_compliance_pct

DOUBLE

Percentage closed within SLA

3.8 monthly_site_statement

Stores monthly site-level SLA and penalty reporting.

Column

Data Type

Description

reporting_month

DATE

Reporting month

site_id

INTEGER

Site reference

total_requests

INTEGER

Total eligible requests

breached_requests

INTEGER

Number of SLA breaches

penalty_before_cap

DOUBLE

Calculated penalty before cap

monthly_cap_rs

DOUBLE

Contract penalty cap

final_penalty_rs

DOUBLE

Penalty after applying cap

4. Row Validation Rules

Every incoming row will be checked for:

Required request identifier.

Valid raised timestamp.

Valid completion timestamp when provided.

Completion timestamp not earlier than raised timestamp.

Valid category, site and status.

Duplicate request detection.

Exclusion of test records.

Exclusion of non-service categories such as amenity bookings and visitor passes.

Blank site values will be assigned to an Unallocated reporting group rather than silently dropped.

Entered priority values will not be trusted until the category-to-priority mapping is confirmed.

5. Row-Check Reason Codes

Reason Code

Meaning

UNPARSEABLE_RAISED_ON

Raised timestamp cannot be parsed.

UNPARSEABLE_COMPLETED_ON

Provided completion timestamp cannot be parsed.

COMPLETED_BEFORE_RAISED

Completion timestamp is earlier than raised timestamp.

MISSING_REQUIRED_REQUEST_ID

Required request identifier is missing.

UNKNOWN_CATEGORY

Category cannot be matched to the approved category list.

UNKNOWN_SITE

Site cannot be matched to the site reference data.

UNKNOWN_STATUS

Status is not recognised in the approved status list.

TEST_ROW_EXCLUDED

Test record is excluded from service reporting.

NON_SERVICE_CATEGORY_EXCLUDED

Amenity booking or visitor pass is excluded from service measures.

DUPLICATE_CHANNEL_COPY

Duplicate copy of a request received through another channel.

Each set-aside row will retain its source filename, source row number and reason code for traceability.

6. Business Measures

The following measures will be defined once and calculated centrally:

Request Volume: Count of eligible service requests by raised date.

Median Time to Close: Median elapsed time between request creation and completion.

P90 Time to Close: 90th percentile of elapsed close time.

Open Backlog: Number of eligible requests not completed as of the reporting date.

SLA Compliance: Percentage of eligible completed requests closed within the applicable SLA target.

Penalty Exposure: Calculated penalty after applying the relevant contract rate and monthly cap.

Requests will be assigned to the month in which they were raised.

7. Data Processing Flow

Read original monthly CSV files.

Record each loading run in run_log.

Preserve source records in raw_requests.

Apply structure and business validation.

Set aside invalid and excluded rows with reason codes.

Standardise and deduplicate valid service requests.

Load validated records into fact_service_request.

Join site targets and category-priority dimensions.

Generate daily and monthly analytical summaries.

Make the measures available to the dashboard and management report.

8. Data Quality and Reconciliation

For every source file:

Rows Read = Rows Loaded + Rows Set Aside

The pipeline must support:

Loading monthly files in any order.

Repeated loading without duplicate records.

Reproducible queries.

Traceability of rejected records.

One-command rebuild from original source files.

9. Privacy and Security

Resident names and mobile numbers will remain restricted to raw source storage.

Personal information will not appear in fact tables, dashboard outputs or management reports.

Access to raw data will be restricted.

Original client files will remain unchanged.

10. Open Questions and Dependencies

The following items require confirmation before finalising business calculations:

Exact working days and working hours for sites using working-hours SLAs.

Approved category-to-priority mapping for P1, P2 and P3.

Treatment of completion timestamps recorded after shift hours.

Emergency response measurement where response timestamps are unavailable.

Availability of request hold-history data.

Explanation for the different structure of the June 2026 source file.

11. Acceptance Criteria

The design and pipeline will be considered ready for review when:

All DuckDB tables and columns are documented.

Every row-check reason code has a name and explanation.

All twelve monthly source files can be processed.

Every file satisfies the row reconciliation rule.

Repeated loading does not change the results.

Three selected dashboard figures can be reproduced using SQL.

No personal data appears outside raw source storage.

The complete pipeline can be rebuilt with one command.

Client-specific acceptance requirements are satisfied.

12. Approval

Prepared by: CivicPulse Project Team

Document Version: 1.0.0

Approval Status: Pending Mentor/Client Contact Review

Approval Date: Pending
