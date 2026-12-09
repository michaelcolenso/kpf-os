# KPF-OS — Knowledge Product Operating System

**KPF-OS** is an agent-native operating system + thin deterministic toolbelt for **ideating, validating, pre-selling, building, packaging, launching, and maintaining** digital knowledge products (playbooks, field manuals, operational SOPs, template systems, and living toolkits).

It synthesizes the proven mechanics from five predecessor experiments—combining **Just-In-Time (JIT) agent playbooks**, **WIP-capped discovery**, **Spending Archaeology**, **Six-Filter + Kill-Signal scoring**, **14-day Ghost Offer pre-validation**, **stateless beat-by-beat production**, **Adversarial Refund-Risk QA**, **single-source Markdown → Typst/EPUB/ZIP packaging**, and **Living Product updates**—while eliminating scaffolding bloat, single-context self-grading, and MD↔layout drift.

---

## Architecture at a Glance

```text
Stage 0: Signal Mining & WIP Intake       (Max 3 active slots, 7-day cap)
    │
Stage 1: Desk Validation                  ── GATE 1: Evidence Wall (3+ $ / time proofs + Core Question)
    │                                     ── GATE 2: Unified 30-Pt Six-Filter Score (<2 Kill Signals)
    │                                        (Any FAIL logs atomically to memory/failed_niches.json)
    ▼
Stage 2: Market Validation Sprint         ── GATE 3: Real Buyer Signal (7–14d Ghost Offer / Pre-Sale)
    │                                        (Optional AUTHORITY_SEED bypass logged in state.yaml)
    ▼
Stage 3: Grounded Architecture            4 control files only: immutable_brief, knowledge_base,
    │                                     skeleton.yaml (5-Asset Rule), decision_ledger
    ▼
Stage 4: Isolated Multi-Role Production   Scout -> Beat Drafter -> Asset Builder -> Continuity Editor
    │                                     (XML output) -> Adversarial Refund-Risk Editor (Fresh Context)
    │                                     ── GATE 4: Deterministic Quality & Parity Lock (kpf check-quality)
    ▼
Stage 5: Single-Source Build & Launch     Markdown -> Typst/PDF + EPUB + Asset Pack ZIP + VoC Launch Kit
    │                                     ── GATE 5: Cross-File Launch Consistency (kpf check-launch)
    ▼
Living Maintenance & Revenue Memory       Update Sentinel (4-tier classifier) + T+30/T+90 Revenue Retro
```

---

## Quick Start

### 1. Install the Deterministic Toolbelt

```bash
uv venv && source .venv/bin/activate
uv pip install -e ".[dev]"
pytest
```

*(Optional for PDF/EPUB compilation: install [`typst`](https://typst.app/) and [`pandoc`](https://pandoc.org/). The ZIP Asset Pack and assembled Markdown build work with pure Python stdlib.)*

### 2. Run as an Agentic Workflow

Open this repository in Claude Code, Cursor, Antigravity, or any tool-using coding agent and issue a command:

- `"Run KPF-OS VALIDATE mode on 'solo therapist insurance credentialing'"`
- `"Run KPF-OS SPRINT mode on products/my-niche"`
- `"Run KPF-OS BUILD mode on products/my-niche"`
- `"Run KPF-OS LAUNCH mode on products/my-niche"`
- `"Run KPF-OS FULL mode on '<niche>'"`

The agent reads [`CLAUDE.md`](CLAUDE.md) first, loads each playbook in `playbooks/` **just-in-time**, delegates isolated production/QA roles cleanly, and enforces hard gates via the `kpf` CLI.

---

## Deterministic CLI (`kpf`)

| Command | Purpose |
|---|---|
| `kpf radar mine "<query>" --sources data_gov,hn,reddit` | Mine live signals from data.gov, HN Algolia, and Reddit and rank via 30-pt Six-Filter rubric |
| `kpf intake status [--strict]` | Show WIP-capped discovery slots (`SLOT-1..3`) and 7-day deadlines |
| `kpf intake add "<idea>" --engine <money_trails\|dirty_data\|workflow>` | Add a raw idea to `intake/backlog.yaml` |
| `kpf intake promote <idea-id> --slot SLOT-1` | Promote an idea into an empty rotation slot (enforces WIP ≤ 3) |
| `kpf intake close SLOT-1 --verdict <admit\|park\|kill> --reason "..."` | Close a slot and atomically log `kill` verdicts to `memory/failed_niches.json` |
| `kpf new <slug> --title "..." --price 79` | Initialize a lean 10-file product workspace under `products/<slug>/` |
| `kpf score <evidence.json>` | Run unified 30-pt Six-Filter scoring, Kill-Signal veto, and semantic consistency checks |
| `kpf check-quality <product-dir>` | **Gate 4:** Ambiguity lint, Kill Signals, placeholder hygiene, 5-Asset Rule, P1 QA check |
| `kpf build <product-dir>` | Single-source build: assembled MD, Typst source (+ PDF if `typst` installed), EPUB (+ `pandoc`), and Asset Pack ZIP |
| `kpf check-launch <product-dir>` | **Gate 5:** Cross-file price/title/promise/asset consistency check across `launch/` and `dist/` |
| `kpf classify-update "<signal text>"` | Classify a post-launch change into `Cosmetic`, `Tactical`, `Structural`, or `Invalidating` |
| `kpf memory summary` | Inspect accumulated winners, killed niches, high-yield search patterns, and revenue telemetry |

---

## Core Design Principles

1. **Agent-as-Runtime + Thin Deterministic Toolbelt** — No hollow API-wrapper boilerplate. The agent does live search, synthesis, drafting, and editing; Python enforces math, linting, packaging, and atomic memory writes.
2. **Radical File Minimalism** — One `state.yaml` per product (never dual conflicting trackers) and ~10 canonical source files instead of 41-file scaffolding.
3. **Role Isolation** — Scout, Beat Drafter, Asset Builder, Continuity Editor, and Adversarial Refund-Risk Reviewer run in fresh contexts to prevent self-grading and context decay.
4. **Placeholder Hygiene** — Buyer template fields use `{{BUYER_INPUT: description}}` (explicitly allowed in `assets/`); unfinished author markers (`[TODO]`, `[TBD]`, `[PLACEHOLDER]`, `[MISSING ASSET]`) fail Gate 4 everywhere.
5. **Single-Source Publishing** — Canonical Markdown (`manuscript/ch*.md`) is the *only* editable prose source. Typst/PDF, EPUB, and ZIP bundles are compiled artifacts (`dist/` is gitignored).
6. **True Revenue Memory** — Killed niches are recorded *immediately* at Gates 1–3. "Winning niche" status is granted only after real `T+30` / `T+90` sales & refund telemetry is logged.
