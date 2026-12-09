"""Opportunity Radar ported & upgraded for KPF-OS.

Supports three live zero-dependency discovery adapters:
- `data_gov`: catalog.data.gov CKAN API (Public-Data / Dirty-Data Arbitrage)
- `hn`: Hacker News Algolia API (Community Money Trails & Workflow Pain)
- `reddit`: Reddit JSON search API (Spending Signal Archaeology)

All discovered signals are scored through KPF-OS's unified 30-point Six-Filter rubric
and 10 Hard Kill Signals with deterministic validate-then-repair telemetry attached
directly to each opportunity BEFORE sorting (eliminating order/zip mismatch bugs).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from typing import Any, Callable, Literal
from urllib.parse import quote_plus
from urllib.request import Request, urlopen

from .models import EvidenceReport, PainMap, SixFilterScores, SpendingSignal
from .scoring import EvaluationResult, evaluate_opportunity

DATA_GOV_URL = "https://catalog.data.gov/api/3/action/package_search?q={query}&rows={rows}"
HN_ALGOLIA_URL = "https://hn.algolia.com/api/v1/search?query={query}&hitsPerPage={rows}"
REDDIT_SEARCH_URL = "https://www.reddit.com/search.json?q={query}&limit={rows}&sort=relevance"

USER_AGENT = "kpf-os-radar/0.1 (+https://github.com/michaelcolenso/kpf-os)"

AdapterName = Literal["data_gov", "hn", "reddit"]

DOLLAR_RE = re.compile(r"\$\s?(\d{1,3}(?:,\d{3})*(?:\.\d{1,2})?|\d+(?:\.\d{1,2})?)")


@dataclass
class RadarHit:
    source: AdapterName
    title: str
    url: str
    snippet: str
    community_or_org: str = ""
    tags: list[str] = field(default_factory=list)
    created_at: str | None = None
    dollar_mentions: list[float] = field(default_factory=list)


@dataclass
class RadarRankedOpportunity:
    title: str
    source: AdapterName
    url: str
    community_or_org: str
    snippet: str
    scores: dict[str, int]
    evaluation: EvaluationResult
    initial_consistency_issues: list[str] = field(default_factory=list)
    repaired: bool = False


def _default_get_json(url: str, timeout: int = 20) -> dict[str, Any]:
    req = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _extract_dollars(text: str) -> list[float]:
    values: list[float] = []
    for match in DOLLAR_RE.findall(text):
        try:
            values.append(float(match.replace(",", "")))
        except ValueError:
            continue
    return values


def search_data_gov(
    query: str,
    rows: int = 10,
    fetcher: Callable[[str], dict[str, Any]] = _default_get_json,
) -> list[RadarHit]:
    """Query catalog.data.gov CKAN API for dirty-data arbitrage candidates."""
    payload = fetcher(DATA_GOV_URL.format(query=quote_plus(query), rows=rows))
    items = payload.get("result", {}).get("results", [])
    hits: list[RadarHit] = []
    for item in items:
        resources = item.get("resources") or []
        best_url = item.get("url") or (resources[0].get("url") if resources else "") or ""
        org = (item.get("organization") or {}).get("title", "")
        tags = [t.get("display_name", "") for t in (item.get("tags") or []) if t.get("display_name")]
        notes = re.sub(r"\s+", " ", (item.get("notes") or "")).strip()
        snippet = notes[:320] + ("..." if len(notes) > 320 else "")
        title = item.get("title") or "Untitled dataset"
        hits.append(
            RadarHit(
                source="data_gov",
                title=title,
                url=best_url,
                snippet=snippet,
                community_or_org=org,
                tags=tags,
                created_at=item.get("metadata_modified") or item.get("metadata_created"),
                dollar_mentions=_extract_dollars(f"{title} {snippet}"),
            )
        )
    return hits


def search_hn(
    query: str,
    rows: int = 10,
    fetcher: Callable[[str], dict[str, Any]] = _default_get_json,
) -> list[RadarHit]:
    """Query Hacker News Algolia API for money trails and workflow friction."""
    payload = fetcher(HN_ALGOLIA_URL.format(query=quote_plus(query), rows=rows))
    hits: list[RadarHit] = []
    for item in payload.get("hits", []):
        title = item.get("title") or item.get("story_title") or "HN discussion"
        raw_text = item.get("story_text") or item.get("comment_text") or title
        clean = re.sub(r"<[^>]+>", " ", raw_text)
        clean = re.sub(r"\s+", " ", clean).strip()
        snippet = clean[:320] + ("..." if len(clean) > 320 else "")
        obj_id = item.get("objectID", "")
        url = item.get("url") or f"https://news.ycombinator.com/item?id={obj_id}"
        hits.append(
            RadarHit(
                source="hn",
                title=title,
                url=url,
                snippet=snippet,
                community_or_org="Hacker News",
                tags=list(item.get("_tags") or []),
                created_at=item.get("created_at"),
                dollar_mentions=_extract_dollars(f"{title} {snippet}"),
            )
        )
    return hits


def search_reddit(
    query: str,
    rows: int = 10,
    fetcher: Callable[[str], dict[str, Any]] = _default_get_json,
) -> list[RadarHit]:
    """Query Reddit public JSON search for community spending & pain threads."""
    payload = fetcher(REDDIT_SEARCH_URL.format(query=quote_plus(query), rows=rows))
    children = payload.get("data", {}).get("children", [])
    hits: list[RadarHit] = []
    for child in children:
        data = child.get("data") or {}
        title = data.get("title") or "Reddit thread"
        selftext = re.sub(r"\s+", " ", (data.get("selftext") or "")).strip()
        snippet = (selftext or title)[:320] + ("..." if len(selftext) > 320 else "")
        permalink = data.get("permalink") or ""
        url = f"https://www.reddit.com{permalink}" if permalink else (data.get("url") or "")
        sub = data.get("subreddit_name_prefixed") or "Reddit"
        hits.append(
            RadarHit(
                source="reddit",
                title=title,
                url=url,
                snippet=snippet,
                community_or_org=sub,
                tags=[sub],
                dollar_mentions=_extract_dollars(f"{title} {snippet}"),
            )
        )
    return hits


def hit_to_evidence_report(hit: RadarHit) -> EvidenceReport:
    """Heuristically map a live RadarHit into a KPF-OS EvidenceReport for initial triage."""
    blob = f"{hit.title} {hit.snippet} {' '.join(hit.tags)}".lower()

    buyer_cues = (
        "contractor", "seller", "owner", "founder", "operator", "therapist",
        "broker", "landlord", "manufacturer", "importer", "agency", "builder",
        "inspector", "clinic", "pharmacist", "accountant",
    )
    pain_cues = (
        "compliance", "permit", "license", "violation", "inspection", "rejected",
        "penalty", "fine", "audit", "tax", "filing", "certificate", "cost",
        "paid", "spent", "workaround", "spreadsheet", "manual",
    )
    dirty_data_cues = ("permit", "license", "inspection", "violation", "registry", "filing", "cpsc", "fda")

    has_buyer = any(cue in blob for cue in buyer_cues)
    pain_hits = sum(1 for cue in pain_cues if cue in blob)
    is_dirty_data = hit.source == "data_gov" or any(cue in blob for cue in dirty_data_cues)
    max_dollar = max(hit.dollar_mentions, default=0.0)

    buyer_clarity = 4 if has_buyer else 3
    pain_score = 5 if (max_dollar >= 500 or pain_hits >= 3) else (4 if pain_hits >= 2 else 3)
    monetization = 4 if (max_dollar >= 200 or is_dirty_data) else 3
    communities = [hit.community_or_org] if hit.community_or_org else []
    distribution = 4 if communities else 2
    feasibility = 4 if is_dirty_data else 3
    defensibility = 4 if is_dirty_data else 3

    signals: list[SpendingSignal] = []
    if hit.url and len(hit.url) >= 8:
        signals.append(
            SpendingSignal(
                source_url=hit.url,
                quote=(hit.snippet or hit.title)[:240].ljust(12, "."),
                signal_type="service_spend" if max_dollar > 0 else "time_cost",
                amount_usd=max_dollar if max_dollar > 0 else None,
                hours_spent=None if max_dollar > 0 else 4.0,
            )
        )

    return EvidenceReport(
        niche=hit.title[:120],
        spending_signals=signals,
        pain_map=PainMap(
            situational_buyer=f"Operators dealing with {hit.title[:80]}"
            if has_buyer
            else f"Buyers navigating {hit.title[:80]}",
            core_question=f"How do operators reliably handle {hit.title[:90]} without costly delays?",
            current_workaround="Manual portal lookups, scattered forum advice, and ad-hoc spreadsheets.",
            consequence="Wasted hours, compliance rejections, or expensive consultant fees.",
            named_communities=communities,
        ),
        language_bank=[hit.title[:140]] if len(hit.title) >= 8 else [],
        scores=SixFilterScores(
            buyer_clarity=buyer_clarity,
            pain_severity_and_spending=pain_score,
            monetization_value_wedge=monetization,
            distribution_realism=distribution,
            build_and_asset_feasibility=feasibility,
            defensibility_and_leverage=defensibility,
        ),
        kill_signals=[],
    )


def _repair_consistency(report: EvidenceReport, issues: list[str]) -> EvidenceReport:
    """Deterministic single-pass score repair for semantic consistency mismatches."""
    scores = report.scores.model_dump()
    for issue in issues:
        if issue.startswith("distribution_realism_inconsistent"):
            scores["distribution_realism"] = 2
        elif issue.startswith("distribution_realism_underscored"):
            scores["distribution_realism"] = 4
        elif issue.startswith("pain_severity_inconsistent"):
            scores["pain_severity_and_spending"] = 3
        elif issue.startswith("buyer_clarity_inconsistent"):
            scores["buyer_clarity"] = 2
        elif issue.startswith("monetization_wedge_inconsistent"):
            scores["monetization_value_wedge"] = 3
    return report.model_copy(update={"scores": SixFilterScores(**scores)})


def rank_radar_hits(hits: list[RadarHit]) -> list[RadarRankedOpportunity]:
    """Evaluate, deterministically repair, and rank radar hits with bound telemetry."""
    ranked: list[RadarRankedOpportunity] = []
    for hit in hits:
        report = hit_to_evidence_report(hit)
        initial_eval = evaluate_opportunity(report)
        initial_issues = list(initial_eval.consistency_issues)
        repaired = False

        final_report = report
        final_eval = initial_eval
        if initial_issues:
            final_report = _repair_consistency(report, initial_issues)
            final_eval = evaluate_opportunity(final_report)
            repaired = True

        ranked.append(
            RadarRankedOpportunity(
                title=hit.title,
                source=hit.source,
                url=hit.url,
                community_or_org=hit.community_or_org,
                snippet=hit.snippet,
                scores=final_report.scores.model_dump(),
                evaluation=final_eval,
                initial_consistency_issues=initial_issues,
                repaired=repaired,
            )
        )

    # Sort descending by Six-Filter score, preserving per-item telemetry cleanly
    return sorted(
        ranked,
        key=lambda item: (item.evaluation.total_score, item.evaluation.consistency_ok),
        reverse=True,
    )


def write_radar_report(
    out_dir: Path,
    query: str,
    sources: list[AdapterName],
    ranked: list[RadarRankedOpportunity],
) -> tuple[Path, Path]:
    """Emit timestamped JSON and Markdown Opportunity Radar triage reports."""
    out_dir.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", query.lower()).strip("-")[:32] or "query"
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

    json_path = out_dir / f"radar_{stamp}_{slug}.json"
    md_path = out_dir / f"radar_{stamp}_{slug}.md"

    payload = {
        "query": query,
        "sources": sources,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "count": len(ranked),
        "opportunities": [
            {
                "title": item.title,
                "source": item.source,
                "url": item.url,
                "community_or_org": item.community_or_org,
                "snippet": item.snippet,
                "scores": item.scores,
                "total_score": item.evaluation.total_score,
                "consistency_ok": item.evaluation.consistency_ok,
                "initial_consistency_issues": item.initial_consistency_issues,
                "repaired": item.repaired,
                "evaluation": asdict(item.evaluation),
            }
            for item in ranked
        ],
    }
    json_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    md_lines = [
        f"# Opportunity Radar Triage Report — `{query}`",
        "",
        f"- **Sources:** {', '.join(sources)}",
        f"- **Candidates Found:** {len(ranked)}",
        "- **Note:** Radar triage scores raw signals against the 30-pt Six-Filter rubric. "
        "Promote promising leads into `SLOT-1..3` to complete Gate 1 Spending Archaeology (3+ URLs, 10+ quotes).",
        "",
    ]
    for idx, item in enumerate(ranked, start=1):
        md_lines.extend(
            [
                f"## {idx}. {item.title} ({item.evaluation.total_score}/30)",
                f"- **Source:** `{item.source}` ({item.community_or_org or 'N/A'})",
                f"- **URL:** {item.url or 'N/A'}",
                f"- **Consistency:** `{'OK' if item.evaluation.consistency_ok else 'ISSUES'}`"
                + (" *(auto-repaired)*" if item.repaired else ""),
                f"- **Snippet:** {item.snippet}",
                "",
            ]
        )
    md_path.write_text("\n".join(md_lines), encoding="utf-8")
    return json_path, md_path
