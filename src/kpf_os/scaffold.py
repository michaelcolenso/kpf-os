"""Lean 10-file product workspace scaffolder (`kpf new <slug>`)."""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import yaml

from .models import ProductState


def scaffold_product(
    root: Path,
    *,
    slug: str,
    title: str,
    niche: str,
    price_usd: float,
    core_promise: str = "",
    living: bool = False,
    validation_mode: str = "commercial",
) -> Path:
    """Create a lean product folder under products/<slug>/ with zero 41-file bloat."""
    product_dir = root / "products" / slug
    if product_dir.exists():
        raise FileExistsError(f"Product directory already exists: {product_dir}")

    for sub in ("manuscript", "assets", "diagrams", "qa", "launch", "updates/signals", "updates/patches"):
        (product_dir / sub).mkdir(parents=True, exist_ok=True)

    state = ProductState(
        slug=slug,
        title=title,
        niche=niche,
        price_usd=price_usd,
        core_promise=core_promise or f"Solve {niche} in a fraction of the time without costly mistakes.",
        living=living,
        validation_mode=validation_mode,  # type: ignore[arg-type]
    )
    (product_dir / "state.yaml").write_text(
        yaml.safe_dump(state.model_dump(), sort_keys=False),
        encoding="utf-8",
    )

    templates_dir = root / "templates" / "product"
    if templates_dir.exists():
        for name in ("immutable_brief.md", "skeleton.yaml", "decision_ledger.md", "quick_start.md"):
            src = templates_dir / name
            if src.exists():
                content = src.read_text(encoding="utf-8")
                content = (
                    content.replace("__TITLE__", title)
                    .replace("__SLUG__", slug)
                    .replace("__NICHE__", niche)
                    .replace("__PRICE__", f"${int(price_usd) if float(price_usd).is_integer() else price_usd}")
                )
                (product_dir / name).write_text(content, encoding="utf-8")

    # Initialize empty knowledge_base.json ready for Stage 3 grounding
    kb_stub = {
        "niche": niche,
        "compliance_risk": "none",
        "disclaimer_required": False,
        "verified_facts": [],
        "contradictions": [],
        "pitfalls": [],
        "language_bank_consolidated": [],
    }
    (product_dir / "knowledge_base.json").write_text(
        json.dumps(kb_stub, indent=2) + "\n",
        encoding="utf-8",
    )

    # Copy structure-only 5-Asset skeletons from templates/shared-assets/
    shared_assets = root / "templates" / "shared-assets"
    if shared_assets.exists():
        for asset_file in sorted(shared_assets.iterdir()):
            if asset_file.is_file():
                shutil.copy2(asset_file, product_dir / "assets" / asset_file.name)

    return product_dir
