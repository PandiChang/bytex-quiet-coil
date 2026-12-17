#!/usr/bin/env python3
"""Offline structural check of strategy.json against the catalog shapes
verified from BYTEX-TRADE/bytex docs/examples (ports listed per node type).
The authoritative check is `bytex documents validate` (needs .NET)."""
import json, sys
from pathlib import Path

PORTS = {  # type -> (inputs, outputs)
 "data.bars": (set(), {"bars", "close", "open", "high", "low"}),
 "ind.bbands": ({"bars"}, {"upper", "middle", "lower", "width"}),
 "ind.zscore": ({"value"}, {"value", "ready"}),
 "ind.hma": ({"bars"}, {"value"}), "ind.cmo": ({"bars"}, {"value"}),
 "ind.atr": ({"bars"}, {"value"}),
 "cond.compare": ({"a", "b"}, {"out"}), "cond.cross": ({"value", "reference"}, {"out"}),
 "cond.all": ({"a", "b"}, {"out"}),
 "act.order": ({"trigger", "stop", "atr"}, {"position", "filled"}),
 "risk.exit": ({"position", "stopLevel", "atr"}, {"closed"}),
}
REQUIRED = {"ind.bbands": {"bars"}, "ind.zscore": {"value"}, "ind.hma": {"bars"},
            "ind.cmo": {"bars"}, "ind.atr": {"bars"}, "cond.compare": {"a"},
            "cond.cross": {"value", "reference"}, "cond.all": {"a", "b"},
            "act.order": {"trigger"}, "risk.exit": {"position"}}


def check(doc):
    errs = []
    if doc.get("schemaVersion") != "2.0": errs.append("schemaVersion != 2.0")
    nodes = {n["id"]: n for n in doc["nodes"]}
    if len(nodes) != len(doc["nodes"]): errs.append("duplicate node id")
    params = {p["name"] for p in doc.get("parameters", [])}
    wired = {nid: set() for nid in nodes}
    for n in doc["nodes"]:
        if n["type"] not in PORTS: errs.append(f"unknown type {n['type']}")
        for v in json.dumps(n.get("params", {})).split('"$param": "')[1:]:
            if v.split('"')[0] not in params: errs.append(f"unresolved $param in {n['id']}")
    for e in doc["edges"]:
        for side, idx in (("from", 1), ("to", 0)):
            nid, port = e[side].rsplit(":", 1)
            if nid not in nodes: errs.append(f"edge to missing node {nid}"); continue
            if port not in PORTS[nodes[nid]["type"]][idx]:
                errs.append(f"bad {side} port {e[side]} for {nodes[nid]['type']}")
        wired[e["to"].rsplit(":", 1)[0]].add(e["to"].rsplit(":", 1)[1])
    for nid, n in nodes.items():
        missing = REQUIRED.get(n["type"], set()) - wired[nid]
        if missing: errs.append(f"{nid} missing required inputs {missing}")
    if not any(n["type"] == "act.order" for n in nodes.values()): errs.append("no entry action")
    if not any(n["type"] == "risk.exit" for n in nodes.values()): errs.append("no exit rule")
    phase_nodes = [x for p in doc.get("phases", []) for x in p["nodes"]]
    if len(phase_nodes) != len(set(phase_nodes)): errs.append("node in two phases")
    for x in phase_nodes:
        if x not in nodes: errs.append(f"phase lists missing node {x}")
    return errs


if __name__ == "__main__":
    doc = json.loads(Path(sys.argv[1]).read_text())
    errs = check(doc)
    print("INVALID:\n" + "\n".join(errs) if errs else f"OK: {len(doc['nodes'])} nodes, {len(doc['edges'])} edges, all ports/params resolve")
    sys.exit(1 if errs else 0)
