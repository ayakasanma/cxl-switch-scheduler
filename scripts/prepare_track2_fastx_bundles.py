#!/usr/bin/env python3
"""Prepare offline FastX SAED32 + Formality bundles for Track 2 (E3a RR1 and E3b Stage 1).

No network, SSH, credentials, or commercial EDA tools are invoked. Site library paths
must be passed explicitly via CLI arguments; nothing proprietary is bundled.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import prepare_ppa_run as base  # noqa: E402
import prepare_revision_cgof_ppa as cgof_ppa  # noqa: E402

PROFILE_REL = "syn/profiles/saed32-rvt-tt-25ns-forqa-cap075-v2.json"
SOURCES_SWITCH = base.parse_filelist(ROOT)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def render_e3a_formal_tcl(n_src: int) -> bytes:
    """Render Formality script for switch_top RR1 (POLICY=1, RR_QUANTUM=1) from audited template."""
    template = base.safe_repo_file(ROOT, cgof_ppa.TEMPLATE).read_bytes()
    if sha256_bytes(template) != cgof_ppa.TEMPLATE_SHA:
        raise ValueError("audited Formality bridge template hash changed")
    text = template.decode("ascii")
    text = cgof_ppa.replace_once(
        text,
        "$PARAM_N_SRC ni {8 16} || $PARAM_POLICY != 2 ||\n"
        "     $PARAM_RR_QUANTUM != 10 || $PARAM_FAI_W != 5000000",
        f'$TOP_MODULE ne "switch_top" || $PARAM_N_SRC != {n_src} || $PARAM_POLICY != 1 ||\n'
        f"     $PARAM_RR_QUANTUM != 1 || $PARAM_FAI_W != 5000000",
    )
    text = cgof_ppa.replace_once(
        text,
        " set base $::env(CXL_FM_ACCEPTED)",
        " set base [file dirname [file normalize [info script]]]",
    )
    text = cgof_ppa.replace_once(text, "$::env(CXL_FM_REFERENCE_ROOT)/$name", "$base/$name")
    text = cgof_ppa.replace_once(
        text,
        "r:/WORK/switch_top_N_SRC${PARAM_N_SRC}_POLICY${PARAM_POLICY}_RR_QUANTUM10_FAI_W5000000",
        "r:/WORK/switch_top_N_SRC${PARAM_N_SRC}_POLICY${PARAM_POLICY}_RR_QUANTUM1_FAI_W5000000",
    )
    text = cgof_ppa.replace_once(
        text,
        " redirect reports/unmatched.rpt {report_unmatched_points}",
        " redirect reports/undriven-after-match.rpt {report_undriven_nets}\n"
        " redirect reports/unmatched.rpt {report_unmatched_points}",
    )
    return text.encode("ascii")


def render_e3a_formal_sh(library: str, library_sha256: str) -> bytes:
    """Render Formality bash wrapper matching prepare_revision_cgof_ppa conventions (LF only)."""
    formal_inputs = SOURCES_SWITCH + [
        "run_config.tcl",
        "manifest.json",
        "equiv.tcl",
        base.NETLIST,
        base.SDC,
        "default.svf",
        library,
    ]
    script = (
        cgof_ppa.FORMAL_RUNNER.replace("@@INPUTS@@", " ".join(f"'{name}'" for name in formal_inputs))
        .replace("@@LIBRARY_SHA@@", library_sha256)
        .replace("@@LIBRARY@@", library)
    )
    if "\r" in script:
        raise ValueError("Formal runner script must use LF line endings")
    return script.encode("ascii")


def prepare_all(
    *,
    library: str,
    e3a_out: Path,
    e3b_out: Path,
    native_directory: Path,
) -> dict:
    library = base.validate_library(library)
    profile_path = ROOT / PROFILE_REL
    profile, _ = base.load_profile(profile_path, library)
    library_sha = profile["library"]["sha256"]

    e3a_out = e3a_out.resolve()
    e3b_out = e3b_out.resolve()
    native_directory = native_directory.resolve()
    e3a_out.mkdir(parents=True, exist_ok=True)
    e3b_out.mkdir(parents=True, exist_ok=True)

    e3a_runs = []
    for n_src in base.N_VALUES:
        out_dir = e3a_out / f"n{n_src}"
        summary = base.prepare(
            "syn",
            "rr",
            n_src,
            library,
            profile_path,
            out_dir,
            rr_quantum=1,
        )
        formal_dir = out_dir / "formal"
        formal_dir.mkdir(parents=True, exist_ok=False)
        equiv_bytes = render_e3a_formal_tcl(n_src)
        formal_sh_bytes = render_e3a_formal_sh(library, library_sha)
        (formal_dir / "equiv.tcl").write_bytes(equiv_bytes)
        run_formal_path = formal_dir / "run-formal.sh"
        run_formal_path.write_bytes(formal_sh_bytes)
        run_formal_path.chmod(0o755)
        formal_sums = (
            f"{sha256_bytes(equiv_bytes)}  equiv.tcl\n"
            f"{sha256_bytes(formal_sh_bytes)}  run-formal.sh\n"
        ).encode("ascii")
        (formal_dir / "formal-SHA256SUMS").write_bytes(formal_sums)
        run_name = summary["run_name"]
        e3a_runs.append(
            {
                "n_src": n_src,
                "run_name": run_name,
                "elab_parameters": summary["elab_parameters"],
                "output_dir": out_dir.relative_to(ROOT).as_posix(),
                "payload_tar": (out_dir / "payload.tar").relative_to(ROOT).as_posix(),
                "payload_tar_sha256": summary["payload_tar_sha256"],
                "formal_equiv_tcl": (formal_dir / "equiv.tcl").relative_to(ROOT).as_posix(),
                "formal_equiv_sha256": sha256_bytes(equiv_bytes),
                "formal_runner_sh": run_formal_path.relative_to(ROOT).as_posix(),
                "formal_runner_sha256": sha256_bytes(formal_sh_bytes),
                "remote_commands": [
                    f"mkdir -p <remote_root>/e3a-n{n_src} && tar -xf payload.tar -C <remote_root>/e3a-n{n_src} --no-same-owner",
                    f"cd <remote_root>/e3a-n{n_src}/{run_name} && bash ./run.sh",
                    f"cp <companion_formal>/equiv.tcl <companion_formal>/run-formal.sh <remote_root>/e3a-n{n_src}/{run_name}/ && chmod 755 <remote_root>/e3a-n{n_src}/{run_name}/run-formal.sh && cd <remote_root>/e3a-n{n_src}/{run_name} && bash ./run-formal.sh",
                ],
            }
        )

    e3b_runs = []
    for n_src in cgof_ppa.SUPPORTED_N:
        out_dir = e3b_out / f"n{n_src}"
        summary = cgof_ppa.prepare(
            library,
            out_dir,
            native_directory,
            n_src=n_src,
            high_weight=2,
            eligible_rr=1,
            allow_non_rtl_refc_diff=True,
        )
        run_manifest = json.loads((Path(summary["payload"]) / "manifest.json").read_text(encoding="utf-8"))
        run_name = cgof_ppa.run_name(n_src, high_weight=2, eligible_rr=1)
        e3b_runs.append(
            {
                "n_src": n_src,
                "run_name": run_name,
                "elab_parameters": cgof_ppa.parameters(n_src, 2, 1)["elab_parameters"],
                "output_dir": out_dir.relative_to(ROOT).as_posix(),
                "payload_tar": (out_dir / "payload.tar").relative_to(ROOT).as_posix(),
                "payload_tar_sha256": summary["payload_tar_sha256"],
                "source_manifest_sha256": summary["source_manifest_sha256"],
                "native_gate_mode": run_manifest["native_gate_mode"],
                "disclosed_refc_extensions": run_manifest["disclosed_refc_extensions"],
                "formal_reference": cgof_ppa.reference(n_src, 2, 1),
                "remote_commands": [
                    f"mkdir -p <remote_root>/e3b-stage1-n{n_src} && tar -xf payload.tar -C <remote_root>/e3b-stage1-n{n_src} --no-same-owner",
                    f"cd <remote_root>/e3b-stage1-n{n_src}/{run_name} && bash ./run.sh",
                    f"cd <remote_root>/e3b-stage1-n{n_src}/{run_name} && bash ./run-formal.sh",
                ],
            }
        )

    manifest = {
        "schema": "cxl-track2-fastx-prep-manifest-v1",
        "status": "PREPARED_NOT_RUN",
        "remote_execution_authorized": False,
        "profile_path": PROFILE_REL,
        "profile_canonical_sha256": base.ALG2_PROFILE_SHA256,
        "target_library": {
            "remote_path": library,
            "sha256": library_sha,
            "content_bundled": False,
        },
        "native_directory": native_directory.relative_to(ROOT).as_posix(),
        "e3a_rr1": e3a_runs,
        "e3b_stage1_cgof2_eligible_rr": e3b_runs,
    }
    manifest_path = e3a_out / "track2-fastx-prep-manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return {
        "manifest": manifest_path.relative_to(ROOT).as_posix(),
        "manifest_sha256": sha256_bytes(manifest_path.read_bytes()),
        "manifest_data": manifest,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--library", required=True, help="Existing remote FastX SAED32 .db path")
    parser.add_argument("--e3a-out", required=True, type=Path, help="Ignored artifacts/ output dir for E3a RR1")
    parser.add_argument("--e3b-out", required=True, type=Path, help="Ignored .setup-logs/... dir for E3b Stage 1")
    parser.add_argument("--native-directory", required=True, type=Path, help="Accepted native CGOF correctness run")
    args = parser.parse_args(argv)
    result = prepare_all(
        library=args.library,
        e3a_out=args.e3a_out,
        e3b_out=args.e3b_out,
        native_directory=args.native_directory,
    )
    print(json.dumps({
        "status": result["manifest_data"]["status"],
        "manifest": result["manifest"],
        "manifest_sha256": result["manifest_sha256"],
        "e3a_bundles": [{"n_src": r["n_src"], "payload_tar_sha256": r["payload_tar_sha256"]} for r in result["manifest_data"]["e3a_rr1"]],
        "e3b_stage1_bundles": [{"n_src": r["n_src"], "payload_tar_sha256": r["payload_tar_sha256"]} for r in result["manifest_data"]["e3b_stage1_cgof2_eligible_rr"]],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
