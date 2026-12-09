"""4-Tier Living Product Signal Classifier (Cosmetic / Tactical / Structural / Invalidating).

Rule: Facts change -> patches + monthly Update Digest; mental models change -> versions.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

UpdateTier = Literal["Cosmetic", "Tactical", "Structural", "Invalidating"]

INVALIDATING_KEYWORDS: tuple[str, ...] = (
    "deprecated",
    "shut down",
    "sunset",
    "repealed",
    "illegal",
    "banned",
    "discontinued",
    "no longer exists",
    "replaced entire",
)

STRUCTURAL_KEYWORDS: tuple[str, ...] = (
    "new workflow",
    "architecture change",
    "breaking change",
    "new requirement",
    "mandatory step",
    "pricing model changed",
    "eligibility changed",
    "major overhaul",
    "new stage",
)

TACTICAL_KEYWORDS: tuple[str, ...] = (
    "fee increased",
    "fee changed",
    "new form",
    "url moved",
    "link broken",
    "deadline changed",
    "threshold",
    "updated rate",
    "field renamed",
    "portal update",
)


@dataclass
class UpdateClassification:
    tier: UpdateTier
    recommended_action: str
    edit_core_manuscript: bool
    matched_rule: str


def classify_update_signal(text: str) -> UpdateClassification:
    """Deterministically classify a field/platform/regulatory change signal."""
    lower = text.lower()

    for kw in INVALIDATING_KEYWORDS:
        if kw in lower:
            return UpdateClassification(
                tier="Invalidating",
                recommended_action="Trigger major version (v2.0) rewrite or issue product sunset notice.",
                edit_core_manuscript=True,
                matched_rule=f"invalidating:{kw}",
            )

    for kw in STRUCTURAL_KEYWORDS:
        if kw in lower:
            return UpdateClassification(
                tier="Structural",
                recommended_action="Schedule minor version (v1.x) update to affected chapter and operational assets.",
                edit_core_manuscript=True,
                matched_rule=f"structural:{kw}",
            )

    for kw in TACTICAL_KEYWORDS:
        if kw in lower:
            return UpdateClassification(
                tier="Tactical",
                recommended_action="Write patch in updates/patches/ and compile Update_Digest (do NOT mutate core prose).",
                edit_core_manuscript=False,
                matched_rule=f"tactical:{kw}",
            )

    return UpdateClassification(
        tier="Cosmetic",
        recommended_action="Log in updates/signals/ and batch into the next scheduled digest (no immediate patch).",
        edit_core_manuscript=False,
        matched_rule="default:cosmetic",
    )
