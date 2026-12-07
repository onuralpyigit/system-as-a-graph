# Canonical descriptor schema

Every operator mutates this shape. Write an adapter (`adapter.py`) to convert
your gate's native format to it and back.

```jsonc
{
  "nodes":     [{"id": "mc1", "cpu_cores": 8}],
  "brokers":   [{"id": "brk1", "node": "mc1", "routes": ["track"]}],
  "topics":    [{"id": "track",
                 "criticality": "safety | mission | auxiliary",
                 "schema": "Track",                 // message type name
                 "fields": ["id", "time", "pos"]}], // field names (field-level check)
  "apps": [{
    "id": "track_fusion", "node": "mc1",
    "cores": 2, "core_mask": [2, 3],
    "uses": ["libnav"],
    "publishes":  [<endpoint>],
    "subscribes": [<endpoint>]
  }],
  "libraries": [{"id": "libnav"}]
}
```

An endpoint looks like this:

```jsonc
{"topic": "track",
 "reliability": "BEST_EFFORT | RELIABLE",
 "durability": "VOLATILE | TRANSIENT_LOCAL | TRANSIENT | PERSISTENT",
 "partition": [""],          // DDS PARTITION names; [""] = default partition
 "schema": "Track", "fields": ["id", "time", "pos"]}
```

## Semantics

- **RxO.** A publisher–subscriber pair in a shared partition is compatible when
  the offered reliability and durability are each at least the requested ones.
- **DEPENDS_ON.** A subscriber app depends on every publisher app of the same topic.
  A cycle is a strongly connected component with more than one app.
- **Criticality.** This is the topic's role, safety / mission / auxiliary. It sets
  the expected severity through `rubric.py`.

## Expected rule names in gate reports

| Rule | Entity | Notes |
|---|---|---|
| `RXO_MISMATCH` | topic id | |
| `PARTITION_MISMATCH` | topic id | |
| `ORPHAN_TOPIC` | topic id | |
| `SCHEMA_MISMATCH` | topic id | type name only |
| `CPU_OVERALLOC` | node id | |
| `CYCLE` | any member app id | add `members` to list all |
| `CORE_MASK_OVERLAP` | node id | specified only |
| `SCHEMA_FIELD_MISMATCH` | topic id | specified only |

Map your gate's own rule names with `Adapter.rule_map`.
