// Shards metropt.telemetry on { machine_id: 1, ts: "hashed" }.
// Run against mongos while the collection is still empty:
//   Get-Content infra\shard-telemetry.js | docker compose exec -T mongos mongosh --quiet
//
// Expected document shape: machine_id (string), ts (Date).
// The shard key is a candidate: its benefit has not been measured yet.

const dbName = "metropt";
const collName = "telemetry";
const ns = dbName + "." + collName;
const key = { machine_id: 1, ts: "hashed" };

const admin = db.getSiblingDB("admin");
const res = admin.runCommand({ shardCollection: ns, key: key });

if (res.ok) {
  print("Sharded " + ns + " on " + JSON.stringify(key));
} else {
  print("shardCollection FAILED: " + JSON.stringify(res));
}

// Show what the cluster registered for this collection.
const entry = db.getSiblingDB("config").collections.find({ _id: ns }).toArray();
printjson(entry);