"""Canonical Pydantic v2 data models for KPF-OS."""

from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field, field_validator

KILL_SIGNAL_IDS: tuple[str, ...] = (
    "blurry_buyer",
    "smells_like_feature",
    "hand_wavy_monetization",
    "polite_pain",
    "wishful_distribution",
    "broad_wedge",
    "unreachable_buyer",
    "heavy_build_before_proof",
    "legally_contaminated_no_sme",
    "fun_tooling_bias",
)

SIX_FILTERS: tuple[str, ...] = (
    "buyer_clarity",
    "pain_severity_and_spending",
    "monetization_value_wedge",
    "distribution_realism",
    "build_and_asset_feasibility",
    "defensibility_and_leverage",
)

REQUIRED_ASSET_TYPES: tuple[str, ...] = (
    "master_tracker",
    "go_no_go_gate",
    "sequence_checklist",
    "worksheet",
    "verification_sheet",
)


class SpendingSignal(BaseModel):
    source_url: str = Field(..., min_length=8)
    quote: str = Field(..., min_length=10)
    signal_type: Literal[
        "service_spend",
        "software_spend",
        "course_or_template",
        "lost_revenue",
        "time_cost",
    ]
    amount_usd: float | None = Field(default=None, ge=0)
    hours_spent: float | None = Field(default=None, ge=0)

    def quantified_value_usd(self, hourly_rate: float = 50.0) -> float:
        if self.amount_usd is not None and self.amount_usd > 0:
            return float(self.amount_usd)
        if self.hours_spent is not None and self.hours_spent > 0:
            return float(self.hours_spent) * hourly_rate
        return 0.0


class PainMap(BaseModel):
    situational_buyer: str = Field(..., min_length=10)
    core_question: str = Field(..., min_length=10)
    current_workaround: str = Field(..., min_length=10)
    consequence: str = Field(..., min_length=10)
    named_communities: list[str] = Field(default_factory=list)


class SixFilterScores(BaseModel):
    buyer_clarity: int = Field(..., ge=1, le=5)
    pain_severity_and_spending: int = Field(..., ge=1, le=5)
    monetization_value_wedge: int = Field(..., ge=1, le=5)
    distribution_realism: int = Field(..., ge=1, le=5)
    build_and_asset_feasibility: int = Field(..., ge=1, le=5)
    defensibility_and_leverage: int = Field(..., ge=1, le=5)

    @property
    def total(self) -> int:
        return (
            self.buyer_clarity
            + self.pain_severity_and_spending
            + self.monetization_value_wedge
            + self.distribution_realism
            + self.build_and_asset_feasibility
            + self.defensibility_and_leverage
        )


class EvidenceReport(BaseModel):
    niche: str = Field(..., min_length=3)
    spending_signals: list[SpendingSignal] = Field(default_factory=list)
    pain_map: PainMap
    language_bank: list[str] = Field(default_factory=list)
    target_price_usd: float | None = Field(default=None, ge=0)
    competitor_max_price_usd: float | None = Field(default=None, ge=0)
    scores: SixFilterScores
    kill_signals: list[str] = Field(default_factory=list)

    @field_validator("kill_signals")
    @classmethod
    def validate_kill_signal_ids(cls, value: list[str]) -> list[str]:
        unknown = [sig for sig in value if sig not in KILL_SIGNAL_IDS]
        if unknown:
            raise ValueError(
                f"Unknown kill signal(s): {unknown}. Valid IDs: {list(KILL_SIGNAL_IDS)}"
            )
        return value


class GateRecord(BaseModel):
    decision: Literal["PENDING", "PASS", "PIVOT", "REVISE", "FAIL", "BYPASSED"] = "PENDING"
    timestamp: str | None = None
    notes: str = ""


class ProductState(BaseModel):
    slug: str
    title: str
    niche: str
    price_usd: float = Field(..., ge=0)
    core_promise: str = ""
    version: str = "1.0.0"
    living: bool = False
    validation_mode: Literal["commercial", "authority_seed"] = "commercial"
    bypass_reason: str = ""
    stage: str = "stage_3_architecture"
    overrides_used: int = Field(default=0, ge=0, le=1)
    gates: dict[str, GateRecord] = Field(
        default_factory=lambda: {
            "gate_1_evidence": GateRecord(),
            "gate_2_score": GateRecord(),
            "gate_3_market_sprint": GateRecord(),
            "gate_4_quality_parity": GateRecord(),
            "gate_5_launch_consistency": GateRecord(),
        }
    )
