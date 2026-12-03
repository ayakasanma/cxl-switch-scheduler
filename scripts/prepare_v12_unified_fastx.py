#!/usr/bin/env python3
"""Prepare six offline SAED32 DC/PT and Formality bundles from the verified V12 RTL seal."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from io import BytesIO
import json
from pathlib import Path, PurePosixPath
import sys
import tarfile
import zipfile

sys.dont_write_bytecode = True

import prepare_v11_1_unified_fastx as template


ROOT, base = template.ROOT, template.base
DEFAULT_RTL = ROOT / "artifacts/implementation/v12-unified-switch-rtl-20261130"
DEFAULT_OUT = ROOT / "artifacts/fastx/v12-unified-prep-20261130"
MANIFEST = "v12-unified-prep-manifest.json"
VARIANTS = {"cgof": 5, "cgrr-ts": 6}
sha = template.sha256_bytes


def verified_sources(rtl_dir):
    manifest_path = rtl_dir / "manifest.json"
    manifest_bytes = manifest_path.read_bytes()
    manifest = json.loads(manifest_bytes)
    sources = base.parse_filelist(ROOT)
    members = sources + [base.FILELIST]
    hashes = manifest.get("source_files", {})
    if (
        manifest.get("schema") != "cxl-v12-unified-switch-rtl-v1"
        or manifest.get("status") != "PASS"
        or manifest.get("top_module") != base.TOP_MODULE
        or manifest.get("filelist") != base.FILELIST
        or manifest.get("rtl_filelist_order") != sources
        or set(hashes) != set(members)
    ):
        raise ValueError("Expected a passing V12 unified switch_top RTL seal with the exact filelist")
    zip_bytes = (rtl_dir / "sources.zip").read_bytes()
    zip_sha = sha(zip_bytes)
    if zip_sha != manifest.get("sources_zip_sha256"):
        raise ValueError("sources.zip SHA-256 mismatch")
    with zipfile.ZipFile(BytesIO(zip_bytes)) as archive:
        if sorted(archive.namelist()) != sorted(members):
            raise ValueError("Unexpected or duplicate members in sources.zip")
        exported = {name: archive.read(name) for name in members}
    for name, data in exported.items():
        if sha(data) != hashes[name] or data != base.safe_repo_file(ROOT, name).read_bytes():
            raise ValueError(f"Sealed and current RTL differ for {name}")
    seal = {
        "manifest_path": relative(manifest_path), "manifest_sha256": sha(manifest_bytes),
        "sources_zip_sha256": zip_sha, "status": "PASS",
    }
    return sources, exported, seal


def relative(path):
    return path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path.as_posix()


def parameters(variant, sources):
    policy = VARIANTS[variant]
    params = base.parameters("fai-main", sources)
    params.update(policy_name=variant, POLICY=policy,
                  elab_parameters=f"N_SRC={sources},POLICY={policy},RR_QUANTUM=10,FAI_W={base.FAI_W}")
    forbidden = ["cxl_rr_sched", "cxl_fai_main_sched", "cxl_fai_variant_sched"]
    if variant == "cgrr-ts":
        forbidden.append("cxl_fcfs_sel")
    params["expected"].update(policy_module="cxl_cgof_sched", forbidden_modules=forbidden,
                              expected_unread_registers=params["expected"]["timestamp_storage_bits"] + base.TS_W
                              if variant == "cgrr-ts" else 0)
    return params


def verify_payload(tar_path, run_name, files):
    with tarfile.open(tar_path) as archive:
        files_in_tar = [member for member in archive.getmembers() if not member.isdir()]
        if sorted(member.name for member in files_in_tar) != sorted(f"{run_name}/{name}" for name in files):
            raise ValueError(f"Invalid payload member inventory in {tar_path}")
        for member in files_in_tar:
            name = member.name.removeprefix(f"{run_name}/")
            mode = 0o755 if name in ("run.sh", "run-formal.sh") else 0o644
            if not member.isfile() or member.mode != mode or archive.extractfile(member).read() != files[name]:
                raise ValueError(f"Payload member differs from checked bytes: {member.name}")


def prepare_all(rtl_dir, out):
    library = base.validate_library(template.DEFAULT_LIBRARY)
    profile, profile_raw = base.load_profile(base.safe_repo_file(ROOT, template.PROFILE_REL), library)
    profile_sha = sha(base.canonical_json(profile))
    if profile_sha != base.ALG2_PROFILE_SHA256:
        raise ValueError(f"Profile canonical SHA-256 mismatch: {profile_sha}")
    sources, exported, seal = verified_sources(rtl_dir)
    roles = dict.fromkeys(sources, "rtl") | {base.FILELIST: "filelist", base.APPROVAL: "approval",
                                           base.DC_SCRIPT: "flow", base.PT_SCRIPT: "flow"}
    for name in (base.APPROVAL, base.DC_SCRIPT, base.PT_SCRIPT):
        exported[name] = base.safe_repo_file(ROOT, name).read_bytes()
    state = base.source_state(ROOT)
    records = [
        dict(path=name, role=roles[name], sha256=sha(data), bytes=len(data), git_blob=base.git_blob_id(data),
             tracked_in_head=base.head_blob(ROOT, state["head"], name) is not None)
        for name, data in exported.items()
    ]
    library_record = dict(remote_path=library, basename=PurePosixPath(library).name,
                          sha256=profile["library"]["sha256"], content_bundled=False)
    generator = Path(__file__).resolve()
    common = {
        "generator": relative(generator), "generator_sha256": sha(generator.read_bytes()),
        "prepared_utc": datetime.now(timezone.utc).isoformat(), "top_module": base.TOP_MODULE,
        "rtl_verification_seal": seal, "target_library": library_record,
    }
    out = base.claim_output(out, ROOT)
    runs = []
    for variant in VARIANTS:
        (out / variant).mkdir()
        for n_src in template.N_VALUES:
            params = parameters(variant, n_src)
            run_name = f"cxl-ppa-syn-unified-{variant}-n{n_src}"
            target = base.claim_output(out / variant / f"n{n_src}", ROOT)
            payload = target / "payload" / run_name
            manifest = common | {
                "schema": "cxl-v12-unified-switch-ppa-prep-v1", "run_name": run_name, "mode": "syn",
                "variant": variant, "parameters": params,
                "source": state | {"filelist_order": sources, "files": records,
                                   "approval": base.approval_record(exported[base.APPROVAL])},
                "profile": {"path": template.PROFILE_REL, "profile_id": profile["profile_id"],
                            "status": profile["status"], "canonical_sha256": profile_sha},
            }
            files = exported | {
                "run_config.tcl": base.run_config("syn", run_name, params, library, sources, profile, profile_sha),
                "manifest.json": (json.dumps(manifest, indent=2) + "\n").encode("ascii"),
                "parameters.json": (json.dumps(params, indent=2) + "\n").encode("ascii"),
                "profile.json": profile_raw,
                "run.sh": base.render_run_sh({
                    "RUN_NAME": run_name, "MODE": "syn", "TARGET_LIBRARY": library,
                    "LIBRARY_SHA256": library_record["sha256"], "PROFILE_STATUS": profile["status"],
                    "NETLIST": base.NETLIST, "SDC": base.SDC,
                }),
                "equiv.tcl": template.render_formal_tcl(n_src, params["POLICY"], params["RR_QUANTUM"]),
                "run-formal.sh": template.render_formal_sh(sources, library, library_record["sha256"]),
                "expected/dc_status.rpt": base.dc_marker("syn", run_name, params),
                "expected/pt_status.rpt": base.pt_marker(run_name),
                "expected/dc_required.txt": ("\n".join(base.DC_REQUIRED_SYN) + "\n").encode("ascii"),
                "expected/pt_required.txt": ("\n".join(base.PT_REQUIRED) + "\n").encode("ascii"),
            }
            files["SHA256SUMS"] = "".join(f"{sha(files[name])}  {name}\n" for name in sorted(files)).encode("ascii")
            base.check_payload(files)
            for name, data in files.items():
                if b"\r" in data or b"\xc2\xb7" in data:
                    raise ValueError(f"Nonconforming text in {name}")
                path = payload / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
                if name in ("run.sh", "run-formal.sh"):
                    path.chmod(0o755)
            tar_path = target / "payload.tar"
            template.write_tar_exec(tar_path, run_name, files, state["head_commit_time"])
            verify_payload(tar_path, run_name, files)
            runs.append({
                "variant": variant, "n_src": n_src, "run_name": run_name,
                "output_dir": relative(target), "payload_tar": relative(tar_path),
                "payload_tar_sha256": sha(tar_path.read_bytes()),
                "source_manifest_sha256": sha(files["manifest.json"]),
                "equiv_tcl_sha256": sha(files["equiv.tcl"]), "formal_sh_sha256": sha(files["run-formal.sh"]),
                "elab_parameters": params["elab_parameters"],
                "formal_reference": f"r:/WORK/switch_top_N_SRC{n_src}_POLICY{params['POLICY']}_RR_QUANTUM10_FAI_W5000000",
                **{key: params["expected"][key] for key in (
                    "policy_module", "forbidden_modules", "min_register_bits", "max_register_bits_exclusive",
                    "timestamp_storage_bits", "expected_unread_registers",
                )},
            })
    manifest_path = out / MANIFEST
    manifest = common | {
        "schema": "cxl-v12-unified-fastx-prep-manifest-v1", "status": "PREPARED_NOT_RUN",
        "remote_execution_authorized": False, "filelist": base.FILELIST, "rtl_filelist_order": sources,
        "profile_path": template.PROFILE_REL, "profile_canonical_sha256": profile_sha, "runs": runs,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    return dict(status=manifest["status"], manifest=relative(manifest_path),
                manifest_sha256=sha(manifest_path.read_bytes()), n_runs=len(runs))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rtl-dir", type=Path, default=DEFAULT_RTL)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    print(json.dumps(prepare_all(args.rtl_dir.resolve(), args.out_dir.resolve()), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
