"""Print one task's compact receipt from its registered producer JSON."""
import argparse
import fcntl
import hashlib
import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTER = ROOT / "scratch/agents/desk-status-sources.json"


def lookup(record, key):
    for part in key.split("."):
        if not isinstance(record, dict) or part not in record:
            return None
        record = record[part]
    return record


def compact(value):
    if value is None or isinstance(value, (dict, list)):
        return None
    return str(value)[:220] if isinstance(value, str) else value


def receipt(task, entry, root=ROOT):
    path = root / entry["source"]
    with path.open() as stream:
        mtime = os.fstat(stream.fileno()).st_mtime
        data = json.load(stream)
    if lookup(data, entry["identity_field"]) != entry["identity"]:
        raise ValueError("run identity mismatch")
    fields = {name: compact(lookup(data, key)) for name, key in entry["fields"].items()}
    terminal = fields.get("terminal") in entry.get("terminal_values", [])
    observed = fields.pop("observed", None)
    timestamp = datetime.fromisoformat(observed.replace("Z", "+00:00")).timestamp() if observed else mtime
    age = datetime.now(timezone.utc).timestamp() - timestamp
    fresh = 0 <= age <= entry["max_age_seconds"]
    return dict(task=task, owner=entry["owner"], run=entry["run"],
                observation="terminal" if terminal else "fresh" if fresh else "stale",
                observed_at=datetime.fromtimestamp(timestamp, timezone.utc).isoformat(),
                **fields, next_check="已终态" if terminal else entry["next_check"],
                evidence=entry["source"])


def version(path):
    try:
        stat = path.stat()
    except FileNotFoundError:
        return None
    return [stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns]


def read_part(task, entry, previous):
    signature = version(ROOT / entry["source"])
    if previous.get("signature") == signature and previous.get("entry") == entry:
        record = previous["record"].copy()
        if record["observation"] in ("fresh", "stale"):
            age = (datetime.now(timezone.utc) - datetime.fromisoformat(record["observed_at"])).total_seconds()
            record["observation"] = "fresh" if 0 <= age <= entry["max_age_seconds"] else "stale"
    else:
        try:
            record = receipt(task, entry)
        except (KeyError, OSError, ValueError, TypeError) as exc:
            record = dict(observation="unknown", owner=entry["owner"], blocker=str(exc)[:220])
    return dict(entry=entry, signature=signature, record=record)


def emit(task, consumer):
    directory = ROOT / "scratch/agents/desk-status-cursors"
    directory.mkdir(exist_ok=True)
    # One small cursor per consumer. Aliases share the same run and notification history.
    key = hashlib.sha256(consumer.encode()).hexdigest()
    cursor = directory / (key + ".json")
    with (directory / (key + ".lock")).open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            state = json.loads(cursor.read_text())
        except (FileNotFoundError, ValueError):
            state = {}
        reg_version = version(REGISTER)
        if state.get("registry") != reg_version or "entries" not in state:
            state.update(registry=reg_version, entries=json.loads(REGISTER.read_text()))
        entries = state["entries"]
        name = next((k for k,v in entries.items() if task == k or task in v.get("aliases", [])), None)
        if name is None:
            raise ValueError("任务未登记")
        entry = entries[name]
        runs = state.setdefault("tasks", {})
        previous = runs.get(name, {})
        parts = {}
        record = {}
        status = 0
        for label, cfg in {"execution":entry, **entry.get("related", {})}.items():
            part = read_part(name, cfg, previous.get("parts", {}).get(label, {}))
            parts[label] = part
            item = part["record"]
            if item["observation"] == "unknown":
                status = 1
            if label == "execution":
                record.update(item)
            else:
                record[label] = {k:v for k,v in item.items() if k not in ("task","run","evidence","next_check","observed_at")}
        if "resource" in record or "handoff" in record:
            pending = []
            if record.get("observation") == "terminal" and "resource" in record and record["resource"].get("observation") != "terminal":
                pending.append("RESOURCE 核释放")
            if "handoff" in record and record["handoff"].get("observation") != "terminal":
                pending.append("TRAIN/RESOURCE 核交接")
            if pending:
                record["next_check"] = "、".join(pending)
        change = {k:v for k,v in record.items() if k != "observed_at"}
        current = dict(parts=parts, change=change)
        if current != previous or state.get("saved_registry") != reg_version:
            runs[name] = current
            state["saved_registry"] = reg_version
            with tempfile.NamedTemporaryFile(mode="w", dir=directory, delete=False) as out:
                json.dump(state, out)
            os.replace(out.name, cursor)
        if change != previous.get("change"):
            print(json.dumps(record, ensure_ascii=False), file=sys.stderr if status else sys.stdout)
        return status


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task")
    parser.add_argument("--consumer", default=os.environ.get("DESK_STATUS_CONSUMER")
                        or os.environ.get("HERDR_PANE_ID", "").split(":")[0] or "local")
    args = parser.parse_args()
    try:
        return emit(args.task, args.consumer)
    except (KeyError, OSError, ValueError, TypeError) as exc:
        print(f"{args.task}: 状态未知，请由原 owner 核对登记或回执 ({exc})", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
