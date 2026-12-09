"""Deterministic Gate 5 Launch Consistency Auditor.

Verifies that product title, price, promise, launch copy, quick-start asset references,
and compiled dist/ bundles agree before going live.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
import yaml

from .models import ProductState

REQUIRED_LAUNCH_FILES: tuple[str, ...] = (
    "sales_page.md",
    "storefront_listing.md",
    "lead_magnet.md",
    "launch_sequence.md",
    "faq_and_objections.md",
)


@dataclass
class LaunchReport:
    passed: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def _format_price_variants(price_usd: float) -> list[str]:
    if price_usd.is_integer():
        whole = int(price_usd)
        return [f"${whole}", f"${whole}.00"]
    return [f"${price_usd:.2f}"]


def run_launch_check(product_dir: Path) -> LaunchReport:
    """Run deterministic Gate 5 cross-file launch readiness and consistency checks."""
    errors: list[str] = []
    warnings: list[str] = []

    state_file = product_dir / "state.yaml"
    if not state_file.exists():
        return LaunchReport(passed=False, errors=[f"Missing state.yaml in {product_dir}"])

    raw_state = yaml.safe_load(state_file.read_text(encoding="utf-8")) or {}
    try:
        state = ProductState.model_validate(raw_state)
    except Exception as exc:
        return LaunchReport(passed=False, errors=[f"Invalid state.yaml: {exc}"])

    # 1. Compiled dist/ deliverables must exist
    dist_dir = product_dir / "dist"
    expected_core_md = dist_dir / f"{state.slug}_Core_Guide.md"
    expected_asset_zip = dist_dir / f"{state.slug}_Asset_Pack.zip"
    if not expected_core_md.exists() or expected_core_md.stat().st_size == 0:
        errors.append(f"Missing compiled Core Guide in dist/: {expected_core_md.name} (run `kpf build`)")
    if not expected_asset_zip.exists() or expected_asset_zip.stat().st_size == 0:
        errors.append(f"Missing compiled Asset Pack ZIP in dist/: {expected_asset_zip.name} (run `kpf build`)")

    expected_pdf = dist_dir / f"{state.slug}_Core_Guide.pdf"
    if not expected_pdf.exists():
        warnings.append(
            f"Compiled PDF ({expected_pdf.name}) not present in dist/ (install `typst` and re-run `kpf build` for print PDF)"
        )

    # 2. Quick Start must exist and reference real asset filenames
    quick_start = product_dir / "quick_start.md"
    assets_dir = product_dir / "assets"
    actual_assets = (
        {p.name for p in assets_dir.rglob("*") if p.is_file() and not p.name.startswith(".")}
        if assets_dir.exists()
        else set()
    )
    if not quick_start.exists():
        errors.append("Missing quick_start.md (1-page 5/15/30-minute win activation guide)")
    else:
        qs_text = quick_start.read_text(encoding="utf-8")
        if len(qs_text.split()) < 40:
            errors.append("quick_start.md is too short (<40 words)")
        referenced_files = re.findall(r"`([A-Za-z0-9_.-]+\.(?:md|csv|html|pdf|xlsx))`", qs_text)
        for fname in referenced_files:
            if fname not in actual_assets:
                errors.append(f"quick_start.md references missing asset file: '{fname}'")

    # 3. Required launch copy files exist and match state.yaml title & price
    launch_dir = product_dir / "launch"
    price_variants = _format_price_variants(state.price_usd)
    for fname in REQUIRED_LAUNCH_FILES:
        fpath = launch_dir / fname
        if not fpath.exists():
            errors.append(f"Missing required launch asset: launch/{fname}")
            continue
        content = fpath.read_text(encoding="utf-8")
        if len(content.split()) < 30:
            errors.append(f"launch/{fname} appears incomplete (<30 words)")
        if fname in ("sales_page.md", "storefront_listing.md"):
            if state.title.lower() not in content.lower():
                errors.append(
                    f"launch/{fname} does not mention canonical product title '{state.title}'"
                )
            if not any(variant in content for variant in price_variants):
                errors.append(
                    f"launch/{fname} does not match canonical price {price_variants[0]} from state.yaml"
                )

    return LaunchReport(passed=not errors, errors=errors, warnings=warnings)
