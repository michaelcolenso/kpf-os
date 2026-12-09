"""Tests for unified 30-pt Six-Filter scoring, Gate 1, Kill-Signal veto, and consistency checks."""

from __future__ import annotations

from kpf_os.models import EvidenceReport, PainMap, SixFilterScores, SpendingSignal
from kpf_os.scoring import evaluate_opportunity, rank_opportunities


def _sample_report(
    *,
    niche: str = "Solo therapist insurance credentialing",
    scores: dict | None = None,
    kill_signals: list[str] | None = None,
    communities: list[str] | None = None,
    signal_count: int = 3,
    quote_count: int = 10,
) -> EvidenceReport:
    base_scores = {
        "buyer_clarity": 5,
        "pain_severity_and_spending": 5,
        "monetization_value_wedge": 5,
        "distribution_realism": 4,
        "build_and_asset_feasibility": 4,
        "defensibility_and_leverage": 4,
    }
    if scores:
        base_scores.update(scores)

    return EvidenceReport(
        niche=niche,
        spending_signals=[
            SpendingSignal(
                source_url=f"https://example.com/thread/{i}",
                quote=f"I paid ${400 + i * 100} for a credentialing service last month.",
                signal_type="service_spend",
                amount_usd=400 + i * 100,
            )
            for i in range(signal_count)
        ],
        pain_map=PainMap(
            situational_buyer="Solo private-practice therapists joining their first insurance panels",
            core_question="How do I complete CAQH and panel applications without 4-month rejections?",
            current_workaround="Piecing together outdated forum threads and spreadsheets.",
            consequence="Delays insurance revenue by 3-5 months or costs $1,200+ for a service.",
            named_communities=["r/therapists", "Private Practice Facebook Group"]
            if communities is None
            else communities,
        ),
        language_bank=[f"Verbatim pain quote number {i} about credentialing delays" for i in range(quote_count)],
        target_price_usd=97.0,
        competitor_max_price_usd=1200.0,
        scores=SixFilterScores(**base_scores),
        kill_signals=kill_signals or [],
    )


def test_strong_opportunity_advances() -> None:
    res = evaluate_opportunity(_sample_report())
    assert res.gate_1_passed is True
    assert res.consistency_ok is True
    assert res.total_score == 27
    assert res.decision == "ADVANCE"


def test_two_kill_signals_auto_veto_high_score() -> None:
    report = _sample_report(kill_signals=["broad_wedge", "fun_tooling_bias"])
    res = evaluate_opportunity(report)
    assert res.total_score == 27
    assert res.decision == "KILL"
    assert "auto-veto" in res.rationale.lower()


def test_gate_1_fails_without_spending_or_quotes() -> None:
    report = _sample_report(signal_count=2, quote_count=4)
    res = evaluate_opportunity(report)
    assert res.gate_1_passed is False
    assert res.decision == "KILL"
    assert len(res.gate_1_issues) == 2


def test_semantic_consistency_flags_distribution_mismatch() -> None:
    report = _sample_report(communities=[], scores={"distribution_realism": 5})
    res = evaluate_opportunity(report)
    assert res.consistency_ok is False
    assert any("distribution_realism_inconsistent" in i for i in res.consistency_issues)


def test_rank_opportunities_preserves_validation_metadata_on_correct_item() -> None:
    weak = _sample_report(
        niche="Weak Niche",
        scores={
            "buyer_clarity": 2,
            "pain_severity_and_spending": 2,
            "monetization_value_wedge": 2,
            "distribution_realism": 2,
            "build_and_asset_feasibility": 2,
            "defensibility_and_leverage": 2,
        },
        communities=[],
    )
    strong_inconsistent = _sample_report(
        niche="Strong But Missing Communities",
        communities=[],
        scores={"distribution_realism": 5},
    )
    ranked = rank_opportunities([weak, strong_inconsistent])
    assert ranked[0].niche == "Strong But Missing Communities"
    assert ranked[0].consistency_ok is False
    assert ranked[1].niche == "Weak Niche"
    assert ranked[1].consistency_ok is True
