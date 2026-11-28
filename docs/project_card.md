# Project card

**Title:** Real-time data architecture for predictive maintenance of
industrial machines (MetroPT-3, MongoDB)

## Context
- **Sector:** rail transport. The machine is the air compressor
  (air production unit) of a metro train.
- **System users:** the depot maintenance manager (dashboard, failure
  follow-up) and the maintenance technician (real-time alerts).
- **Need:** monitor the compressor continuously, detect failures quickly,
  and measure alert quality.

## Data
MetroPT-3 (UCI): 1,516,948 readings, 15 sensors, a single machine,
February to September 2020, one reading every 10 seconds.
4 failures (air leaks) documented by the operator, with start and end times.

**Accepted limits:** one machine and 4 failures (case studies, not
statistics); no cost or maintenance-type data; "real time" is
**simulated** by an accelerated replay of the file.

## Five analytical questions

| # | Topic | Question | Period |
|---|-------|----------|--------|
| 1 | Real-time monitoring | Average and maximum oil temperature and motor current, per minute | Last hour (rolling) |
| 2 | Detection delay | How many minutes between a failure's start and the first alert? | 4 documented failures (Feb–Sep 2020) |
| 3 | Availability | Duration of each failure and cumulative downtime hours | Per month |
| 4 | Alert quality | False alarms and missed failures for a given threshold | Per week |
| 5 | Pipeline performance | Latency and throughput (messages per second) | Per hour of benchmark run |

## Target architecture
Data replay, ingestion into MongoDB (replica set with 3 members per shard,
`majority` write concern), sharded measurements collection, aggregation
queries and a dashboard. The shard key choice will be justified by
benchmark.