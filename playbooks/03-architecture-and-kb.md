# Playbook 03 — Grounded Architecture & Synthesis Firewall

**Stage Goal:** Lock scope, voice, verified facts, and the 5-Asset operational structure using exactly **4 lean control files**—no 41-file scaffolding bloat.

---

## The 4 Control Files (`products/<slug>/`)

### 1. `immutable_brief.md` (Constitutional Anchor)
Re-injected into *every* Stage 4 subagent call. Must define:
- **Core Thesis & 1-Sentence Promise** + explicit **Before → After Transformation Map**.
- **Situational Target Buyer** & **Price Anchor** (imported from `evidence.json`).
- **Scope Exclusions & Replacement Rule:** List explicitly what is *NOT* in this product. Rule: *no new section may be added later unless it names what existing content it replaces.*
- **Register A Voice Standard:**
  - Include 3–5 concrete gold-standard voice anchor sentences (*"protect these"*): declarative, compressed, active voice, trusts the reader.
  - Explicit **Kill Signals (DO NOT USE):**
    - Banned words: `delve`, `tapestry`, `crucible`, `testament`, `landscape`, `game-changer`, `unlock`, `elevate`, `seamless`.
    - Banned Register B tics: `"Research shows..."`, `"According to..."`, `"It is important to note..."`, `"In conclusion"`, rhetorical throat-clearing, performative enthusiasm.
    - Banned content: generic filler advice, unlabelled hypothetical case studies.

### 2. `knowledge_base.json` (Anti-Hallucination Grounding Firewall)
Consolidate all research from Stage 1 + Stage 2 manual deliveries *before* any prose is written:
- **`verified_facts` (minimum 10):** Each with `id`, `claim`, `source_url`, `source_type`, `confidence` (`HIGH` = state directly; `MEDIUM` = light attribution; `LOW` = range/anecdote only), and `usable_in_product: true|false`.
- **`contradictions`:** Every conflicting claim found in the wild with a mandatory `how_to_handle_in_draft` editorial ruling.
- **`compliance_risk`:** Explicit risk classification (`none`, `low`, `regulated_legal_tax_medical`). If `regulated_legal_tax_medical`, MUST define required buyer disclaimer language and SME verification checklist (preventing dangerous advice such as recommending non-BAA consumer tools for HIPAA workflows).
- **`pitfalls`:** Top 5–10 concrete buyer failure modes + how to detect them.
- **`language_bank_consolidated`:** Deduplicated verbatim VoC quotes mapped to buyer objections and chapter hooks.

*(Research Saturation Rule: Stop researching when 2 consecutive targeted searches yield <10% net-new facts.)*

### 3. `skeleton.yaml` (Structured Beat Plan & 5-Asset Map)
Model every chapter/module as structured data, not a vague bullet list:
- Global `target_words` (typically **5,000–10,000 words** for a compressed Field Manual; **8,000–18,000 words** for an Operational Playbook).
- Per-chapter fields: `id`, `title`, `promise`, `target_words`, `prerequisites: []`, `status: pending`, `key_beats: []`, `required_assets: []`.
- **Mandatory 5-Asset Rule (Enforced by Gate 4):**
  Map at least one concrete asset for each of the 5 operational types into `required_assets`:
  1. `master_tracker` — Single source of truth (CSV / Notion / Sheet)
  2. `go_no_go_gate` — Binary decision checklist
  3. `sequence_checklist` — Order-enforcing execution list
  4. `worksheet` — Calculation or trade-off analysis tool
  5. `verification_sheet` — Proof of correctness / QA sign-off
  *(Rule: Every operational chapter must produce or directly reference at least one asset. Optional bonuses: max 2, never stripped from core utility.)*
- **Personalization Skip Decision Tree:** Only include a `personalization_spec` if (a) buyer variation creates a major value delta, (b) outputs materially differ per segment, AND (c) rules are finite and stable (not brittle live regulatory tables). Otherwise set `personalization: skipped` with a 1-line rationale.

### 4. `decision_ledger.md` (Append-Only Semantic Continuity)
Initialize with locked terminology, framework names/counts (e.g., *"Six Filters — never introduce a seventh"*), pricing tiers, and product naming rules.

---

## Architecture Lock Checklist
Before proceeding to Stage 4, verify:
- [ ] `immutable_brief.md` has Register A voice anchors + explicit exclusions.
- [ ] `knowledge_base.json` has ≥ 10 verified facts, resolved contradictions, and `compliance_risk` set.
- [ ] `skeleton.yaml` covers all 5 mandatory asset categories and topological `prerequisites`.
- [ ] `decision_ledger.md` is initialized and `state.yaml` stage updated to `stage_4_production`.

## Next Step
Read `playbooks/04-production-and-qa.md`.
