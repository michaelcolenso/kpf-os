"""End-to-end tests for lean scaffold, single-source build, Gate 5 launch check, and Living Updates."""

from __future__ import annotations

from pathlib import Path
import shutil
import zipfile

from kpf_os.builder import build_product, markdown_to_typst
from kpf_os.launch_check import run_launch_check
from kpf_os.scaffold import scaffold_product
from kpf_os.updates import classify_update_signal


def test_markdown_to_typst_tables_rules_blanks_and_underscores() -> None:
    sample = (
        "# Scorecard\n\n"
        "Use `my_code_id` and field snake_case_name with *care* carefully.\n\n"
        "**Opportunity:** _______________________________________________\n\n"
        "| Filter | Score | Notes |\n"
        "|---|---|---|\n"
        "| Buyer Clarity | 5 | Uses exact **trigger** ($29) |\n\n"
        "---\n\n"
        "> \"Hope is not a channel.\"\n\n"
        "---\n"
    )
    rendered = markdown_to_typst(sample)
    assert "#kpf-table(" in rendered
    assert "[*Filter*], [*Score*], [*Notes*]" in rendered
    assert "*trigger*" in rendered
    assert "_care_" in rendered
    assert "B_OPEN" not in rendered and "BOPEN" not in rendered
    assert "#blank-line()" in rendered
    assert "#kpf-rule()" in rendered
    assert "snake\\_case\\_name" in rendered
    assert "`my_code_id`" in rendered
    assert '#callout("\\"Hope is not a channel.\\"")' in rendered
    # Trailing chapter-end rule should be stripped cleanly
    assert not rendered.rstrip().endswith("#kpf-rule()")


def test_scaffold_build_and_launch_check_end_to_end(tmp_path: Path) -> None:
    repo_root = Path(__file__).resolve().parents[1]
    shutil.copytree(repo_root / "templates", tmp_path / "templates")

    product_dir = scaffold_product(
        tmp_path,
        slug="panel-playbook",
        title="Insurance Panel Playbook",
        niche="therapist insurance credentialing",
        price_usd=97.0,
        core_promise="Get credentialed on major insurance panels without 4-month rejections.",
        living=True,
    )

    (product_dir / "manuscript" / "ch01.md").write_text(
        "# Chapter 1: Pass CAQH First\n\n"
        "> Never submit an unattested profile.\n\n"
        "Complete every required field cleanly and store your tracking ID in the master tracker.\n",
        encoding="utf-8",
    )
    (product_dir / "updates" / "patches" / "2026-04-caqh-fee.md").write_text(
        "Updated portal link for quarterly re-attestation.\n",
        encoding="utf-8",
    )

    result = build_product(product_dir, repo_root=tmp_path)
    assert result.core_md.exists()
    assert result.typst_source.exists()
    assert result.asset_zip.exists()
    assert result.update_digest is not None and result.update_digest.exists()

    with zipfile.ZipFile(result.asset_zip, "r") as zf:
        names = set(zf.namelist())
        assert "QUICK_START.md" in names
        assert "assets/01_master_tracker.csv" in names
        assert "assets/05_verification_sheet.md" in names

    # Populate valid launch assets matching canonical title & price ($97)
    launch_dir = product_dir / "launch"
    filler = "Detailed operator copy grounded in verbatim customer language and clear outcomes. " * 6
    (launch_dir / "sales_page.md").write_text(
        f"# Insurance Panel Playbook\n\nPrice: $97 one-time purchase.\n\n{filler}",
        encoding="utf-8",
    )
    (launch_dir / "storefront_listing.md").write_text(
        f"Insurance Panel Playbook — $97 complete operational kit.\n\n{filler}",
        encoding="utf-8",
    )
    (launch_dir / "lead_magnet.md").write_text(f"# Free CAQH Pre-Flight Checklist\n\n{filler}", encoding="utf-8")
    (launch_dir / "launch_sequence.md").write_text(f"# 5-Post Community Launch Arc\n\n{filler}", encoding="utf-8")
    (launch_dir / "faq_and_objections.md").write_text(f"# Buyer FAQ & Objections\n\n{filler}", encoding="utf-8")

    launch_report = run_launch_check(product_dir)
    assert launch_report.passed is True, launch_report.errors

    # Introduce price drift ($79 instead of $97) and verify Gate 5 catches it
    (launch_dir / "sales_page.md").write_text(
        f"# Insurance Panel Playbook\n\nPrice: $79 one-time purchase.\n\n{filler}",
        encoding="utf-8",
    )
    drifted = run_launch_check(product_dir)
    assert drifted.passed is False
    assert any("$97" in err for err in drifted.errors)


def test_living_update_four_tier_classifier() -> None:
    assert classify_update_signal("Button label changed from Submit to Send").tier == "Cosmetic"
    tactical = classify_update_signal("State licensing fee increased from $150 to $195")
    assert tactical.tier == "Tactical"
    assert tactical.edit_core_manuscript is False
    structural = classify_update_signal("Payer introduced a mandatory step requiring site inspection")
    assert structural.tier == "Structural"
    assert structural.edit_core_manuscript is True
    invalidating = classify_update_signal("Legacy CAQH portal has been deprecated and shut down")
    assert invalidating.tier == "Invalidating"
    assert invalidating.edit_core_manuscript is True
