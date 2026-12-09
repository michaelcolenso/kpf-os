# Playbook 04 — Isolated Multi-Role Production & Adversarial QA

**Stage Goal:** Produce a dense, Register-A manuscript and standalone 5-Asset Pack without context decay or self-grading bias, passing **Gate 4** before any visual layout work begins.

---

## Role Isolation Protocol

Execute these **5 distinct roles** in isolated subagent invocations (or clean-context passes reading ONLY the listed input files). Process chapters in topological order of `prerequisites` in `skeleton.yaml`.

---

### Role 1: Scout (Fact & Evidence Mapper — Zero Prose)
- **Inputs:** `immutable_brief.md`, `knowledge_base.json`, current chapter entry from `skeleton.yaml`.
- **Task:** Map verified facts, examples, and numbers 1:1 onto each entry in `key_beats` and fulfill `required_assets`. Do targeted web search if a beat needs an extra primary source.
- **Hard Epistemic Rule:** If a required fact, benchmark, or source cannot be verified, emit `[MISSING ASSET: <what is missing + suggested proxy>]` and **HALT** the chapter for human/research resolution. Never invent statistics or fake case studies.
- **Output:** `manuscript/chXX_research.md` ending with `## Handoff Notes` for the Drafter.

---

### Role 2: Beat Drafter (Anti-Compression Prose Writer)
- **Inputs:** `immutable_brief.md`, `decision_ledger.md`, preceding chapter summary (`manuscript/ch(XX-1)_summary.md`), `manuscript/chXX_research.md`, current beat + prior beats drafted in this chapter.
- **Task:** Draft **one beat at a time** (concatenating into `manuscript/chXX_draft.md`) to prevent LLM word-count compression:
  - Lead with urgent buyer pain—never throat-clearing intros.
  - Write strictly in **Register A** voice using `language_bank` phrasing.
  - For operational/how-to sections, include clear `Outcome:`, `Steps:`, `Example:`, and `Verification:` blocks.
  - Respect confidence rules from `knowledge_base.json` (`HIGH` direct, `MEDIUM` attributed, `LOW` range/anecdote).
  - Zero meta-commentary; output clean Markdown prose only.

---

### Role 3: Asset Builder (Parallel Operational Toolkit)
- **Inputs:** `immutable_brief.md`, `knowledge_base.json`, `skeleton.yaml`, and structure-only skeletons from `templates/shared-assets/`.
- **Task:** Build the 5 mandatory operational assets under `products/<slug>/assets/` (plus max 2 genuine bonuses):
  - `01_master_tracker.*` (CSV/MD)
  - `02_go_no_go_gate.md`
  - `03_sequence_checklist.md`
  - `04_worksheet.md`
  - `05_verification_sheet.md`
- **Rules:**
  - **Standalone Test:** Every asset must be usable on its own without re-reading the entire core guide.
  - **Structure-Only Reuse:** Reuse layouts from `templates/shared-assets/`, NEVER thresholds, examples, or numbers.
  - **Placeholder Hygiene:** Mark buyer fill-in slots strictly as `{{BUYER_INPUT: clear description}}`. Never leave `[TODO]`, `[TBD]`, or `[PLACEHOLDER]` in finished files.

---

### Role 4: Continuity Editor (XML-Delimited Multi-Artifact Output)
- **Inputs:** `immutable_brief.md`, `decision_ledger.md`, chapter entry from `skeleton.yaml`, `manuscript/chXX_draft.md`.
- **Task:** Edit the full chapter for Register A rhythm, density (*"Can 20% be cut without losing utility?"*), transition flow, Kill Signal elimination, and Ledger consistency.
- **Output Format (DO NOT wrap prose inside JSON):**
  Emit exactly three XML blocks:
  - `<final_text>` → write to `manuscript/chXX.md`
  - `<summary>` → write to `manuscript/chXX_summary.md` (~200 words noting exact narrative handoff point)
  - `<ledger_updates>` → append new locked definitions/rules to `decision_ledger.md`
- Update chapter `status: locked` in `skeleton.yaml` once written.

---

### Role 5: Adversarial Refund-Risk Editor (Mandatory Fresh Context)
- **Inputs:** `immutable_brief.md`, `knowledge_base.json`, all `manuscript/ch*.md`, all `assets/*`.
- **Task:** Act as a skeptical buyer looking for reasons to demand a refund. Write `qa/adversarial_review.md` containing:
  1. **Refund Risk Map:** Specific places where a buyer gets stuck, hits ambiguity, lacks a concrete example, or faces missing asset instructions.
  2. **Register A vs. Register B Audit:** Flag every textbook/AI-report seam.
  3. **Over-Cut Recovery Check:** Identify any punchy insights or concrete micro-examples that were over-sanitized during editing and should be restored.
  4. **Fix Queue:** Strict `P1` (blocker — must resolve before Gate 4) and `P2` (recommended) items with checkboxes `- [ ] [P1-1] ...` and acceptance criteria.
- Resolve every `P1` item in canonical `manuscript/ch*.md` or `assets/*` and mark `- [x]` in `qa/adversarial_review.md`.

---

## GATE 4 — Editorial & Content Parity Lock

> *No visual layout or typesetting begins until Gate 4 exits `0`.*

Run the deterministic quality gate:
```bash
kpf check-quality products/<slug>
```
This automatically verifies:
- Real chapter prose exists (`draft_log.md` / `*_summary.md` excluded) and meets minimum word bounds.
- Zero Kill Signals / banned LLM phrases and zero unguarded ambiguity (`"it depends"` requires `"decision tree"` or `"if/then"` within 500 chars).
- Zero unfinished placeholders (`[TODO]`, `[TBD]`, `[PLACEHOLDER]`, `[MISSING ASSET]`) while allowing `{{BUYER_INPUT:...}}` in `assets/`.
- All 5 mandatory asset types exist, are non-empty, and are referenced from the manuscript.
- Zero unchecked `P1` blockers remain in `qa/adversarial_review.md`.

Record Gate 4 in `state.yaml`.

## Next Step
Read `playbooks/05-build-launch-living.md`.
