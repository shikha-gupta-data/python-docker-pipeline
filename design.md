# Design Document

## Tables

- Raw Table
- Rejects Table
- Run Log Table
- Fact Table
- Dimension Table
- Hourly Demand Table

## Dimension Table: dim_taxi_zone

| Column Name | Data Type |
|---|---|
| LocationID | INTEGER |
| Borough | VARCHAR |
| Zone | VARCHAR |
| service_zone | VARCHAR |

## Fact Table: fact_taxi_trip

| Column Name | Data Type |
|---|---|
| VendorID | INTEGER |
| tpep_pickup_datetime | TIMESTAMP |
| tpep_dropoff_datetime | TIMESTAMP |
| passenger_count | BIGINT |
| trip_distance | DOUBLE |
| RatecodeID | BIGINT |
| store_and_fwd_flag | VARCHAR |
| PULocationID | INTEGER |
| DOLocationID | INTEGER |
| payment_type | BIGINT |
| fare_amount | DOUBLE |
| extra | DOUBLE |
| mta_tax | DOUBLE |
| tip_amount | DOUBLE |
| tolls_amount | DOUBLE |
| improvement_surcharge | DOUBLE |
| total_amount | DOUBLE |
| congestion_surcharge | DOUBLE |
| Airport_fee | DOUBLE |
| cbd_congestion_fee | DOUBLE |
## Rejects Table: rejects_taxi_trip

| Column Name | Data Type |
|---|---|
| reject_id | BIGINT |
| rejection_reason | VARCHAR |
| rejected_at | TIMESTAMP |
| source_file | VARCHAR |
## Run Log Table: run_log

| Column Name | Data Type |
|---|---|
| run_id | BIGINT |
| source_file | VARCHAR |
| start_time | TIMESTAMP |
| end_time | TIMESTAMP |
| status | VARCHAR |
| total_rows | BIGINT |
| accepted_rows | BIGINT |
| rejected_rows | BIGINT |
## Hourly Demand Table: hourly_demand

| Column Name | Data Type |
|---|---|
| pickup_hour | TIMESTAMP |
| pickup_location_id | INTEGER |
| total_trips | BIGINT |
| total_revenue | DOUBLE |
| average_fare | DOUBLE |
## Validation Rules

1. Pickup and dropoff datetime must be valid.
2. Dropoff datetime must not be earlier than pickup datetime.
3. Trip distance must be greater than zero.
4. Fare amount and total amount must be valid numeric values.
5. Pickup and dropoff location IDs must exist in dim_taxi_zone.
6. Duplicate records must be rejected.
7. Required fields must not be NULL.
## Row Check Reason Codes

| Reason Code | Description |
|---|---|
| MISSING_REQUIRED_FIELD | Required field is missing |
| INVALID_DATETIME | Invalid pickup or dropoff datetime |
| DROP_OFF_BEFORE_PICKUP | Dropoff time is earlier than pickup time |
| INVALID_TRIP_DISTANCE | Trip distance is zero or negative |
| INVALID_AMOUNT | Invalid fare or total amount |
| INVALID_LOCATION_ID | Location ID not found in dimension table |
| DUPLICATE_RECORD | Duplicate trip record |
## Data Flow

1. Read raw data from Parquet files.
2. Load data into the Raw Table.
3. Apply validation rules.
4. Store valid records in the Fact Table.
5. Store invalid records in the Rejects Table with reason codes.
6. Update the Run Log Table.
7. Generate Hourly Demand metrics.

## Error Handling

1. Log errors with timestamps and error messages.
2. Move invalid records to the Rejects Table.
3. Do not stop the entire pipeline because of individual invalid records.
4. Record pipeline status in the Run Log Table.
## Expected Output

- Clean and validated taxi trip data.
- Rejected records with clear reason codes.
- Run execution summary.
- Hourly demand and revenue metrics.

## Approval

Design Document is ready for client review and approval.