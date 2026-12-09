"""Tests for Gate 4 deterministic quality & content parity linter."""

from __future__ import annotations

from pathlib import Path

from kpf_os.quality_gate import run_quality_gate


def _write_clean_product(product_dir: Path) -> None:
    (product_dir / "manuscript").mkdir(parents=True, exist_ok=True)
    (product_dir / "assets").mkdir(parents=True, exist_ok=True)
    (product_dir / "qa").mkdir(parents=True, exist_ok=True)

    prose = (
        "# Chapter 1: Stop Losing Revenue on Rejected Forms\n\n"
        "Outcome: Submit a clean credentialing packet on the first attempt.\n\n"
        "Steps: Open the master tracker, run the go no go gate, follow the sequence checklist, "
        "quantify your delay cost in the worksheet, and sign off with the verification sheet. "
        "If a payer rejects your NPI linkage, it depends on whether your taxonomy code matches "
        "NPPES — use the Decision tree in section two to choose the exact resubmission path.\n\n"
        + ("Clear declarative operator guidance cuts rework and saves real hours every single week. " * 18)
        + "\n\nExample: Practice A eliminated a 90-day hold by matching taxonomy code 1041C0700X.\n\n"
        "Verification: Confirm CAQH status shows Active and attested within 24 hours.\n"
    )
    (product_dir / "manuscript" / "ch01.md").write_text(prose, encoding="utf-8")

    # Non-prose helper files should be ignored safely
    (product_dir / "manuscript" / "draft_log.md").write_text("# Log\nDrafted ch01.\n", encoding="utf-8")
    (product_dir / "manuscript" / "ch01_summary.md").write_text("Short 200-word summary.", encoding="utf-8")

    # 5-Asset Rule files using valid {{BUYER_INPUT:...}} syntax
    assets = {
        "01_master_tracker.csv": "payer,status,date\n{{BUYER_INPUT: Payer Name}},Pending,{{BUYER_INPUT: YYYY-MM-DD}}\n" * 4,
        "02_go_no_go_gate.md": "# Go/No-Go Gate\nCheck NPI for {{BUYER_INPUT: Practice Name}} before submitting any packet.\n" * 2,
        "03_sequence_checklist.md": "# Sequence Checklist\nComplete step one before step two for {{BUYER_INPUT: State}}.\n" * 2,
        "04_worksheet.md": "# Cost Worksheet\nEnter hourly rate {{BUYER_INPUT: USD}} and multiply by delayed weeks.\n" * 2,
        "05_verification_sheet.md": "# Verification Sheet\nConfirm receipt ID {{BUYER_INPUT: Receipt}} matches portal log.\n" * 2,
    }
    for fname, body in assets.items():
        (product_dir / "assets" / fname).write_text(body, encoding="utf-8")

    (product_dir / "qa" / "adversarial_review.md").write_text(
        "# Adversarial Refund-Risk Review\n\n"
        "Reviewed all sections for buyer confusion, missing math, and Register B drift. "
        "All critical issues were resolved directly in canonical chapters and verified.\n\n"
        "- [x] [P1-1] Clarified CAQH attestation step with exact portal screen check.\n",
        encoding="utf-8",
    )


def test_clean_product_passes_gate_4(tmp_path: Path) -> None:
    product = tmp_path / "clean-prod"
    _write_clean_product(product)
    report = run_quality_gate(product)
    assert report.passed is True, report.errors
    assert report.chapter_count == 1
    assert report.total_words >= 150


def test_empty_product_with_only_draft_log_fails(tmp_path: Path) -> None:
    product = tmp_path / "empty-prod"
    (product / "manuscript").mkdir(parents=True)
    (product / "manuscript" / "draft_log.md").write_text("# Draft Log\n", encoding="utf-8")
    report = run_quality_gate(product)
    assert report.passed is False
    assert any("No canonical chapter files" in e for e in report.errors)


def test_kill_signal_and_unguarded_it_depends_fail(tmp_path: Path) -> None:
    product = tmp_path / "slop-prod"
    _write_clean_product(product)
    ch = product / "manuscript" / "ch01.md"
    ch.write_text(
        ch.read_text(encoding="utf-8")
        + "\nLet us delve into this landscape. In short, it depends on various factors.\n",
        encoding="utf-8",
    )
    report = run_quality_gate(product)
    assert report.passed is False
    assert any("delve" in e for e in report.errors)
    assert any("it depends" in e for e in report.errors)


def test_unfinished_placeholder_fails_while_buyer_input_passes(tmp_path: Path) -> None:
    product = tmp_path / "placeholder-prod"
    _write_clean_product(product)
    asset = product / "assets" / "04_worksheet.md"
    asset.write_text(
        asset.read_text(encoding="utf-8") + "\n[PLACEHOLDER: add formula later]\n",
        encoding="utf-8",
    )
    report = run_quality_gate(product)
    assert report.passed is False
    assert any("PLACEHOLDER" in e for e in report.errors)


def test_open_p1_blocker_in_adversarial_review_fails(tmp_path: Path) -> None:
    product = tmp_path / "p1-prod"
    _write_clean_product(product)
    (product / "qa" / "adversarial_review.md").write_text(
        "# Adversarial Review\n\nDetailed refund risk audit completed with one blocking issue remaining.\n\n"
        "- [ ] [P1-1] Missing state-specific Medicaid exception table in Chapter 1.\n"
        + ("Extra review context to exceed word floor. " * 8),
        encoding="utf-8",
    )
    report = run_quality_gate(product)
    assert report.passed is False
    assert any("unresolved P1 blocker" in e for e in report.errors)
