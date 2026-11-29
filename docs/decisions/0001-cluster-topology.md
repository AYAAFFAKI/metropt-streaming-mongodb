# 0001: Cluster topology

Status: accepted (development setup)

## Decision

- MongoDB 8.0.38, pinned to an exact version (`mongo:8.0.38`) so runs are reproducible.
- Two shards, each a 3-member replica set.
- A config server replica set with **one** member.
- One `mongos` router, published on `127.0.0.1:27117` (a local `mongod` may already use 27017).
- WiredTiger cache limited to 0.25 GB per `mongod` (the smallest value MongoDB accepts), so eight `mongod`/`mongos` processes fit in the memory given to Docker.

## Why

- The target machine has 16 GB of RAM, with 6 GB allocated to Docker Desktop through WSL2 (`.wslconfig`).
- Three-member shards allow a real failover test: stop the primary of a shard and measure the election.

## Limits, stated honestly

- A single-member config server is a single point of failure. It is acceptable for local development and **not** a production design. A production layout would use three members.
- The data is one machine (about 1.5 million readings). Sharding is not needed for volume. It is a design that would scale to a fleet of machines.
- The shard key `{ machine_id: 1, ts: "hashed" }` is supported by MongoDB (compound hashed shard keys, 4.4 and later), but its benefit is not yet measured. It will be justified or changed with benchmark results.
- Memory use is not yet measured. If containers are killed (exit code 137) or ingestion is very slow, the Docker memory limit will be raised and the change recorded here.