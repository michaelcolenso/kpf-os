"""Atomic cross-run institutional memory manager.

Ensures failed niches are persisted immediately on Gate 1/2/3 FAIL, search patterns
compound over time, and validated winners are backed by real post-launch revenue telemetry.
"""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

MEMORY_FILES: tuple[str, ...] = (
    "validated_winners.json",
    "failed_niches.json",
    "search_patterns.json",
    "format_performance.json",
    "revenue_telemetry.json",
)


def _utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _load_list(memory_dir: Path, filename: str) -> list[dict[str, Any]]:
    path = memory_dir / filename
    if not path.exists():
        return []
    raw = json.loads(path.read_text(encoding="utf-8"))
    return raw if isinstance(raw, list) else []


def _atomic_write_list(memory_dir: Path, filename: str, rows: list[dict[str, Any]]) -> Path:
    memory_dir.mkdir(parents=True, exist_ok=True)
    target = memory_dir / filename
    tmp = memory_dir / f".{filename}.tmp"
    tmp.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    tmp.replace(target)
    return target


def log_failed_niche(
    memory_dir: Path,
    *,
    niche: str,
    gate: str,
    reason: str,
    score: int | None = None,
    kill_signals: list[str] | None = None,
) -> dict[str, Any]:
    rows = _load_list(memory_dir, "failed_niches.json")
    entry = {
        "niche": niche,
        "gate": gate,
        "score": score,
        "kill_signals": kill_signals or [],
        "reason": reason,
        "recorded_at": _utc_now(),
    }
    # Deduplicate identical niche+gate re-logs by updating in place
    rows = [r for r in rows if not (r.get("niche") == niche and r.get("gate") == gate)]
    rows.append(entry)
    _atomic_write_list(memory_dir, "failed_niches.json", rows)
    return entry


def log_search_pattern(
    memory_dir: Path,
    *,
    query: str,
    channel: str,
    effectiveness: str,
    notes: str = "",
) -> dict[str, Any]:
    rows = _load_list(memory_dir, "search_patterns.json")
    entry = {
        "query": query,
        "channel": channel,
        "effectiveness": effectiveness,
        "notes": notes,
        "recorded_at": _utc_now(),
    }
    rows = [r for r in rows if not (r.get("query") == query and r.get("channel") == channel)]
    rows.append(entry)
    _atomic_write_list(memory_dir, "search_patterns.json", rows)
    return entry


def log_revenue_telemetry(
    memory_dir: Path,
    *,
    slug: str,
    window_days: int,
    sales: int,
    revenue_usd: float,
    refunds: int,
    conversion_pct: float,
    top_channel: str,
    format_type: str = "playbook_pack",
) -> dict[str, Any]:
    rows = _load_list(memory_dir, "revenue_telemetry.json")
    refund_rate_pct = round((refunds / sales) * 100.0, 2) if sales > 0 else 0.0
    entry = {
        "slug": slug,
        "window_days": window_days,
        "sales": sales,
        "revenue_usd": revenue_usd,
        "refunds": refunds,
        "refund_rate_pct": refund_rate_pct,
        "conversion_pct": conversion_pct,
        "top_channel": top_channel,
        "format_type": format_type,
        "recorded_at": _utc_now(),
    }
    rows.append(entry)
    _atomic_write_list(memory_dir, "revenue_telemetry.json", rows)
    return entry


def log_validated_winner(
    memory_dir: Path,
    *,
    slug: str,
    niche: str,
    format_type: str,
    price_usd: float,
    revenue_usd: float,
    sales: int,
    top_channel: str,
) -> dict[str, Any]:
    if sales <= 0 or revenue_usd <= 0:
        raise ValueError(
            "Cannot record a validated winner without real sales (> 0) and revenue (> $0). "
            "Desk-validated niches belong in products/<slug>/state.yaml until buyers pay."
        )
    rows = _load_list(memory_dir, "validated_winners.json")
    entry = {
        "slug": slug,
        "niche": niche,
        "format_type": format_type,
        "price_usd": price_usd,
        "revenue_usd": revenue_usd,
        "sales": sales,
        "top_channel": top_channel,
        "recorded_at": _utc_now(),
    }
    rows = [r for r in rows if r.get("slug") != slug]
    rows.append(entry)
    _atomic_write_list(memory_dir, "validated_winners.json", rows)
    return entry


def memory_summary(memory_dir: Path) -> dict[str, int]:
    return {
        fname.replace(".json", ""): len(_load_list(memory_dir, fname))
        for fname in MEMORY_FILES
    }
