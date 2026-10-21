"""Fail closed on replay totals, SAIF duration/scope and an incomplete PT pilot.

Checks raw evidence only; a successful command audit is not power-method acceptance.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re


def check_replay(metadata, result, saif):
    text = Path(result).read_text()
    header = re.fullmatch(r"GATE_REPLAY_COMPLETE cycles=(\d+) n=(\d+) policy=(\d+) seed=(\d+) "
                          r"duration_ns=(\d+) accepted=(\d+) fires=(\d+)", text.splitlines()[0])
    expected = [metadata[k] for k in ("measured_cycles", "n_src", "policy_id", "seed",
                                     "duration_ns", "accepted", "fires")]
    if not header or list(map(int, header.groups())) != expected:
        raise ValueError("gate replay header/totals differ from model metadata")
    lines = text.splitlines()[1:]
    if len(lines) != metadata["n_src"]:
        raise ValueError("wrong number of per-source gate results")
    for h, line in enumerate(lines):
        expected_line = (f"source={h} accepted={metadata['accepted_per_source'][h]} "
                         f"fires={metadata['fires_per_source'][h]} "
                         f"outstanding={metadata['outstanding_at_cut'][h]}")
        if line != expected_line:
            raise ValueError(f"gate source {h} results differ from model")
    activity = Path(saif).read_text()
    timescale = re.search(r"\(TIMESCALE\s+([\d.eE+-]+)\s+(ps|ns|us|ms|s)\s*\)", activity)
    duration = re.search(r"\(DURATION\s+([\d.eE+-]+)\s*\)", activity)
    if not timescale or not duration:
        raise ValueError("SAIF time units or duration missing")
    ns = float(timescale[1]) * float(duration[1]) * {"ps": .001, "ns": 1, "us": 1000,
                                                              "ms": 1e6, "s": 1e9}[timescale[2]]
    if ns != metadata["duration_ns"]:
        raise ValueError("SAIF activity duration differs from measured window")
    if not re.search(r"\(INSTANCE\s+tb\s+\(INSTANCE\s+dut\b", activity):
        raise ValueError("SAIF does not contain expected tb/dut scope")
    clock = re.search(r"\(clk\s+\(T0\s+(\d+)\)\s+\(T1\s+(\d+)\)\s+\(TX\s+(\d+)\)"
                      r"\s+\(TC\s+(\d+)\)", activity)
    # SAIF field order is simulator dependent; preserve this as reviewed raw evidence if absent.
    return {"status": "REPLAY_TOTALS_AND_SAIF_WINDOW_CHECKED", "duration_ns": ns,
            "saif_sha256": hashlib.sha256(Path(saif).read_bytes()).hexdigest(),
            "clock_record_in_common_field_order": clock.group(0) if clock else None,
            "annotation_and_clock_pin_semantic_review": "REQUIRED_IN_PT_REPORTS"}


def check_power_report(text):
    """Classify observed W-2024.09 check_power output without declaring warning cases clean."""
    number = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?"
    detail_pattern = (rf"(ramp|load) ({number}) at pin '([^']+)' of cell '([^']+)' is out of "
                      rf"(ramp|load) range \(({number}), ({number})\) of lib_cell '([^']+)'")
    checks, results, details, warnings = set(), [], [], {}
    succeeded = False
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        check = re.fullmatch(r"Information: Checking '(out_of_table_range|missing_table|missing_function)'\.", line)
        detail = re.fullmatch(detail_pattern, line)
        warning = re.fullmatch(r"Warning: There are (\d+) out_of_range (ramps|loads)\.", line)
        if check:
            checks.add(check[1])
        elif detail:
            kind, value, pin, cell, range_kind, minimum, maximum, lib_cell = detail.groups()
            if kind != range_kind:
                raise ValueError("inconsistent check_power range diagnostic")
            details.append(dict(kind=kind, value=value, pin=pin, cell=cell,
                                minimum=minimum, maximum=maximum, lib_cell=lib_cell, raw=line))
        elif warning:
            kind = warning[2][:-1]
            if kind in warnings:
                raise ValueError("duplicate check_power warning summary")
            warnings[kind] = int(warning[1])
        elif line == "check_power succeeded.":
            succeeded = True
        elif line in ("0", "1"):
            results.append(int(line))
        else:
            raise ValueError(f"unsupported check_power diagnostic: {line}")
    if len(results) != 1:
        raise ValueError("check_power numeric result missing or ambiguous")
    if checks != {"out_of_table_range", "missing_table", "missing_function"}:
        raise ValueError("check_power did not run all calibrated default checks")
    if results[0] == 1 and succeeded and not details and not warnings:
        return {"tool_result": 1, "quality_status": "NO_CHECK_POWER_ISSUES_REPORTED",
                "range_issue_counts": {"ramp": 0, "load": 0}, "range_issues": []}
    counts = {kind: sum(d["kind"] == kind for d in details) for kind in ("ramp", "load")}
    if (results[0] != 0 or succeeded or not details or not warnings or
            any(warnings.get(kind, 0) != count for kind, count in counts.items())):
        raise ValueError("check_power failed without a complete, consistent table-range-only diagnosis")
    return {"tool_result": 0, "quality_status": "QUALIFIED_TABLE_RANGE_WARNINGS_REVIEW_REQUIRED",
            "range_issue_counts": counts, "range_issues": details,
            "note": "check_power did not succeed; table-domain issues remain in the estimate and require review"}


def check_pt(report_dir):
    reports = Path(report_dir)
    for name in ("design.rpt", "library.rpt", "clocks.rpt", "units.rpt", "saif-read.rpt",
                 "check-power.rpt", "update-power.rpt", "disable-timing.rpt", "switching-coverage.rpt", "not-annotated.rpt",
                 "annotated.rpt", "power.rpt", "power-hierarchy.rpt", "registers-and-clock-pins.rpt",
                 "pilot-status.rpt", "pt.log"):
        path = reports / name
        if not path.is_file() or not path.read_text().strip():
            raise ValueError(f"missing/empty {name}")
        if re.search(r"^\s*(?:Error|Fatal)\s*:|^POWER_PILOT_ERROR:|^.*license.*(?:fail|denied)",
                     path.read_text(), re.MULTILINE | re.IGNORECASE):
            raise ValueError(f"tool error in {name}")
    power_check = check_power_report((reports / "check-power.rpt").read_text())
    saif = (reports / "saif-read.rpt").read_text()
    keys = ("Total number of nets", "Number of annotated nets", "Total number of leaf cells",
            "Number of fully annotated leaf cells")
    counts = {}
    for key in keys:
        match = re.search(re.escape(key) + r"\s*=\s*(\d+)", saif)
        if not match:
            raise ValueError(f"SAIF summary missing {key}")
        counts[key] = int(match[1])
    if not counts[keys[0]] or not counts[keys[1]]:
        raise ValueError("SAIF annotated no design nets")
    power = (reports / "power.rpt").read_text()
    if not re.search(r"Total\s+(?:Power|power)|Total\s*=", power):
        raise ValueError("power report has no total")
    status = ("POWER_PILOT_COMMAND_EVIDENCE_CHECKED_SEMANTIC_REVIEW_REQUIRED" if power_check["tool_result"] == 1
              else "POWER_PILOT_COMMAND_EVIDENCE_CHECKED_WITH_TABLE_RANGE_WARNINGS")
    return {"status": status, "check_power": power_check, "method_acceptance": "NOT_GRANTED_BY_THIS_AUDIT",
            "saif_annotation_counts": counts,
            "note": "switching-coverage is toggled nets; review source tables, all FF clocks, units and warnings"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metadata", type=Path, required=True)
    parser.add_argument("--result", type=Path, required=True)
    parser.add_argument("--saif", type=Path, required=True)
    parser.add_argument("--pt-reports", type=Path)
    args = parser.parse_args()
    summary = check_replay(json.loads(args.metadata.read_text()), args.result, args.saif)
    if args.pt_reports:
        summary["pt"] = check_pt(args.pt_reports)
    print(json.dumps(summary, indent=2, sort_keys=True))
