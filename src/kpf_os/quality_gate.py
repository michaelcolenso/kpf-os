"""Deterministic Gate 4 Quality & Content Parity Linter.

Fixes key failure modes observed in predecessor repos:
- Never passes empty products when non-prose logs (draft_log.md, *_summary.md) exist.
- Distinguishes buyer fill-in tokens `{{BUYER_INPUT:...}}` (valid in assets/) from
  unfinished author stubs (`[TODO]`, `[TBD]`, `[PLACEHOLDER]`, `[MISSING ASSET]`).
- Enforces Register A Kill Signals, conditional ambiguity ("it depends" needs a
  decision tree / if-then rule within 500 chars), the 5-Asset Rule, and zero open P1s.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from .models import REQUIRED_ASSET_TYPES

BANNED_KILL_SIGNALS: tuple[str, ...] = (
    "in today's fast-paced",
    "delve",
    "tapestry",
    "crucible",
    "testament to",
    "game-changer",
    "research shows",
    "it is important to note",
    "in conclusion",
)

WEASEL_WORDS: tuple[str, ...] = (
    "should consider",
    "generally",
    "might want to",
    "typically",
    "maybe",
)

UNFINISHED_PLACEHOLDER_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("TODO", re.compile(r"\[TODO[^\]]*\]", re.IGNORECASE)),
    ("TBD", re.compile(r"\[TBD[^\]]*\]", re.IGNORECASE)),
    ("PLACEHOLDER", re.compile(r"\[PLACEHOLDER[^\]]*\]", re.IGNORECASE)),
    ("MISSING_ASSET", re.compile(r"\[MISSING ASSET[^\]]*\]", re.IGNORECASE)),
)

# Non-prose files inside manuscript/ that must NEVER count as chapters.
EXCLUDED_MANUSCRIPT_PATTERNS: tuple[str, ...] = (
    "draft_log.md",
)

ASSET_MATCHERS: dict[str, tuple[str, ...]] = {
    "master_tracker": ("master_tracker", "tracker"),
    "go_no_go_gate": ("go_no_go", "gate"),
    "sequence_checklist": ("sequence", "checklist"),
    "worksheet": ("worksheet", "calculator"),
    "verification_sheet": ("verification", "verify"),
}


@dataclass
class QualityReport:
    passed: bool
    chapter_count: int
    total_words: int
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def _is_chapter_file(path: Path) -> bool:
    name = path.name.lower()
    if name in EXCLUDED_MANUSCRIPT_PATTERNS:
        return False
    if name.endswith("_summary.md") or name.endswith("_research.md") or name.endswith("_draft.md"):
        return False
    return path.suffix.lower() == ".md"


def _word_count(text: str) -> int:
    return len(re.findall(r"\b[\w'-]+\b", text))


def _check_conditional_it_depends(text: str, filename: str) -> list[str]:
    errors: list[str] = []
    lower = text.lower()
    for match in re.finditer(r"\bit depends\b", lower):
        window = lower[match.start() : match.start() + 500]
        if "decision tree" not in window and "if/then" not in window and "if " not in window:
            errors.append(
                f"{filename}: unguarded 'it depends' without a 'Decision tree' or 'If/Then' rule within 500 chars"
            )
    return errors


def run_quality_gate(
    product_dir: Path,
    *,
    min_chapter_words: int = 150,
    max_weasel_per_chapter: int = 3,
    require_five_assets: bool = True,
) -> QualityReport:
    """Run all deterministic Gate 4 editorial, ambiguity, placeholder, and asset checks."""
    errors: list[str] = []
    warnings: list[str] = []

    manuscript_dir = product_dir / "manuscript"
    assets_dir = product_dir / "assets"
    qa_review = product_dir / "qa" / "adversarial_review.md"

    if not manuscript_dir.exists():
        return QualityReport(
            passed=False,
            chapter_count=0,
            total_words=0,
            errors=[f"Missing manuscript directory: {manuscript_dir}"],
        )

    chapters = sorted(p for p in manuscript_dir.glob("*.md") if _is_chapter_file(p))
    if not chapters:
        return QualityReport(
            passed=False,
            chapter_count=0,
            total_words=0,
            errors=["No canonical chapter files (*.md) found in manuscript/ (logs/summaries excluded)."],
        )

    total_words = 0
    combined_manuscript_lower = ""

    for chapter in chapters:
        text = chapter.read_text(encoding="utf-8")
        words = _word_count(text)
        total_words += words
        lower = text.lower()
        combined_manuscript_lower += "\n" + lower

        if words < min_chapter_words:
            errors.append(
                f"{chapter.name}: below minimum word floor ({words} < {min_chapter_words} words)"
            )

        # Unfinished placeholder check (also reject {{BUYER_INPUT}} inside prose chapters)
        for label, pattern in UNFINISHED_PLACEHOLDER_PATTERNS:
            if pattern.search(text):
                errors.append(f"{chapter.name}: contains unfinished [{label}] marker")
        if "{{BUYER_INPUT" in text:
            warnings.append(
                f"{chapter.name}: contains {{{{BUYER_INPUT}}}} token in core prose (normally belongs in assets/)"
            )

        # Register A Kill Signals
        for signal in BANNED_KILL_SIGNALS:
            if re.search(rf"\b{re.escape(signal)}\b", lower):
                errors.append(f"{chapter.name}: banned Kill Signal phrase detected: '{signal}'")

        # Conditional "it depends" rule
        errors.extend(_check_conditional_it_depends(text, chapter.name))

        # Ambiguity / weasel words
        weasel_hits = sum(
            len(re.findall(rf"\b{re.escape(w)}\b", lower)) for w in WEASEL_WORDS
        )
        if weasel_hits > max_weasel_per_chapter:
            errors.append(
                f"{chapter.name}: excessive ambiguity/weasel words ({weasel_hits} > {max_weasel_per_chapter})"
            )

    # Asset Pack checks (5-Asset Rule + placeholder hygiene)
    asset_files = (
        sorted(p for p in assets_dir.rglob("*") if p.is_file() and not p.name.startswith("."))
        if assets_dir.exists()
        else []
    )
    for asset in asset_files:
        content = asset.read_text(encoding="utf-8", errors="ignore")
        if _word_count(content) < 10:
            errors.append(f"assets/{asset.name}: asset file appears empty or stub (<10 words)")
        for label, pattern in UNFINISHED_PLACEHOLDER_PATTERNS:
            if pattern.search(content):
                errors.append(
                    f"assets/{asset.name}: contains unfinished [{label}] marker "
                    "(use {{BUYER_INPUT: ...}} for buyer fill-in fields)"
                )

    if require_five_assets:
        asset_names_lower = [p.name.lower() for p in asset_files]
        for asset_type in REQUIRED_ASSET_TYPES:
            keywords = ASSET_MATCHERS[asset_type]
            matched_files = [
                name for name in asset_names_lower if any(kw in name for kw in keywords)
            ]
            if not matched_files:
                errors.append(
                    f"5-Asset Rule violation: missing required asset type '{asset_type}' in assets/"
                )
            else:
                # Verify at least one matched asset stem or readable phrase is referenced in manuscript
                referenced = any(
                    Path(name).stem.replace("_", " ") in combined_manuscript_lower
                    or name in combined_manuscript_lower
                    or any(kw.replace("_", " ") in combined_manuscript_lower for kw in keywords)
                    for name in matched_files
                )
                if not referenced:
                    warnings.append(
                        f"Asset '{matched_files[0]}' ({asset_type}) is not explicitly referenced in manuscript/"
                    )

    # Adversarial Refund-Risk QA check: zero open P1 blockers
    if not qa_review.exists():
        errors.append("Missing qa/adversarial_review.md (Adversarial Refund-Risk QA required before Gate 4)")
    else:
        qa_text = qa_review.read_text(encoding="utf-8")
        if _word_count(qa_text) < 30:
            errors.append("qa/adversarial_review.md appears empty or stub (<30 words)")
        open_p1 = re.findall(r"-\s*\[\s\]\s*\[?P1\b[^\n]*", qa_text, re.IGNORECASE)
        if open_p1:
            errors.append(
                f"qa/adversarial_review.md has {len(open_p1)} unresolved P1 blocker(s): {open_p1[0].strip()}"
            )

    return QualityReport(
        passed=not errors,
        chapter_count=len(chapters),
        total_words=total_words,
        errors=errors,
        warnings=warnings,
    )
