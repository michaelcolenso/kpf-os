"""Unified 30-point Six-Filter scoring, Kill-Signal veto, and semantic consistency checks.

Synthesizes `book-project` Six Filters + 10 Hard Kill Signals, `kpf-repo` Gate 1/2 evidence
walls, and `opportunity-radar`'s deterministic prose-vs-score consistency validator — with
validation metadata bound directly to each EvaluationResult so ranking can never scramble it.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

from .models import EvidenceReport

DecisionBand = Literal["ADVANCE", "TEST_WEDGE", "PIVOT", "KILL"]


@dataclass
class EvaluationResult:
    niche: str
    total_score: int
    max_score: int
    kill_signals: list[str]
    gate_1_passed: bool
    gate_1_issues: list[str] = field(default_factory=list)
    consistency_ok: bool = True
    consistency_issues: list[str] = field(default_factory=list)
    decision: DecisionBand = "KILL"
    rationale: str = ""


def check_gate_1_evidence(report: EvidenceReport) -> tuple[bool, list[str]]:
    """Enforce Gate 1 (Evidence Wall): >=3 quantified URL-backed signals + >=10 VoC quotes."""
    issues: list[str] = []

    quantified = [
        sig for sig in report.spending_signals if sig.quantified_value_usd() > 0
    ]
    if len(quantified) < 3:
        issues.append(
            f"gate_1_insufficient_spending_signals: found {len(quantified)} quantified "
            "URL-backed signals (minimum 3 required)"
        )

    non_empty_quotes = [q.strip() for q in report.language_bank if len(q.strip()) >= 8]
    if len(non_empty_quotes) < 10:
        issues.append(
            f"gate_1_insufficient_language_bank: found {len(non_empty_quotes)} verbatim quotes "
            "(minimum 10 required)"
        )

    return (not issues, issues)


def validate_semantic_consistency(report: EvidenceReport) -> list[str]:
    """Deterministic cross-field sanity checks catching prose-vs-score contradictions."""
    issues: list[str] = []
    scores = report.scores
    buyer_lower = report.pain_map.situational_buyer.lower()

    # 1. Distribution realism vs. named communities
    if scores.distribution_realism >= 4 and len(report.pain_map.named_communities) == 0:
        issues.append(
            "distribution_realism_inconsistent: score >= 4 requires at least one named community"
        )
    if scores.distribution_realism <= 2 and len(report.pain_map.named_communities) >= 3:
        issues.append(
            "distribution_realism_underscored: 3+ named communities listed yet score <= 2"
        )

    # 2. Buyer clarity vs. overly generic buyer labels
    generic_buyers = {"everyone", "anyone", "small businesses", "people", "founders"}
    if scores.buyer_clarity >= 4 and buyer_lower.strip() in generic_buyers:
        issues.append(
            "buyer_clarity_inconsistent: high buyer_clarity score assigned to generic demographic"
        )

    # 3. Pain severity vs. quantified spending proof
    quantified_values = [
        sig.quantified_value_usd()
        for sig in report.spending_signals
        if sig.quantified_value_usd() > 0
    ]
    if scores.pain_severity_and_spending >= 4 and len(quantified_values) < 3:
        issues.append(
            "pain_severity_inconsistent: score >= 4 requires >= 3 quantified spending signals"
        )

    # 4. Monetization value wedge vs. price anchors
    if (
        scores.monetization_value_wedge >= 4
        and report.target_price_usd is not None
        and report.competitor_max_price_usd is not None
        and report.competitor_max_price_usd > 0
        and report.target_price_usd > report.competitor_max_price_usd * 0.5
    ):
        issues.append(
            "monetization_wedge_inconsistent: target price exceeds 50% of top competitor anchor "
            "despite score >= 4"
        )

    # 5. Kill-signal consistency with extreme scores
    if "wishful_distribution" in report.kill_signals and scores.distribution_realism >= 4:
        issues.append(
            "kill_signal_contradiction: wishful_distribution flagged while distribution_realism >= 4"
        )
    if "blurry_buyer" in report.kill_signals and scores.buyer_clarity >= 4:
        issues.append(
            "kill_signal_contradiction: blurry_buyer flagged while buyer_clarity >= 4"
        )

    return issues


def evaluate_opportunity(report: EvidenceReport) -> EvaluationResult:
    """Compute Gate 1, semantic consistency, unified 30-pt score, and Kill-Signal auto-veto."""
    gate_1_ok, gate_1_issues = check_gate_1_evidence(report)
    consistency_issues = validate_semantic_consistency(report)
    total = report.scores.total
    kill_count = len(report.kill_signals)

    if not gate_1_ok:
        decision: DecisionBand = "KILL"
        rationale = "Failed Gate 1 Evidence Wall before scoring advancement."
    elif kill_count >= 2:
        decision = "KILL"
        rationale = (
            f"Hard Kill-Signal auto-veto triggered ({kill_count} signals: "
            f"{', '.join(report.kill_signals)}) despite score {total}/30."
        )
    elif total >= 26:
        decision = "ADVANCE"
        rationale = f"Strong score ({total}/30) with {kill_count} kill signal(s). Advance to Stage 2 sprint."
    elif total >= 21:
        decision = "TEST_WEDGE"
        rationale = f"Viable score ({total}/30). Tighten wedge and test in Stage 2 sprint."
    elif total >= 16:
        decision = "PIVOT"
        rationale = f"Borderline score ({total}/30). Human decision required: narrow or kill."
    else:
        decision = "KILL"
        rationale = f"Score {total}/30 is at or below kill floor (<= 15)."

    return EvaluationResult(
        niche=report.niche,
        total_score=total,
        max_score=30,
        kill_signals=list(report.kill_signals),
        gate_1_passed=gate_1_ok,
        gate_1_issues=gate_1_issues,
        consistency_ok=not consistency_issues,
        consistency_issues=consistency_issues,
        decision=decision,
        rationale=rationale,
    )


def rank_opportunities(reports: list[EvidenceReport]) -> list[EvaluationResult]:
    """Evaluate and rank multiple opportunities without losing per-item validation telemetry."""
    results = [evaluate_opportunity(report) for report in reports]
    band_priority = {"ADVANCE": 3, "TEST_WEDGE": 2, "PIVOT": 1, "KILL": 0}
    return sorted(
        results,
        key=lambda r: (band_priority[r.decision], r.total_score, -len(r.kill_signals)),
        reverse=True,
    )
