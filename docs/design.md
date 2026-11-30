Aravali Estates – Service Analytics Platform Design Document

Project: CivicPulse Phase 1 – Data Foundation and Service Analytics
Client: Aravali Estates Facility Services Private Limited
BRD: LV/DEL/BRD/2026-124, Version 1.0
Version: 1.0.0
Status: Draft – Pending Mentor/Client Approval
Data Period: November 2025 to October 2026
Source Data: 12 monthly CSV files and one site-targets CSV
Total Source Rows: 31,722

1. Purpose and Design Principles

This document describes the proposed DuckDB data model, validation rules, row-check reason codes, analytical measures and reporting tables for the Aravali Estates Service Analytics Platform.

The objective is to create a reliable analytical foundation for service requests, SLA performance, backlog monitoring and monthly penalty statements.

1.1 Design Principles

Original source files must remain unchanged.

Every source row must be accounted for as loaded or set aside with a documented reason.

For every file, rows read must equal rows loaded plus rows set aside.

Repeated loading of the same file must not create duplicate records.

Site-specific contract targets must be used for SLA and penalty calculations.

Requests with blank site values must be assigned to Unallocated.

TEST records, amenity bookings and visitor passes must be excluded from service-request measures.

Resident names and mobile numbers must not appear in analytical tables, dashboards, reports or logs.

DuckDB will be used as the analytical database, with Parquet as the proposed storage format.

All analytical calculations must be reproducible through SQL queries.

2. Source Data Description

2.1 Monthly Request Files

The project contains 12 monthly CSV files covering November 2025 to October 2026.

The source columns are:

REQ_NO

RAISED_ON

COMPLETED_ON

CATEGORY

SITE

STATUS

SOURCE

RESIDENT

MOBILE

FLAT

PRIORITY

2.2 Observed Data Quality Issues

The following conditions have been identified:

Multiple date and timestamp formats are present.

The June 2026 file has a different structure and requires investigation.

COMPLETED_ON may be blank for open requests.

Some completion timestamps appear earlier than raised timestamps.

Category names contain spelling and case variations.

Site names contain short and long forms.

Some site values are blank.

Status values have inconsistent letter casing.

Entered priority values include P1, P2, P3, Urgent, High and blanks.

Some request numbers appear more than once because of multiple reporting channels.

2.3 Site Targets File

The site-targets file contains:

SITE

P1_HRS

P2_HRS

P3_HRS

HOURS_BASIS

P1_RATE

P2_RATE

P3_RATE

MONTHLY_CAP_RS

The file contains 14 site records.

The target values will be used for contract-specific SLA and penalty calculations. Working-hours rules and category-to-priority mapping require client confirmation.

3. Proposed DuckDB Data Model

The proposed data model contains raw, audit, dimension, fact and reporting tables.

3.1 Raw Table – raw_requests

Purpose: Store original source records without changing their received values.

Column Name

Data Type

Description

source_file

VARCHAR

Original source filename

source_row_number

BIGINT

Row number in source file

ingested_at

TIMESTAMP

Ingestion timestamp

req_no_raw

VARCHAR

Original request number

raised_on_raw

VARCHAR

Original raised timestamp

completed_on_raw

VARCHAR

Original completion timestamp

category_raw

VARCHAR

Original category

site_raw

VARCHAR

Original site

status_raw

VARCHAR

Original status

source_raw

VARCHAR

Original channel

resident_raw

VARCHAR

Resident name; restricted raw data only

mobile_raw

VARCHAR

Mobile number; restricted raw data only

flat_raw

VARCHAR

Original flat reference

priority_raw

VARCHAR

Original entered priority

Resident names and mobile numbers must remain restricted to the raw data layer.

3.2 Rejects Table – rejects

Purpose: Store rows that are excluded from curated processing, with their reasons.

Column Name

Data Type

Description

reject_id

BIGINT

Unique reject identifier

run_id

VARCHAR

Related load run

source_file

VARCHAR

Source filename

source_row_number

BIGINT

Original row number

req_no

VARCHAR

Request number, if available

reason_code

VARCHAR

Validation or exclusion reason

reason_detail

VARCHAR

Explanation without personal information

recorded_at

TIMESTAMP

Reject timestamp

Resident names and mobile numbers must not be stored in this table.

3.3 Run Log Table – run_log

Purpose: Maintain an audit record for every file-loading attempt.

Column Name

Data Type

Description

run_id

VARCHAR

Unique load run identifier

source_file

VARCHAR

Source filename

file_checksum

VARCHAR

File fingerprint

started_at

TIMESTAMP

Load start time

finished_at

TIMESTAMP

Load finish time

rows_read

BIGINT

Total source rows read

rows_loaded

BIGINT

Source rows accepted into curated processing

rows_set_aside

BIGINT

Rows rejected or excluded with reasons

duration_seconds

DOUBLE

Processing duration

run_status

VARCHAR

SUCCESS or FAILED

error_message

VARCHAR

Technical error without personal data

Every source row must be accounted for exactly once.

Required reconciliation:

rows_read = rows_loaded + rows_set_aside

3.4 Site Dimension – dim_site

Purpose: Store canonical site information and contract targets.

Column Name

Data Type

Description

site_key

INTEGER

Unique site identifier

site_name

VARCHAR

Canonical site name

hours_basis

VARCHAR

CLOCK or WORKING

p1_allowed_hours

DECIMAL(8,2)

P1 target hours

p2_allowed_hours

DECIMAL(8,2)

P2 target hours

p3_allowed_hours

DECIMAL(8,2)

P3 target hours

p1_penalty_rate_rs

DECIMAL(12,2)

P1 penalty rate

p2_penalty_rate_rs

DECIMAL(12,2)

P2 penalty rate

p3_penalty_rate_rs

DECIMAL(12,2)

P3 penalty rate

monthly_cap_rs

DECIMAL(12,2)

Monthly penalty cap

Blank site values will be assigned to Unallocated. Unknown nonblank site values must be reviewed rather than silently mapped.

3.5 Category Dimension – dim_category

Purpose: Store standardised request categories and approved priority mapping.

Column Name

Data Type

Description

category_key

INTEGER

Unique category identifier

category_name

VARCHAR

Canonical category name

priority_code

VARCHAR

P1, P2 or P3

is_service_request

BOOLEAN

Indicates service request eligibility

is_mapping_confirmed

BOOLEAN

Indicates client approval

mapping_note

VARCHAR

Mapping explanation

Reporting priority must be derived from the approved category mapping, not directly from the entered PRIORITY column.

3.6 Calendar Dimension – dim_calendar

Purpose: Store calendar information for consistent daily, weekly and monthly reporting.

Column Name

Data Type

Description

date_key

INTEGER

Unique date key in YYYYMMDD format

calendar_date

DATE

Calendar date

year_number

SMALLINT

Calendar year

month_number

SMALLINT

Month number

month_start

DATE

First day of the month

day_number

SMALLINT

Day of the month

day_name

VARCHAR

Day name

is_weekend

BOOLEAN

Indicates Saturday or Sunday

3.7 Request Fact Table – fact_requests

Purpose: Store one curated record per real service request.

Column Name

Data Type

Description

request_key

BIGINT

Unique request identifier

req_no

VARCHAR

Request reference

site_key

INTEGER

Site dimension key

category_key

INTEGER

Category dimension key

raised_at

TIMESTAMP

Request raised timestamp

completed_at

TIMESTAMP

Completion timestamp; nullable

raised_date_key

INTEGER

Raised date key

completed_date_key

INTEGER

Completion date key; nullable

status

VARCHAR

Standardised request status

source_channel

VARCHAR

Request channel

flat_reference

VARCHAR

Flat or tower reference

entered_priority

VARCHAR

Original priority for audit

derived_priority

VARCHAR

Approved category-based priority

is_currently_on_hold

BOOLEAN

Current hold status

source_file

VARCHAR

Source filename

source_row_number

BIGINT

Retained source row number

deduplication_group

VARCHAR

Duplicate request grouping reference

Each real request must be counted once. Historical hold duration cannot be calculated from current status alone.

3.8 Daily Site Summary – fact_daily_site_category

Purpose: Provide daily operational metrics by site and category.

Column Name

Data Type

Description

activity_date_key

INTEGER

Calendar date key

site_key

INTEGER

Site identifier

category_key

INTEGER

Category identifier

requests_opened

BIGINT

Requests raised

requests_completed

BIGINT

Requests completed

open_at_end_of_day

BIGINT

Requests still open

open_beyond_contract_time

BIGINT

Open requests beyond applicable SLA

The table grain will be one row per date, site and category.

3.9 Monthly Site Statement – fact_monthly_site_statement

Purpose: Provide monthly penalty and SLA performance by site and priority.

Column Name

Data Type

Description

statement_month

DATE

First day of reporting month

site_key

INTEGER

Site identifier

derived_priority

VARCHAR

P1, P2 or P3

requests_raised

BIGINT

Requests raised

requests_completed

BIGINT

Requests completed

completed_within_contract_time

BIGINT

Requests completed within SLA

breach_count

BIGINT

Number of SLA breaches

penalty_rate_rs

DECIMAL(12,2)

Applicable penalty rate

penalty_before_cap_rs

DECIMAL(14,2)

Penalty before cap

monthly_cap_rs

DECIMAL(12,2)

Monthly contract cap

penalty_exposure_rs

DECIMAL(14,2)

Penalty after applying cap

calculation_version

VARCHAR

Calculation rule version

built_at

TIMESTAMP

Snapshot creation timestamp

Published monthly statements must be stored as reproducible snapshots. Loading later months must not change previously published monthly statements.

3.10 Weekly Site Summary – weekly_site_summary

Purpose: Provide the weekly request position by site for management review.

Column Name

Data Type

Description

week_start

DATE

Start date of reporting week

site_key

INTEGER

Site identifier

brought_forward

BIGINT

Pending requests carried forward

requests_raised

BIGINT

Requests raised during the week

requests_completed

BIGINT

Requests completed during the week

pending_requests

BIGINT

Pending requests at week end

pending_beyond_sla

BIGINT

Pending requests beyond contract time

The weekly report will show brought forward, raised, completed, pending and pending beyond contract time. The reporting week definition must be confirmed with the client.

4. Row Validation Rules

The following validation rules will be applied before records are included in curated analytical tables.

Rule

Validation

Proposed Handling

Request ID

REQ_NO must not be blank

Set aside with reason code

Raised timestamp

RAISED_ON must be parseable

Set aside if invalid

Completion timestamp

Nonblank COMPLETED_ON must be parseable

Set aside if invalid

Completion order

Completion must not be earlier than raised time

Set aside for review

Category

Category must map to an approved category

Set aside if unknown

Site

Site must map to a known site

Blank maps to Unallocated; unknown nonblank value requires review

Status

Status must map to an approved status

Set aside if unknown

Duplicate request

Repeated channel copies must represent one real request

Retain one canonical request and account for duplicate rows

TEST records

TEST records are not service requests

Exclude with reason

Non-service categories

Amenity bookings and visitor passes are excluded

Exclude with reason

Additional handling:

Blank completion timestamps are valid for open requests.

Case and whitespace variations will be normalised through documented rules.

Entered priority will be retained for audit only.

Reporting priority will use the approved category-to-priority mapping.

Source files will not be modified.

5. Row-Check Reason Codes

Reason Code

Description

UNPARSEABLE_RAISED_ON

Raised timestamp cannot be parsed

UNPARSEABLE_COMPLETED_ON

Nonblank completion timestamp cannot be parsed

COMPLETED_BEFORE_RAISED

Completion time is earlier than raised time

MISSING_REQUIRED_REQUEST_ID

Request ID is missing

UNKNOWN_CATEGORY

Category cannot be mapped

UNKNOWN_SITE

Nonblank site cannot be mapped

UNKNOWN_STATUS

Status cannot be mapped

TEST_ROW_EXCLUDED

TEST record excluded

NON_SERVICE_CATEGORY_EXCLUDED

Amenity booking or visitor pass excluded

DUPLICATE_CHANNEL_COPY

Duplicate channel copy of an existing request

A blank SITE will be mapped to Unallocated and will not be rejected.

A blank COMPLETED_ON will not be rejected solely because it is blank.

Every set-aside row must have a reason code and a short explanation.

6. Business Measures and Calculations

The following measures will be used in reporting and dashboard analysis.

6.1 Request Volume

Count of service requests raised, completed and currently open.

6.2 Completion Time

Time between request raised timestamp and completion timestamp. Median and 90th percentile completion time will be reported.

6.3 SLA Compliance

Percentage of eligible completed requests completed within the applicable site and priority target.

6.4 SLA Breaches

Count of requests that exceed the applicable contractual completion time.

6.5 Backlog

Number of requests that remain open at a reporting date.

6.6 Backlog Ageing

Age of an open request calculated from its raised timestamp to the reporting date.

6.7 Pending Beyond SLA

Number of open requests that have exceeded their applicable contractual target.

6.8 Weekly Request Position

By site, report brought forward requests, requests raised, requests completed, pending requests and pending beyond contract time.

6.9 Priority-wise SLA Breaches

Show SLA breaches separately for P1, P2 and P3.

6.10 Penalty Exposure

Calculate breach count multiplied by the applicable priority penalty rate, subject to the monthly site cap. Penalty exposure will be displayed in whole rupees.

6.11 Emergency Requests

P1 emergency requests will be reported separately. Response-time performance cannot be fully calculated until a response timestamp or an approved alternative method is provided.

6.12 Hold Status

Current on-hold requests will be reported separately. Historical hold duration will not be inferred from the current status field.

All calculations will be defined in a documented DuckDB query or view layer and reused by reports and dashboards.

7. Data Processing Flow

The proposed processing flow is:

Receive the monthly CSV files and site-targets file.

Record source filename and file checksum.

Read source data without modifying the original files.

Store original records in the restricted raw table.

Validate required fields and timestamp formats.

Standardise category, site and status values using approved mappings.

Identify TEST and non-service records.

Identify duplicate channel copies.

Store rejected or excluded rows with reason codes.

Load valid records into curated request facts.

Join request facts with site, category and calendar dimensions.

Generate daily and weekly summaries.

Generate monthly site statements and penalty calculations.

Reconcile source rows, loaded rows and set-aside rows.

Publish approved dashboard and analytical outputs.

8. Data Quality, Reconciliation and Audit

The following controls will be implemented:

Verify that all 12 monthly source files are available.

Reconcile the full source period against the expected total of 31,722 rows.

Check row counts for every individual source file.

Ensure that rows read equal rows loaded plus rows set aside.

Maintain source filename and source row number for row-level traceability.

Calculate file checksums to identify unchanged or replaced files.

Record every loading attempt in the run log.

Prevent duplicate processing of unchanged files.

Investigate the different structure of the June 2026 file before loading.

Ensure that loading the same month twice does not change existing results.

Keep monthly published statements reproducible.

Preserve original source files without modification.

8.1 File Replacement Handling

If a source file is replaced or corrected:

Compare its checksum with the previously processed version.

Record the new load attempt.

Preserve the previous run history.

Apply an agreed replacement and reprocessing rule.

Reconcile the resulting row counts and analytical figures.

9. Privacy and Security

The source data contains resident names and mobile numbers.

The following controls will be followed:

Resident names and mobile numbers will remain restricted to raw data.

Personal data will not be copied into curated facts, dimensions or rejects.

Personal data must not appear in dashboard outputs.

Personal data must not appear in reports, logs, screenshots or GitHub.

Raw source files must remain outside version control.

Access to raw data must be restricted to authorised project members.

10. Open Questions and Dependencies

The following items require confirmation from the client or mentor before final calculations are approved.

No.

Open Question

Dependency

1

Can completion timestamps be trusted when work is marked complete at shift end?

Client confirmation

2

What exact working days, hours and holidays apply to working-hours contracts?

Contract rules

3

Which categories belong to P1, P2 and P3?

Approved category mapping

4

How should emergency response be measured when response timestamps are unavailable?

Client clarification

5

How can time on hold be measured when only current status is available?

Additional source data or approved rule

6

Why does the June 2026 file have a different structure?

Data investigation

7

How should duplicate request numbers with conflicting details be handled?

Deduplication rule

8

What is the official reporting week definition?

Client confirmation

9

How should replaced or corrected source files be handled?

File version policy

10

What is the approved penalty calculation and monthly cap application rule?

Contract confirmation

No unconfirmed working-hours, priority or penalty assumptions will be treated as approved business rules.

11. Acceptance Criteria

The proposed solution will be considered ready for Release 1.0 review when:

All twelve monthly files are processed.

Total source rows reconcile to 31,722.

Rows read equal rows loaded plus rows set aside.

Loading any month twice does not create duplicate results.

Three selected business figures can be reproduced through SQL.

Site and month SLA breaches can be traced to individual requests.

Penalty exposure matches a manual calculation, including the monthly cap.

The April 2026 statement remains unchanged after October 2026 is loaded.

No resident name or mobile number appears outside restricted raw files.

The pipeline can be rebuilt from raw files with one command.

Weekly site summaries show brought forward, raised, completed and pending requests.

Backlog ageing and pending beyond SLA are available.

Monthly statements show priority-wise breaches and penalty exposure.

Source filename and row-level lineage are maintained.

The client's business question is answered in the findings report.

The client walkthrough and dashboard review are completed successfully.

12. Risks and Limitations

Different timestamp formats may affect parsing accuracy.

Shift-end completion entries may not represent actual work completion time.

Working-hours calculations depend on approved site calendars.

Category-to-priority mapping is required for accurate SLA calculations.

Missing response timestamps limit emergency response analysis.

Current hold status does not provide historical hold duration.

Duplicate request numbers may require manual review when source details conflict.

June 2026 requires additional structural investigation.

Penalty calculations must be confirmed against contract rules.

13. Approval

This document is a proposed design based on the client BRD and supplied source data.

It is pending mentor and client review.

Approval Item

Status

Document Version

1.0.0

Reviewer

Pending

Client Approval

Pending

Mentor Approval

Pending

Approval Date

Pending

Comments

Pending

End of Document
