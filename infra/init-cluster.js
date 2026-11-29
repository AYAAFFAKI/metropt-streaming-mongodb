// Bootstrap of the sharded cluster. Run by the `cluster-init` service.
// Idempotent: running it again on an existing cluster changes nothing.
// It initialises the replica sets and registers the two shards.
// Sharding the telemetry collection is a separate, later step.

function connectTo(host, tries) {
  tries = tries || 90;
  for (let i = 0; i < tries; i++) {
    try {
      const conn = new Mongo(host);
      conn.getDB("admin").runCommand({ ping: 1 });
      return conn;
    } catch (e) {
      sleep(1000);
    }
  }
  throw new Error("Cannot reach " + host);
}

function waitForPrimary(hosts) {
  for (let i = 0; i < 90; i++) {
    for (const host of hosts) {
      try {
        const r = connectTo(host, 1).getDB("admin").runCommand({ hello: 1 });
        if (r.isWritablePrimary) {
          print("  primary: " + host);
          return;
        }
      } catch (e) { /* try the next host */ }
    }
    sleep(1000);
  }
  throw new Error("No primary elected among " + hosts.join(", "));
}

function initReplicaSet(id, hosts, isConfigServer) {
  print("Replica set " + id);
  // All members must be reachable before replSetInitiate.
  hosts.forEach(function (h) { connectTo(h); });
  const cfg = {
    _id: id,
    members: hosts.map(function (h, i) { return { _id: i, host: h }; })
  };
  if (isConfigServer) cfg.configsvr = true;
  const res = connectTo(hosts[0]).getDB("admin").runCommand({ replSetInitiate: cfg });
  if (!res.ok && res.codeName !== "AlreadyInitialized") {
    throw new Error("replSetInitiate failed for " + id + ": " + JSON.stringify(res));
  }
  waitForPrimary(hosts);
}

function addShard(connString) {
  for (let i = 0; i < 30; i++) {
    try {
      const admin = connectTo("mongos:27017", 5).getDB("admin");
      const res = admin.runCommand({ addShard: connString });
      if (res.ok) { print("Shard registered: " + connString); return; }
      print("addShard not ok yet: " + JSON.stringify(res));
    } catch (e) {
      print("addShard retry: " + e);
    }
    sleep(2000);
  }
  throw new Error("addShard failed for " + connString);
}

initReplicaSet("cfgRS", ["cfg1:27019"], true);
initReplicaSet("shard1RS", ["s1a:27018", "s1b:27018", "s1c:27018"], false);
initReplicaSet("shard2RS", ["s2a:27018", "s2b:27018", "s2c:27018"], false);

addShard("shard1RS/s1a:27018,s1b:27018,s1c:27018");
addShard("shard2RS/s2a:27018,s2b:27018,s2c:27018");

const shards = connectTo("mongos:27017").getDB("admin").runCommand({ listShards: 1 });
print("Shards in cluster: " + shards.shards.map(function (s) { return s._id; }).join(", "));