# metropt-streaming-mongodb

Real-time pipeline for predictive maintenance on MetroPT-3 air compressor
data, using a MongoDB replica set and sharding.

> **Status:** work in progress (design phase). Results are added only once measured.

## Goal

Replay real sensor data from a metro train compressor as a live stream,
ingest it into a distributed MongoDB cluster, and answer operational
questions (monitoring, failure detection delay, alert quality, pipeline
performance).

## Data

[MetroPT-3](https://archive.ics.uci.edu/dataset/791/metropt%2B3%2B) (UCI):
1,516,948 readings, 15 sensors, one compressor, Feb–Sep 2020,
one reading every 10 seconds. Four failure periods (air leaks) are
documented in the provider's report.

Limits to keep in mind:
- single machine (no fleet), only 4 failures: results are case studies, not statistics;
- no cost or maintenance-type data;
- real-time is **simulated** by replaying the file (accelerated);
- the dataset has time gaps (longest: 48 h) although the description says no missing values.

See `data/raw/README.md` for download steps and checksum.

## Architecture (planned)

```
CSV -> cleaning -> producer (replay) -> ingestion -> mongos
                                                       |
                             Shard 1 (replica set) + Shard 2 (replica set)
                                  + config servers
                                                       |
                                  queries / alerts / metrics -> dashboard
```

- Replica set (3 members per shard), write concern `majority`.
- Sharded `telemetry` collection; shard key to be validated by benchmark.
- Decisions are recorded in `docs/decisions/`.

## Analytical questions

| # | Topic | Period |
|---|-------|--------|
| 1 | Average and max oil temperature and motor current per minute | last hour |
| 2 | Detection delay: minutes between failure start and first alert | 4 documented failures |
| 3 | Failure duration and total downtime | per month |
| 4 | False alarms and missed failures per threshold | per week |
| 5 | Pipeline latency and throughput | per hour of run |

## Tech stack

MongoDB (replica set + sharding), Docker Compose, Python.

## Repository structure

`src/` (quality, producer, ingestion, queries, benchmark), `infra/`,
`docs/`, `results/`, `tests/`, `notebooks/`, `dashboard/`.

## Quick start

To be completed once the stack runs (`make up`, `make load`, `make bench`).

## Results

To be added (latency, throughput, failover time), with machine specs.

## License and attribution

- Code: MIT.
- Data: CC BY 4.0, by Davari, Veloso, Ribeiro, Pereira and Gama (INESC TEC).
  Veloso et al., "The MetroPT dataset for predictive maintenance",
  Scientific Data 9, 764 (2022), DOI 10.1038/s41597-022-01877-3.