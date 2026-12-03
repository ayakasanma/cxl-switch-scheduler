#!/usr/bin/env python3
"""Offline preparation of comparable FastX SAED32 + Formality bundles for unified switch_top.

Binds cryptographically to the verified Step 2 RTL archive under
artifacts/implementation/v11.1-unified-switch-rtl-20261129/{manifest.json, sources.zip},
and prepares 6 comparable bundles (unified RR1 and unified Stage 2 CGOF across N=4, 8, 16)
using identical SAED32 RVT library, 25 ns ForQA cap075 v2 profile, DC/PT scripts, and
shared switch_top FIFO/out_hold boundary. Never contacts FastX or bundles .db/licenses.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import io
import json
from pathlib import Path
from pathlib import PurePosixPath
import sys
import tarfile
from typing import Any
import zipfile

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import prepare_ppa_run as base  # noqa: E402
import prepare_revision_cgof_ppa as cgof_ppa  # noqa: E402

DEFAULT_LIBRARY = (
    "/software/Synopsys-2024_x86_64/lynxnxt/W-2024.09/fpm_FC_saed32/"
    "SAED32_data/lib/rvt/liberty/db_nldm/saed32rvt_tt0p78v25c.db"
)
PROFILE_REL = "syn/profiles/saed32-rvt-tt-25ns-forqa-cap075-v2.json"
DEFAULT_RTL_DIR = ROOT / "artifacts/implementation/v11.1-unified-switch-rtl-20261129"
DEFAULT_OUT_DIR = ROOT / "artifacts/fastx/v11.1-unified-prep-20261129"
N_VALUES = (4, 8, 16)
VARIANTS = ("rr1", "stage2")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def verify_rtl_seal(rtl_dir: Path, root: Path = ROOT) -> tuple[dict[str, Any], list[str]]:
    """Verify Step 2 RTL manifest status, sources.zip SHA-256, and live RTL working-tree hashes."""
    manifest_path = rtl_dir / "manifest.json"
    zip_path = rtl_dir / "sources.zip"
    if not manifest_path.is_file() or not zip_path.is_file():
        raise FileNotFoundError(f"Missing verified RTL manifest/sources.zip under {rtl_dir}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("status") != "PASS":
        raise ValueError(f"Unified switch_top RTL manifest status is {manifest.get('status')!r}, not 'PASS'")
    if manifest.get("top_module") != base.TOP_MODULE:
        raise ValueError(f"Unexpected RTL top_module: {manifest.get('top_module')!r}")

    zip_bytes = zip_path.read_bytes()
    if sha256_bytes(zip_bytes) != manifest.get("sources_zip_sha256"):
        raise ValueError("Unified RTL sources.zip SHA-256 mismatch against manifest.json")

    sources = base.parse_filelist(root)
    if sources != manifest.get("rtl_filelist_order"):
        raise ValueError("Working-tree rtl/filelist_switch.f differs from verified RTL manifest")

    pinned_hashes = manifest.get("source_files", {})
    with zipfile.ZipFile(io.BytesIO(zip_bytes), "r") as zf:
        zip_members = set(zf.namelist())
        for rel in sources + [base.FILELIST]:
            live_bytes = base.safe_repo_file(root, rel).read_bytes()
            live_sha = sha256_bytes(live_bytes)
            if pinned_hashes.get(rel) != live_sha:
                raise ValueError(f"Working-tree file {rel} modified since RTL verification")
            if rel not in zip_members:
                raise ValueError(f"Sealed sources.zip missing {rel}")
            if sha256_bytes(zf.read(rel)) != live_sha:
                raise ValueError(f"Sealed sources.zip member {rel} differs from verified hash")

    return manifest, sources


def variant_params(variant: str, n_src: int) -> dict[str, Any]:
    """Build resolved switch_top parameters and structural guards for unified RR1 vs Stage 2."""
    if n_src not in N_VALUES:
        raise ValueError(f"Unsupported N_SRC={n_src}")
    ref_rr = base.parameters("rr", n_src, rr_quantum=1)
    desc_bits = n_src * base.FIFO_DEPTH * base.DESC_W
    ts_upper = n_src * base.FIFO_DEPTH * (base.DESC_W + base.TS_W)
    if variant == "rr1":
        policy_code = 1
        rr_q = 1
        policy_name = "rr1"
        policy_module = "cxl_rr_sched"
        forbidden = ["cxl_fcfs_sel", "cxl_fai_main_sched", "cxl_cgof_sched"]
        variant_desc = "Unified switch_top RR1 (POLICY=1, RR_QUANTUM=1)"
    elif variant == "stage2":
        policy_code = 4
        rr_q = 10
        policy_name = "cgof-stage2"
        policy_module = "cxl_cgof_sched"
        forbidden = ["cxl_fcfs_sel", "cxl_rr_sched", "cxl_fai_main_sched"]
        variant_desc = "Unified switch_top Stage 2 CGOF (POLICY=4, 2:1 eligible RR, L_TS_EN=0)"
    else:
        raise ValueError(f"Unsupported variant {variant!r}")

    return {
        "top_module": base.TOP_MODULE,
        "policy_name": policy_name,
        "N_SRC": n_src,
        "POLICY": policy_code,
        "RR_QUANTUM": rr_q,
        "FAI_W": base.FAI_W,
        "D": base.FIFO_DEPTH,
        "M": 1,
        "DESC_W": base.DESC_W,
        "elab_parameters": f"N_SRC={n_src},POLICY={policy_code},RR_QUANTUM={rr_q},FAI_W={base.FAI_W}",
        "arrival_metadata": False,
        "expected": {
            "fifo_instances": n_src,
            "out_hold_instances": 1,
            "descriptor_storage_bits": desc_bits,
            "timestamp_storage_bits": 0,
            "min_register_bits": desc_bits,
            "max_register_bits_exclusive": ts_upper,
            "policy_module": policy_module,
            "forbidden_modules": forbidden,
            "port_bits": dict(ref_rr["expected"]["port_bits"]),
            "timed_input_bits": ref_rr["expected"]["timed_input_bits"],
        },
        "variant": variant_desc,
    }


def render_formal_tcl(n_src: int, policy_code: int, rr_quantum: int, root: Path = ROOT) -> bytes:
    """Render unified switch_top Formality script from the audited equivilence template."""
    template = base.safe_repo_file(root, cgof_ppa.TEMPLATE).read_bytes()
    if sha256_bytes(template) != cgof_ppa.TEMPLATE_SHA:
        raise ValueError("Audited Formality template hash changed")
    text = template.decode("ascii")
    text = cgof_ppa.replace_once(
        text,
        "$PARAM_N_SRC ni {8 16} || $PARAM_POLICY != 2 ||\n"
        "     $PARAM_RR_QUANTUM != 10 || $PARAM_FAI_W != 5000000",
        f'$TOP_MODULE ne "switch_top" || $PARAM_N_SRC != {n_src} || $PARAM_POLICY != {policy_code} ||\n'
        f"     $PARAM_RR_QUANTUM != {rr_quantum} || $PARAM_FAI_W != {base.FAI_W}",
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
        f"r:/WORK/switch_top_N_SRC${{PARAM_N_SRC}}_POLICY${{PARAM_POLICY}}_RR_QUANTUM{rr_quantum}_FAI_W{base.FAI_W}",
    )
    text = cgof_ppa.replace_once(
        text,
        " redirect reports/unmatched.rpt {report_unmatched_points}",
        " redirect reports/undriven-after-match.rpt {report_undriven_nets}\n"
        " redirect reports/unmatched.rpt {report_unmatched_points}",
    )
    return text.encode("ascii")


def render_formal_sh(sources: list[str], library: str, library_sha256: str) -> bytes:
    """Render Formality wrapper covering all 8 unified RTL sources + run artifacts (LF only)."""
    formal_inputs = sources + [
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
        raise ValueError("run-formal.sh must use LF line endings")
    return script.encode("ascii")


def write_tar_exec(path: Path, top: str, files: dict[str, bytes], mtime: int) -> None:
    """Write deterministic USTAR payload.tar with executable permissions on run.sh and run-formal.sh."""
    directories = sorted({str(PurePosixPath(name).parent) for name in files} - {"."})
    with path.open("xb") as handle, tarfile.open(fileobj=handle, mode="w", format=tarfile.USTAR_FORMAT) as archive:
        def entry(name: str, kind: bytes, mode: int, size: int = 0) -> tarfile.TarInfo:
            info = tarfile.TarInfo(f"{top}/{name}" if name else top)
            info.type, info.mode, info.size, info.mtime = kind, mode, size, mtime
            info.uid = info.gid = 0
            info.uname = info.gname = ""
            return info

        archive.addfile(entry("", tarfile.DIRTYPE, 0o755))
        expanded: set[str] = set()
        for directory in directories:
            parts = PurePosixPath(directory).parts
            for idx in range(1, len(parts) + 1):
                prefix = "/".join(parts[:idx])
                if prefix not in expanded:
                    expanded.add(prefix)
                    archive.addfile(entry(prefix, tarfile.DIRTYPE, 0o755))
        for name in sorted(files):
            data = files[name]
            mode = 0o755 if name in ("run.sh", "run-formal.sh") else 0o644
            archive.addfile(entry(name, tarfile.REGTYPE, mode, len(data)), io.BytesIO(data))


def prepare_one(
    *,
    variant: str,
    n_src: int,
    library: str,
    profile: dict[str, Any],
    profile_raw: bytes,
    profile_sha: str,
    sources: list[str],
    rtl_manifest: dict[str, Any],
    rtl_manifest_sha: str,
    out_dir: Path,
    root: Path = ROOT,
) -> dict[str, Any]:
    target = base.claim_output(out_dir, root)
    params = variant_params(variant, n_src)
    run_name = f"cxl-ppa-syn-unified-{variant}-n{n_src}"
    run_cfg = base.run_config("syn", run_name, params, library, sources, profile, profile_sha)

    exported: dict[str, bytes] = {}
    records: list[dict[str, Any]] = []
    state = base.source_state(root)
    head = state["head"]
    for name, role in (
        [(s, "rtl") for s in sources]
        + [(base.FILELIST, "filelist"), (base.APPROVAL, "approval"), (base.DC_SCRIPT, "flow"), (base.PT_SCRIPT, "flow")]
    ):
        data = base.safe_repo_file(root, name).read_bytes()
        exported[name] = data
        records.append(
            {
                "path": name,
                "role": role,
                "sha256": sha256_bytes(data),
                "bytes": len(data),
                "git_blob": base.git_blob_id(data),
                "tracked_in_head": base.head_blob(root, head, name) is not None,
            }
        )

    approval = base.approval_record(exported[base.APPROVAL])
    gen_bytes = base.safe_repo_file(root, "scripts/prepare_v11_1_unified_fastx.py").read_bytes()
    manifest_obj = {
        "schema": "cxl-v11.1-unified-switch-ppa-prep-v1",
        "generator": "scripts/prepare_v11_1_unified_fastx.py",
        "generator_sha256": sha256_bytes(gen_bytes),
        "prepared_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "run_name": run_name,
        "mode": "syn",
        "variant": variant,
        "parameters": params,
        "rtl_verification_seal": {
            "manifest_path": "artifacts/implementation/v11.1-unified-switch-rtl-20261129/manifest.json",
            "manifest_sha256": rtl_manifest_sha,
            "sources_zip_sha256": rtl_manifest["sources_zip_sha256"],
            "status": rtl_manifest["status"],
        },
        "source": {
            **state,
            "filelist_order": sources,
            "files": records,
            "approval": approval,
        },
        "target_library": {
            "remote_path": library,
            "basename": PurePosixPath(library).name,
            "sha256": profile["library"]["sha256"],
            "content_bundled": False,
        },
        "profile": {
            "path": PROFILE_REL,
            "profile_id": profile["profile_id"],
            "status": profile["status"],
            "canonical_sha256": profile_sha,
        },
    }

    run_sh = base.render_run_sh(
        {
            "RUN_NAME": run_name,
            "MODE": "syn",
            "TARGET_LIBRARY": library,
            "LIBRARY_SHA256": profile["library"]["sha256"],
            "PROFILE_STATUS": profile["status"],
            "NETLIST": base.NETLIST,
            "SDC": base.SDC,
        }
    )
    equiv_tcl = render_formal_tcl(n_src, params["POLICY"], params["RR_QUANTUM"], root)
    formal_sh = render_formal_sh(sources, library, profile["library"]["sha256"])
    files: dict[str, bytes] = {
        **exported,
        "run_config.tcl": run_cfg,
        "parameters.json": json.dumps(params, indent=2).encode("ascii") + b"\n",
        "profile.json": profile_raw,
        "manifest.json": json.dumps(manifest_obj, indent=2).encode("ascii") + b"\n",
        "run.sh": run_sh,
        "equiv.tcl": equiv_tcl,
        "run-formal.sh": formal_sh,
        "expected/dc_status.rpt": base.dc_marker("syn", run_name, params),
        "expected/pt_status.rpt": base.pt_marker(run_name),
        "expected/dc_required.txt": ("\n".join(base.DC_REQUIRED_SYN) + "\n").encode("ascii"),
        "expected/pt_required.txt": ("\n".join(base.PT_REQUIRED) + "\n").encode("ascii"),
    }
    sha_lines = "".join(f"{sha256_bytes(files[k])}  {k}\n" for k in sorted(files)).encode("ascii")
    files["SHA256SUMS"] = sha_lines
    base.check_payload(files)

    payload_dir = target / "payload" / run_name
    for rel, data in files.items():
        dst = payload_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(data)
        if rel in ("run.sh", "run-formal.sh"):
            dst.chmod(0o755)

    tar_path = target / "payload.tar"
    write_tar_exec(tar_path, run_name, files, state["head_commit_time"])
    tar_sha = sha256_bytes(tar_path.read_bytes())

    return {
        "variant": variant,
        "n_src": n_src,
        "run_name": run_name,
        "elab_parameters": params["elab_parameters"],
        "policy_module": params["expected"]["policy_module"],
        "forbidden_modules": params["expected"]["forbidden_modules"],
        "output_dir": target.relative_to(root).as_posix() if target.is_relative_to(root) else target.as_posix(),
        "payload_tar": tar_path.relative_to(root).as_posix() if tar_path.is_relative_to(root) else tar_path.as_posix(),
        "payload_tar_sha256": tar_sha,
        "source_manifest_sha256": sha256_bytes(files["manifest.json"]),
        "equiv_tcl_sha256": sha256_bytes(equiv_tcl),
        "formal_sh_sha256": sha256_bytes(formal_sh),
        "min_register_bits": params["expected"]["min_register_bits"],
        "max_register_bits_exclusive": params["expected"]["max_register_bits_exclusive"],
        "formal_reference": f"r:/WORK/switch_top_N_SRC{n_src}_POLICY{params['POLICY']}_RR_QUANTUM{params['RR_QUANTUM']}_FAI_W{base.FAI_W}",
    }


def prepare_all(
    *,
    library: str = DEFAULT_LIBRARY,
    rtl_dir: Path = DEFAULT_RTL_DIR,
    out_dir: Path = DEFAULT_OUT_DIR,
    root: Path = ROOT,
) -> dict[str, Any]:
    library = base.validate_library(library)
    profile_path = base.safe_repo_file(root, PROFILE_REL)
    profile, profile_raw = base.load_profile(profile_path, library)
    profile_sha = sha256_bytes(base.canonical_json(profile))
    if profile_sha != base.ALG2_PROFILE_SHA256:
        raise ValueError(f"Profile canonical SHA-256 mismatch: {profile_sha}")

    rtl_manifest, sources = verify_rtl_seal(rtl_dir, root)
    rtl_manifest_sha = sha256_bytes((rtl_dir / "manifest.json").read_bytes())

    out_dir = out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    runs: list[dict[str, Any]] = []
    for variant in VARIANTS:
        (out_dir / variant).mkdir(parents=True, exist_ok=True)
        for n_src in N_VALUES:
            runs.append(
                prepare_one(
                    variant=variant,
                    n_src=n_src,
                    library=library,
                    profile=profile,
                    profile_raw=profile_raw,
                    profile_sha=profile_sha,
                    sources=sources,
                    rtl_manifest=rtl_manifest,
                    rtl_manifest_sha=rtl_manifest_sha,
                    out_dir=out_dir / variant / f"n{n_src}",
                    root=root,
                )
            )

    prep_manifest = {
        "schema": "cxl-v11.1-unified-fastx-prep-manifest-v1",
        "status": "PREPARED_NOT_RUN",
        "prepared_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "top_module": base.TOP_MODULE,
        "filelist": base.FILELIST,
        "rtl_filelist_order": sources,
        "rtl_verification_seal": {
            "manifest_path": rtl_dir.relative_to(root).as_posix() + "/manifest.json",
            "manifest_sha256": rtl_manifest_sha,
            "sources_zip_sha256": rtl_manifest["sources_zip_sha256"],
            "status": rtl_manifest["status"],
        },
        "profile_path": PROFILE_REL,
        "profile_canonical_sha256": profile_sha,
        "target_library": {
            "remote_path": library,
            "sha256": profile["library"]["sha256"],
            "content_bundled": False,
        },
        "runs": runs,
    }
    manifest_path = out_dir / "v11.1-unified-prep-manifest.json"
    manifest_path.write_text(json.dumps(prep_manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    return prep_manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--library", default=DEFAULT_LIBRARY)
    parser.add_argument("--rtl-dir", type=Path, default=DEFAULT_RTL_DIR)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    args = parser.parse_args(argv)
    manifest = prepare_all(library=args.library, rtl_dir=args.rtl_dir.resolve(), out_dir=args.out_dir.resolve())
    manifest_path = args.out_dir.resolve() / "v11.1-unified-prep-manifest.json"
    manifest_rel = (
        manifest_path.relative_to(ROOT).as_posix()
        if manifest_path.is_relative_to(ROOT)
        else manifest_path.as_posix()
    )
    print(
        json.dumps(
            {
                "status": manifest["status"],
                "manifest": manifest_rel,
                "manifest_sha256": sha256_bytes(manifest_path.read_bytes()),
                "n_runs": len(manifest["runs"]),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
