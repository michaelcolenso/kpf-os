# Playbook 01 — Desk Validation (Evidence Wall & Unified 30-Point Filter)

**Stage Goal:** Prove real willingness to pay and acute, specific pain *before* writing strategy or prose—or kill the idea fast and log why.

---

## Step 1: Spending Archaeology & Pain Mapping

Using live web search and page browsing, inspect actual buyer discussions (target 30–50 relevant threads/reviews) and write `evidence.json` (in the active slot directory or product folder) containing:

1. **`spending_signals` (minimum 3 concrete signals):**
   - Each signal MUST include `source_url`, `quote` (verbatim), `signal_type` (`service_spend`, `software_spend`, `course_or_template`, `lost_revenue`, `time_cost`), and `amount_usd` (or `hours_spent` converted at `$50–$100/hr` pro, `$25–$50/hr` hobbyist).
2. **`pain_map`:**
   - `situational_buyer`: Define by **situation + trigger**, never bare demographics (e.g., *"Solo eBay reseller preparing first Schedule C after crossing $10k gross"*).
   - `core_question`: Must pass the **Single-Question Tiebreaker**: *"If a buyer solved only this one question, would the purchase feel worth it?"*
   - `current_workaround`: What buyers stitch together today and specifically why it fails.
   - `consequence`: Quantified money, time, or compliance risk of getting it wrong.
3. **`language_bank` (minimum 10 verbatim quotes):**
   - Exact buyer wording describing pain, failed tools, and `"ideal_solution_language"`. This pipes directly into Stage 4 drafting and Stage 5 sales copy.
4. **`competitors` & `price_anchors`:**
   - Map direct competitors (price, format, promise, documented weaknesses) plus full alternatives (`$0` DIY, `$10–$30` generic ebooks, `$200–$500` courses, `$500–$5,000` services/consultants/SaaS).
   - Identify the **Value Wedge**: price at **10–20% of problem cost** (`$19–$49` field manual or `$79–$199` operational playbook/toolkit).

### GATE 1 — Evidence Wall (Hard Stop)
- **PASS:** ≥ 3 concrete `$`/time spending signals with source URLs + specific `core_question` + documented workaround + ≥ 10 verbatim `language_bank` quotes.
- **FAIL:** Only vague interest or unquantified complaints.
  - **Mandatory Action on FAIL:** Run `kpf memory log-fail` and `kpf memory log-pattern`, close the intake slot as `kill`, and **stop**.

---

## Step 2: Unified 30-Point Six-Filter Scoring + 10 Hard Kill Signals

Score each filter **1–5** in `evidence.json` under `"scores"`, using these exact anchors:

| Filter | 1 (Weak) | 3 (Moderate) | 5 (Strong) |
|---|---|---|---|
| `buyer_clarity` | Category without buyer | Demographic without trigger | Situational buyer + named urgent trigger |
| `pain_severity_and_spending` | Mild annoyance, zero spend | Time-wasting workaround | Urgent revenue/compliance cost; $500+ alternatives |
| `monetization_value_wedge` | Crowded $10 commodity | $29–$49 impulse ceiling | Clear 10–20% value wedge ($49–$199) vs. $500+ DFY |
| `distribution_realism` | *"Hope / SEO / go viral"* | Paid ads or broad channels | Named organic communities where first 100 buyers live |
| `build_and_asset_feasibility` | Needs software or >6 weeks | Research-heavy, 4 weeks | Shippable in 1–3 weeks; maps cleanly to 5-Asset Pack |
| `defensibility_and_leverage` | Replaceable by 1 LLM prompt | Curated workflow | Verified dirty-data/compliance synthesis, templates, or living updates |

Check all **10 Hard Kill Signals** and record any triggered IDs in `"kill_signals"`:
`blurry_buyer`, `smells_like_feature`, `hand_wavy_monetization`, `polite_pain`, `wishful_distribution`, `broad_wedge`, `unreachable_buyer`, `heavy_build_before_proof`, `legally_contaminated_no_sme`, `fun_tooling_bias`.

---

## Step 3: Run Deterministic Validator & Gate 2

Execute:
```bash
kpf score <path-to-evidence.json>
```
The CLI deterministically validates:
1. Gate 1 evidence completeness (3+ URL-backed signals, core question, workaround, language bank).
2. Prose-vs-score semantic consistency (e.g., flags high `distribution_realism` with zero named channels, or low `buyer_clarity` despite a concrete buyer trigger). If consistency issues are returned, repair `evidence.json` once and re-run `kpf score`.
3. Decision Band & Auto-Veto:
   - **26–30 (and < 2 Kill Signals):** `ADVANCE`
   - **21–25 (and < 2 Kill Signals):** `TEST_WEDGE` (narrow scope, then advance)
   - **16–20 (and < 2 Kill Signals):** `PIVOT` — pause and ask the human whether to narrow or kill.
   - **≤ 15 OR ≥ 2 Kill Signals:** `KILL` (auto-veto overrides score).

*Override Rule:* Maximum **1 documented human override** per product (only for structural/data-availability distortion), logged in `state.yaml`.

### Mandatory Action on `KILL`
1. Run `kpf memory log-fail --niche "<niche>" --gate GATE_2 --score <N> --reason "<why>"`.
2. Log effective/dead-end queries via `kpf memory log-pattern`.
3. Close the intake slot (`kpf intake close SLOT-X --verdict kill --reason "..."`) and **stop**.

---

## Next Step
- On `ADVANCE` / `TEST_WEDGE`: initialize the product workspace (`kpf new <slug> --title "..." --price <P>`) and copy `evidence.json` into `products/<slug>/evidence.json`, then close the intake slot as `admit`.
- In `VALIDATE` mode: stop and present the Gate 1 & Gate 2 summary.
- In `FULL` mode: read `playbooks/02-market-sprint.md`.
