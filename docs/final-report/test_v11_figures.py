"""Unit and integrity tests for V11 publication figures, LaTeX tables, and manifest."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

import generate_v11_figures as fig11

STEMS = (
    "arch-3panel-v11",
    "request-delay-v11",
    "trained-bursts-v11",
    "matched-share-v11",
    "multihost-v11",
    "hardware-pareto-v11",
    "multiheavy-scaling-v11",
    "closedloop-apps-v11",
    "slo-goodput-v11",
)


@pytest.fixture(scope="module")
def evidence() -> dict:
    return fig11.collect()


def test_all_17_pinned_inputs_and_v11_rtl(evidence: dict) -> None:
    for rel, expected in fig11.V11_PINS.items():
        assert fig11.v10.sha(fig11.ROOT / rel) == expected
    rtl_rows = evidence["v11_rtl_by_id"]
    assert round(rtl_rows[("B1_H8", "CGOF (2:1, OF)")]["fct_mean"], 2) == 38.16
    assert round(rtl_rows[("B1_H8", "RR1")]["fct_mean"], 2) == 72.56
    assert round(rtl_rows[("B2_H4_T300", "CGOF (2:1, RR)")]["fct_mean"], 2) == 43.46
    assert round(rtl_rows[("B3_L085", "CGOF (2:1, OF)")]["slo_pass_rate"], 2) == 0.95


def test_v11_tex_macros_and_hygiene(evidence: dict) -> None:
    tex_generated = fig11.make_tex(evidence)
    tex_disk = fig11.TEX.read_text(encoding="utf-8")
    assert tex_generated == tex_disk
    assert "\r" not in tex_disk
    assert "\u00b7" not in tex_disk
    for macro in (
        r"\VElevenEtwoTable",
        r"\VElevenMultihostTable",
        r"\VElevenHardwareTable",
        r"\VElevenBOneTable",
        r"\VElevenBTwoTable",
        r"\VElevenBThreeTable",
    ):
        assert macro in tex_disk
    assert "38.16" in tex_disk and "72.56" in tex_disk


def test_v11_manifest_and_figure_files() -> None:
    manifest = json.loads(fig11.MANIFEST.read_text(encoding="utf-8"))
    assert manifest["schema"] == "cxl-v11-figures/1"
    assert manifest["status"] == "PASS"
    assert len(manifest["inputs"]) == 17
    assert "\u00b7" not in json.dumps(manifest)
    expected_outputs = {
        *[f"docs/final-report/generated/figures/v11/{stem}.{ext}" for stem in STEMS for ext in ("pdf", "png")],
        "docs/final-report/generated/v11_results.tex",
    }
    assert set(manifest["outputs"]) == expected_outputs
    for rel, recorded_sha in manifest["outputs"].items():
        path = fig11.ROOT / rel
        assert path.is_file()
        assert hashlib.sha256(path.read_bytes()).hexdigest() == recorded_sha
        if rel.endswith(".pdf"):
            assert path.read_bytes().startswith(b"%PDF-")
        elif rel.endswith(".png"):
            assert path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")


def test_render_to_isolated_tmp_dir(evidence: dict, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(fig11, "OUT", tmp_path)
    fig11.style()
    fig11.plot_arch_3panel()
    fig11.plot_request_delay(evidence)
    fig11.plot_trained_bursts(evidence)
    fig11.plot_matched_share(evidence)
    fig11.plot_multihost(evidence)
    fig11.plot_hardware_pareto(evidence)
    fig11.plot_multiheavy_scaling(evidence)
    fig11.plot_closedloop_apps(evidence)
    fig11.plot_slo_goodput(evidence)

    pdfs = sorted(tmp_path.glob("*.pdf"))
    pngs = sorted(tmp_path.glob("*.png"))
    assert [p.stem for p in pdfs] == sorted(STEMS)
    assert [p.stem for p in pngs] == sorted(STEMS)
