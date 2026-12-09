"""Tests for WIP-capped 3-slot intake and atomic cross-run memory persistence."""

from __future__ import annotations

from pathlib import Path
import pytest

from kpf_os.intake import add_idea, close_slot, get_slot_statuses, promote_to_slot
from kpf_os.memory import (
    log_failed_niche,
    log_revenue_telemetry,
    log_search_pattern,
    log_validated_winner,
    memory_summary,
)


def test_wip_cap_enforces_max_three_slots(tmp_path: Path) -> None:
    ids = [
        add_idea(tmp_path, f"Idea {i}", engine="money_trails")["id"]
        for i in range(1, 5)
    ]
    promote_to_slot(tmp_path, ids[0], slot="SLOT-1")
    promote_to_slot(tmp_path, ids[1], slot="SLOT-2")
    promote_to_slot(tmp_path, ids[2], slot="SLOT-3")

    assert sum(1 for s in get_slot_statuses(tmp_path) if s.occupied) == 3

    with pytest.raises(ValueError, match="WIP limit reached"):
        promote_to_slot(tmp_path, ids[3])

    closed = close_slot(tmp_path, "SLOT-2", verdict="kill", reason="Zero spending proof")
    assert closed["verdict"] == "kill"
    assert sum(1 for s in get_slot_statuses(tmp_path) if s.occupied) == 2

    promoted = promote_to_slot(tmp_path, ids[3])
    assert promoted["slot"] == "SLOT-2"


def test_memory_atomic_persistence_and_revenue_guard(tmp_path: Path) -> None:
    mem = tmp_path / "memory"
    log_failed_niche(mem, niche="Generic Productivity Tips", gate="GATE_1", reason="No $ signals")
    # Re-logging same niche+gate deduplicates cleanly
    log_failed_niche(mem, niche="Generic Productivity Tips", gate="GATE_1", reason="Updated reason")
    log_search_pattern(mem, query='"paid $" credentialing', channel="reddit", effectiveness="high")
    log_revenue_telemetry(
        mem,
        slug="cred-kit",
        window_days=30,
        sales=12,
        revenue_usd=1164.0,
        refunds=1,
        conversion_pct=3.8,
        top_channel="r/therapists",
    )

    with pytest.raises(ValueError, match="without real sales"):
        log_validated_winner(
            mem,
            slug="unlaunched",
            niche="Unlaunched",
            format_type="playbook",
            price_usd=79.0,
            revenue_usd=0.0,
            sales=0,
            top_channel="none",
        )

    log_validated_winner(
        mem,
        slug="cred-kit",
        niche="Therapist credentialing",
        format_type="playbook_pack",
        price_usd=97.0,
        revenue_usd=1164.0,
        sales=12,
        top_channel="r/therapists",
    )

    counts = memory_summary(mem)
    assert counts["failed_niches"] == 1
    assert counts["search_patterns"] == 1
    assert counts["revenue_telemetry"] == 1
    assert counts["validated_winners"] == 1
