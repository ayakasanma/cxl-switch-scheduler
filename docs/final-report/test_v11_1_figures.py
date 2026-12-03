"""Unit, integrity, and readability-compliance tests for V11.1 figures, tables, and prose."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re

import pytest

import generate_v11_1_figures as fig11_1

STEMS = (
    "arch-3panel-v11_1",
    "request-delay-v11_1",
    "trained-bursts-v11_1",
    "matched-share-v11_1",
    "multihost-v11_1",
    "hardware-pareto-v11_1",
    "multiheavy-scaling-v11_1",
    "closedloop-apps-v11_1",
    "slo-goodput-v11_1",
)
BODY_TEX = fig11_1.HERE / "sections" / "hotnets-body-v11_1.tex"
APP_TEX = fig11_1.HERE / "sections" / "appendix-v11_1.tex"


@pytest.fixture(scope="module")
def evidence() -> dict:
    return fig11_1.collect()


def test_all_pinned_inputs_and_rtl_numbers(evidence: dict) -> None:
    for rel, expected in {**fig11_1.V11_PINS, **fig11_1.V11_1_PINS}.items():
        assert fig11_1.v10.sha(fig11_1.ROOT / rel) == expected
    rtl_rows = evidence["v11_rtl_by_id"]
    assert round(rtl_rows[("B1_H8", "CGOF (2:1, OF)")]["fct_mean"], 2) == 38.16
    assert round(rtl_rows[("B1_H8", "RR1")]["fct_mean"], 2) == 72.56
    assert round(rtl_rows[("B2_H4_T300", "CGOF (2:1, RR)")]["fct_mean"], 2) == 43.46
    assert round(rtl_rows[("B3_L085", "CGOF (2:1, OF)")]["slo_pass_rate"], 2) == 0.95

    b1c = evidence["b1_ctrl_by_id"]
    assert round(b1c[("B1_CTRL_H8", "RR1")]["fct_mean"], 2) == 68.38
    assert round(b1c[("B1_CTRL_H8", "CGOF (2:1, RR)")]["fct_mean"], 2) == 36.51
    assert abs(evidence["b1_ctrl_fits"]["RR1"]["slope"] - 7.483) < 0.005
    assert abs(evidence["b1_ctrl_fits"]["CGOF (2:1, RR)"]["slope"] - 3.503) < 0.005


def test_v11_1_tex_macros_and_hygiene(evidence: dict) -> None:
    tex_generated = fig11_1.make_tex(evidence)
    tex_disk = fig11_1.TEX.read_text(encoding="utf-8")
    assert tex_generated == tex_disk
    assert "\r" not in tex_disk
    assert "\u00b7" not in tex_disk
    for macro in (
        r"\VElevenOneHardwareTable",
        r"\VElevenOneBCtrlTable",
        r"\VElevenOneBAcctTable",
        r"\VElevenOneShaTable",
        r"\VElevenBOneTable",
        r"\VElevenBTwoTable",
        r"\VElevenBThreeTable",
        r"\StageTwoAreaCutPctVsOf",
        r"\StageTwoSlackUnifiedNs",
    ):
        assert macro in tex_disk


def test_abstract_word_count_and_terminology() -> None:
    body = BODY_TEX.read_text(encoding="utf-8")
    app = APP_TEX.read_text(encoding="utf-8")
    assert "\r" not in body and "\u00b7" not in body
    assert "\r" not in app and "\u00b7" not in app

    m = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", body, re.S)
    assert m is not None
    abstract_raw = m.group(1)
    assert r"\item" not in abstract_raw and r"\begin{" not in abstract_raw

    # Expand scalar macros from generated tex if available before counting words
    abstract_clean = abstract_raw
    if fig11_1.TEX.is_file():
        tex_disk = fig11_1.TEX.read_text(encoding="utf-8")
        mm = re.search(r"\\newcommand\{\\StageTwoAreaCutPctVsOf\}\{([^}]+)\}", tex_disk)
        if mm:
            abstract_clean = abstract_clean.replace(r"\StageTwoAreaCutPctVsOf", mm.group(1))
    # Strip TeX formatting wrappers while keeping plain words & percentages
    abstract_plain = (
        abstract_clean.replace("~", " ")
        .replace(r"\%", "%")
        .replace("$", "")
    )
    abstract_plain = re.sub(r"\\(?:textbf|emph|texttt)\{([^}]*)\}", r"\1", abstract_plain)
    words = re.findall(r"[A-Za-z0-9%.:=()/+-]+", abstract_plain)
    assert 130 <= len(words) <= 170, f"Abstract word count {len(words)} outside [130, 170]"

    for forbidden in (
        "2,100", "20 seeds", "11/11", "420", "12.35", "16.65", "21.45", "28.10",
        "2.125", "2.83", "0.30", "0.40", "0.85", "+21.4", "+31.5", "8,224",
        "11.399", "6.24",
    ):
        assert forbidden not in abstract_clean, f"Banned Abstract token {forbidden!r}"

    # Part III / VIII / IX manuscript terminology checks
    assert "Burst non-fragmentation" not in body
    assert not re.search(r"eliminate[sd]?\s+(?:RR1's\s+)?linear", body, re.I)
    assert "with ample timing margin" not in body
    assert "leads all \\emph{Sparse-facing} latency metrics at $H=8$" in body
    assert "while CGOF and RR1" in body
    assert "1.249" in body


def test_v11_1_manifest_and_figure_files() -> None:
    manifest = json.loads(fig11_1.MANIFEST.read_text(encoding="utf-8"))
    assert manifest["schema"] == "cxl-v11.1-figures/1"
    assert manifest["status"] == "PASS"
    assert "\u00b7" not in json.dumps(manifest)
    expected_outputs = {
        *[f"docs/final-report/generated/figures/v11_1/{stem}.{ext}" for stem in STEMS for ext in ("pdf", "png")],
        "docs/final-report/generated/v11_1_results.tex",
    }
    assert set(manifest["outputs"]) == expected_outputs
    for rel, recorded_sha in manifest["outputs"].items():
        path = fig11_1.ROOT / rel
        assert path.is_file()
        assert hashlib.sha256(path.read_bytes()).hexdigest() == recorded_sha


def test_closedloop_ci_bars_visible_config() -> None:
    src = (fig11_1.HERE / "generate_v11_1_figures.py").read_text(encoding="utf-8")
    m = re.search(r"def plot_closedloop_apps\(.*?\n(?=def )", src, re.S)
    assert m is not None
    block = m.group(0)
    assert block.count("errorbar(") >= 2
    for kw in re.findall(r"elinewidth=([0-9.]+)", block):
        assert float(kw) >= 1.2
    for kw in re.findall(r"capsize=([0-9.]+)", block):
        assert float(kw) >= 2.5


def test_render_to_isolated_tmp_dir(evidence: dict, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(fig11_1, "OUT", tmp_path)
    fig11_1.style()
    fig11_1.plot_arch_3panel()
    fig11_1.plot_request_delay(evidence)
    fig11_1.plot_trained_bursts(evidence)
    fig11_1.plot_matched_share(evidence)
    fig11_1.plot_multihost(evidence)
    fig11_1.plot_hardware_pareto(evidence)
    fig11_1.plot_multiheavy_scaling(evidence)
    fig11_1.plot_closedloop_apps(evidence)
    fig11_1.plot_slo_goodput(evidence)

    assert [p.stem for p in sorted(tmp_path.glob("*.pdf"))] == sorted(STEMS)
    assert [p.stem for p in sorted(tmp_path.glob("*.png"))] == sorted(STEMS)
