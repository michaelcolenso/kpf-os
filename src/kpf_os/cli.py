"""KPF-OS deterministic Typer CLI (`kpf`)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Literal, Optional
import typer

from .builder import build_product
from .intake import add_idea, close_slot, get_slot_statuses, promote_to_slot
from .launch_check import run_launch_check
from .memory import (
    log_failed_niche,
    log_revenue_telemetry,
    log_search_pattern,
    log_validated_winner,
    memory_summary,
)
from .models import EvidenceReport
from .quality_gate import run_quality_gate
from .radar import (
    AdapterName,
    RadarHit,
    rank_radar_hits,
    search_data_gov,
    search_hn,
    search_reddit,
    write_radar_report,
)
from .scaffold import scaffold_product
from .scoring import evaluate_opportunity
from .updates import classify_update_signal

app = typer.Typer(
    name="kpf",
    help="KPF-OS deterministic toolbelt for ideating, validating, building, and launching knowledge products.",
    no_args_is_help=True,
)
intake_app = typer.Typer(help="WIP-capped 3-slot discovery intake manager.")
memory_app = typer.Typer(help="Atomic cross-run institutional memory manager.")
radar_app = typer.Typer(help="Opportunity Radar live signal mining (data.gov, HN, Reddit).")
app.add_typer(intake_app, name="intake")
app.add_typer(memory_app, name="memory")
app.add_typer(radar_app, name="radar")


def _repo_root() -> Path:
    return Path.cwd()


# ---------------------------------------------------------------------------
# Intake Commands
# ---------------------------------------------------------------------------

@intake_app.command("status")
def intake_status(
    strict: bool = typer.Option(False, "--strict", help="Exit non-zero if any slot is overdue."),
    root: Optional[Path] = typer.Option(None, "--root", help="Repository root path."),
) -> None:
    """Display active WIP discovery slots (max 3) and 7-day deadlines."""
    base = root or _repo_root()
    statuses = get_slot_statuses(base)
    occupied = sum(1 for s in statuses if s.occupied)
    typer.echo(f"Intake WIP: {occupied}/3 active slots")
    overdue_any = False
    for s in statuses:
        if not s.occupied:
            typer.echo(f"  {s.slot}: [EMPTY]")
        else:
            flag = " [OVERDUE]" if s.overdue else ""
            if s.overdue:
                overdue_any = True
            typer.echo(f"  {s.slot}: {s.title} (id={s.idea_id}, deadline={s.deadline}){flag}")
    if strict and overdue_any:
        typer.echo("STRICT FAIL: One or more discovery slots exceeded the 7-day deadline.", err=True)
        raise typer.Exit(code=1)


@intake_app.command("add")
def intake_add(
    title: str = typer.Argument(..., help="Candidate niche or product idea."),
    engine: Literal["money_trails", "dirty_data", "workflow"] = typer.Option(
        "money_trails", "--engine", help="Discovery engine source."
    ),
    buyer: str = typer.Option("", "--buyer", help="Initial situational buyer hypothesis."),
    root: Optional[Path] = typer.Option(None, "--root"),
) -> None:
    """Add a raw candidate idea to intake/backlog.yaml."""
    entry = add_idea(root or _repo_root(), title=title, engine=engine, buyer=buyer)
    typer.echo(f"Added backlog idea: {entry['id']} ({entry['title']})")


@intake_app.command("promote")
def intake_promote(
    idea_id: str = typer.Argument(..., help="Idea ID from intake/backlog.yaml."),
    slot: Optional[str] = typer.Option(None, "--slot", help="Target slot (SLOT-1..3)."),
    root: Optional[Path] = typer.Option(None, "--root"),
) -> None:
    """Promote an idea into an empty WIP-capped slot (7-day deadline)."""
    try:
        payload = promote_to_slot(root or _repo_root(), idea_id=idea_id, slot=slot)
    except ValueError as exc:
        typer.echo(f"ERROR: {exc}", err=True)
        raise typer.Exit(code=1)
    typer.echo(
        f"Promoted '{payload['title']}' into {payload['slot']} (deadline: {payload['deadline']})"
    )


@intake_app.command("close")
def intake_close(
    slot: str = typer.Argument(..., help="Slot to close (SLOT-1..3)."),
    verdict: Literal["admit", "park", "kill"] = typer.Option(..., "--verdict"),
    reason: str = typer.Option(..., "--reason", help="Concise rationale for verdict."),
    root: Optional[Path] = typer.Option(None, "--root"),
) -> None:
    """Close an active slot and atomically log `kill` verdicts to memory/failed_niches.json."""
    base = root or _repo_root()
    try:
        closed = close_slot(base, slot=slot, verdict=verdict, reason=reason)
    except ValueError as exc:
        typer.echo(f"ERROR: {exc}", err=True)
        raise typer.Exit(code=1)
    if verdict == "kill":
        log_failed_niche(
            base / "memory",
            niche=closed["title"] or str(closed["idea_id"]),
            gate="INTAKE_CLOSE",
            reason=reason,
        )
        typer.echo(f"Closed {slot} as KILL and logged to memory/failed_niches.json.")
    else:
        typer.echo(f"Closed {slot} as {verdict.upper()}: {closed['title']}")


# ---------------------------------------------------------------------------
# Product Lifecycle Commands
# ---------------------------------------------------------------------------

@app.command("new")
def cmd_new(
    slug: str = typer.Argument(..., help="URL-safe product directory slug."),
    title: str = typer.Option(..., "--title", help="Canonical product title."),
    niche: str = typer.Option("", "--niche", help="Target niche description."),
    price: float = typer.Option(79.0, "--price", help="Canonical product price in USD."),
    promise: str = typer.Option("", "--promise", help="One-sentence core buyer promise."),
    living: bool = typer.Option(False, "--living", help="Enable Living Product update tracking."),
    validation_mode: Literal["commercial", "authority_seed"] = typer.Option(
        "commercial", "--validation-mode"
    ),
    root: Optional[Path] = typer.Option(None, "--root"),
) -> None:
    """Scaffold a lean 10-file product workspace under products/<slug>/."""
    try:
        created = scaffold_product(
            root or _repo_root(),
            slug=slug,
            title=title,
            niche=niche or slug.replace("-", " "),
            price_usd=price,
            core_promise=promise,
            living=living,
            validation_mode=validation_mode,
        )
    except FileExistsError as exc:
        typer.echo(f"ERROR: {exc}", err=True)
        raise typer.Exit(code=1)
    typer.echo(f"Initialized lean product workspace at {created}")


@app.command("score")
def cmd_score(
    evidence_file: Path = typer.Argument(..., exists=True, help="Path to evidence.json."),
    json_out: bool = typer.Option(False, "--json", help="Emit JSON output."),
) -> None:
    """Evaluate Gate 1 Evidence Wall, semantic consistency, and unified 30-pt Six-Filter score."""
    raw = json.loads(evidence_file.read_text(encoding="utf-8"))
    report = EvidenceReport.model_validate(raw)
    result = evaluate_opportunity(report)

    if json_out:
        typer.echo(json.dumps(result.__dict__, indent=2))
    else:
        typer.echo(f"Niche: {result.niche}")
        typer.echo(f"Score: {result.total_score}/{result.max_score}")
        typer.echo(f"Kill Signals ({len(result.kill_signals)}): {', '.join(result.kill_signals) or 'None'}")
        typer.echo(f"Gate 1 Evidence Wall: {'PASS' if result.gate_1_passed else 'FAIL'}")
        for issue in result.gate_1_issues:
            typer.echo(f"  - {issue}")
        typer.echo(f"Semantic Consistency: {'OK' if result.consistency_ok else 'REPAIR NEEDED'}")
        for issue in result.consistency_issues:
            typer.echo(f"  - {issue}")
        typer.echo(f"Decision: {result.decision} — {result.rationale}")

    if not result.gate_1_passed or not result.consistency_ok or result.decision == "KILL":
        raise typer.Exit(code=1)


@app.command("check-quality")
def cmd_check_quality(
    product_dir: Path = typer.Argument(..., exists=True, help="Path to products/<slug>."),
    min_words: int = typer.Option(150, "--min-words", help="Minimum words per canonical chapter."),
) -> None:
    """Gate 4: Run deterministic prose, Kill-Signal, placeholder, 5-Asset, and P1 QA checks."""
    report = run_quality_gate(product_dir, min_chapter_words=min_words)
    typer.echo(
        f"GATE 4 — Quality & Parity ({report.chapter_count} chapters, {report.total_words} words)"
    )
    for warn in report.warnings:
        typer.echo(f"  WARN: {warn}")
    for err in report.errors:
        typer.echo(f"  ERROR: {err}", err=True)
    if report.passed:
        typer.echo("GATE 4: PASS")
    else:
        typer.echo(f"GATE 4: FAIL ({len(report.errors)} error(s))", err=True)
        raise typer.Exit(code=1)


@app.command("build")
def cmd_build(
    product_dir: Path = typer.Argument(..., exists=True, help="Path to products/<slug>."),
    root: Optional[Path] = typer.Option(None, "--root"),
) -> None:
    """Single-source build: compile canonical Markdown + assets into dist/ deliverables."""
    result = build_product(product_dir, repo_root=root or _repo_root())
    typer.echo(f"Built Core Guide MD: {result.core_md}")
    typer.echo(f"Built Typst Source:  {result.typst_source}")
    typer.echo(f"Built Asset Pack:    {result.asset_zip}")
    if result.pdf_path:
        typer.echo(f"Compiled PDF:        {result.pdf_path}")
    if result.quick_start_pdf:
        typer.echo(f"Compiled Quick Start:{result.quick_start_pdf}")
    if result.epub_path:
        typer.echo(f"Compiled EPUB:       {result.epub_path}")
    if result.update_digest:
        typer.echo(f"Built Update Digest: {result.update_digest}")
    for note in result.notes:
        typer.echo(f"  NOTE: {note}")


@app.command("check-launch")
def cmd_check_launch(
    product_dir: Path = typer.Argument(..., exists=True, help="Path to products/<slug>."),
) -> None:
    """Gate 5: Audit cross-file consistency across state.yaml, quick_start.md, launch/, and dist/."""
    report = run_launch_check(product_dir)
    for warn in report.warnings:
        typer.echo(f"  WARN: {warn}")
    for err in report.errors:
        typer.echo(f"  ERROR: {err}", err=True)
    if report.passed:
        typer.echo("GATE 5: PASS")
    else:
        typer.echo(f"GATE 5: FAIL ({len(report.errors)} error(s))", err=True)
        raise typer.Exit(code=1)


@app.command("classify-update")
def cmd_classify_update(
    signal_text: str = typer.Argument(..., help="Description of external platform/regulatory change."),
) -> None:
    """Classify a Living Product signal into Cosmetic / Tactical / Structural / Invalidating."""
    res = classify_update_signal(signal_text)
    typer.echo(f"Tier: {res.tier}")
    typer.echo(f"Edit Core Manuscript: {'YES' if res.edit_core_manuscript else 'NO (patch/digest only)'}")
    typer.echo(f"Action: {res.recommended_action}")


# ---------------------------------------------------------------------------
# Cross-Run Memory Commands
# ---------------------------------------------------------------------------

@memory_app.command("log-fail")
def cmd_memory_fail(
    niche: str = typer.Option(..., "--niche"),
    gate: str = typer.Option(..., "--gate"),
    reason: str = typer.Option(..., "--reason"),
    score: Optional[int] = typer.Option(None, "--score"),
    root: Optional[Path] = typer.Option(None, "--root"),
) -> None:
    """Atomically record a killed/failed niche to memory/failed_niches.json."""
    entry = log_failed_niche(
        (root or _repo_root()) / "memory",
        niche=niche,
        gate=gate,
        reason=reason,
        score=score,
    )
    typer.echo(f"Logged failed niche '{entry['niche']}' at {entry['gate']}.")


@memory_app.command("log-pattern")
def cmd_memory_pattern(
    query: str = typer.Option(..., "--query"),
    channel: str = typer.Option(..., "--channel"),
    effectiveness: Literal["high", "medium", "dead_end"] = typer.Option("high", "--effectiveness"),
    notes: str = typer.Option("", "--notes"),
    root: Optional[Path] = typer.Option(None, "--root"),
) -> None:
    """Record a high-yield or dead-end research search pattern."""
    entry = log_search_pattern(
        (root or _repo_root()) / "memory",
        query=query,
        channel=channel,
        effectiveness=effectiveness,
        notes=notes,
    )
    typer.echo(f"Logged search pattern ({entry['effectiveness']}): {entry['query']}")


@memory_app.command("log-telemetry")
def cmd_memory_telemetry(
    slug: str = typer.Option(..., "--slug"),
    window_days: int = typer.Option(30, "--window-days"),
    sales: int = typer.Option(..., "--sales"),
    revenue: float = typer.Option(..., "--revenue"),
    refunds: int = typer.Option(0, "--refunds"),
    conversion: float = typer.Option(0.0, "--conversion"),
    channel: str = typer.Option(..., "--channel"),
    format_type: str = typer.Option("playbook_pack", "--format"),
    root: Optional[Path] = typer.Option(None, "--root"),
) -> None:
    """Record post-launch T+30 / T+90 revenue and refund telemetry."""
    entry = log_revenue_telemetry(
        (root or _repo_root()) / "memory",
        slug=slug,
        window_days=window_days,
        sales=sales,
        revenue_usd=revenue,
        refunds=refunds,
        conversion_pct=conversion,
        top_channel=channel,
        format_type=format_type,
    )
    typer.echo(
        f"Logged T+{entry['window_days']} telemetry for '{slug}': "
        f"{entry['sales']} sales, ${entry['revenue_usd']:.2f} revenue, {entry['refund_rate_pct']}% refunds."
    )


@memory_app.command("log-winner")
def cmd_memory_winner(
    slug: str = typer.Option(..., "--slug"),
    niche: str = typer.Option(..., "--niche"),
    format_type: str = typer.Option("playbook_pack", "--format"),
    price: float = typer.Option(..., "--price"),
    revenue: float = typer.Option(..., "--revenue"),
    sales: int = typer.Option(..., "--sales"),
    channel: str = typer.Option(..., "--channel"),
    root: Optional[Path] = typer.Option(None, "--root"),
) -> None:
    """Promote a revenue-proven product into memory/validated_winners.json."""
    try:
        entry = log_validated_winner(
            (root or _repo_root()) / "memory",
            slug=slug,
            niche=niche,
            format_type=format_type,
            price_usd=price,
            revenue_usd=revenue,
            sales=sales,
            top_channel=channel,
        )
    except ValueError as exc:
        typer.echo(f"ERROR: {exc}", err=True)
        raise typer.Exit(code=1)
    typer.echo(f"Logged revenue-validated winner '{entry['slug']}' (${entry['revenue_usd']:.2f}).")


@memory_app.command("summary")
def cmd_memory_summary(
    root: Optional[Path] = typer.Option(None, "--root"),
) -> None:
    """Print counts of accumulated cross-run memory records."""
    counts = memory_summary((root or _repo_root()) / "memory")
    for key, count in counts.items():
        typer.echo(f"  {key}: {count}")


# ---------------------------------------------------------------------------
# Opportunity Radar Commands
# ---------------------------------------------------------------------------

@radar_app.command("mine")
def cmd_radar_mine(
    query: str = typer.Argument(..., help="Search query (e.g. 'building permits' or 'CPSIA compliance')."),
    sources: str = typer.Option(
        "data_gov,hn",
        "--sources",
        help="Comma-separated adapters: data_gov, hn, reddit",
    ),
    limit: int = typer.Option(5, "--limit", min=1, max=25, help="Max results per source."),
    add_top: int = typer.Option(
        0, "--add-top", min=0, help="Automatically add top N ranked hits to intake/backlog.yaml."
    ),
    out_dir: Optional[Path] = typer.Option(None, "--out-dir", help="Report output directory."),
    root: Optional[Path] = typer.Option(None, "--root"),
) -> None:
    """Mine live signals from data.gov, HN, and/or Reddit and rank via unified 30-pt rubric."""
    base = root or _repo_root()
    requested: list[AdapterName] = []
    for raw in [s.strip() for s in sources.split(",") if s.strip()]:
        if raw not in ("data_gov", "hn", "reddit"):
            typer.echo(f"ERROR: Unsupported radar source '{raw}'. Use data_gov, hn, or reddit.", err=True)
            raise typer.Exit(code=1)
        requested.append(raw)  # type: ignore[arg-type]

    adapter_map = {
        "data_gov": search_data_gov,
        "hn": search_hn,
        "reddit": search_reddit,
    }
    hits: list[RadarHit] = []
    for src in requested:
        try:
            src_hits = adapter_map[src](query, rows=limit)
            hits.extend(src_hits)
            typer.echo(f"  [{src}] fetched {len(src_hits)} hit(s)")
        except Exception as exc:
            typer.echo(f"  [{src}] WARN: fetch failed ({exc})", err=True)

    if not hits:
        typer.echo("No hits retrieved from any selected source.", err=True)
        raise typer.Exit(code=1)

    ranked = rank_radar_hits(hits)
    report_dir = out_dir or (base / "intake" / "radar_reports")
    json_path, md_path = write_radar_report(report_dir, query, requested, ranked)
    typer.echo(f"Ranked {len(ranked)} candidates -> {md_path}")
    typer.echo(f"JSON telemetry: {json_path}")

    for idx, item in enumerate(ranked[:5], start=1):
        typer.echo(
            f"  #{idx} [{item.evaluation.total_score}/30] ({item.source}) {item.title}"
        )

    if add_top > 0:
        for item in ranked[:add_top]:
            engine = "dirty_data" if item.source == "data_gov" else "money_trails"
            entry = add_idea(base, title=item.title, engine=engine)
            typer.echo(f"  -> Added to backlog: {entry['id']}")

