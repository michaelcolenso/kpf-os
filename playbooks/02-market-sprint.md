# Playbook 02 — Market Validation Sprint (7–14 Days)

**Stage Goal:** Validate real external buyer pull *before* investing weeks in drafting a full playbook and operational asset pack.

> *"If no one wants the manual result, a polished PDF will not save you."*

---

## Validation Modes

Check `validation_mode` in `products/<slug>/state.yaml`:
- **`commercial` (Default):** Gate 3 MUST pass with real buyer proof before entering Stage 3.
- **`authority_seed` (Explicit Human Opt-In Only):** Used when intentionally producing a flagship book or category-authority lead asset without pre-sales. Requires explicit `bypass_reason` recorded in `state.yaml` before skipping to Stage 3.

---

## The 14-Day Ghost Offer & Micro-Asset Protocol

### Days 1–3: Build the Proof Wedge (Not the Full Product)
1. Extract **one high-utility standalone micro-asset** from `evidence.json` (e.g., a 1-page Go/No-Go checklist, cost calculator, or mistake teardown) that solves a slice of the `core_question` in under 10 minutes.
2. Draft a **1-page Ghost Offer / Founding Pre-Sale Page** using verbatim `language_bank` phrases:
   - Exact situational buyer headline.
   - Core promise + exact 5-asset deliverables list.
   - Founding price (~40–50% off planned v1.0 price) with a 100% no-questions-asked refund/delivery-date guarantee.

### Days 4–10: Organic Distribution Into Named Communities
Deploy directly into the communities identified in `evidence.json` (zero paid ads):
1. **Mistake Teardown Post:** Share 3 concrete failure modes uncovered in research + link/offer the free micro-asset.
2. **Direct Outreach (10–20 target buyers):** Short, non-spammy DM/email asking what currently breaks in their workflow and offering the micro-asset.
3. **Concierge / Pre-Sale Pitch:** For buyers who engage, offer either Founding Pre-Sale access OR a paid 1-on-1 manual walkthrough (*"I'll assemble your checklist/tracker manually for $X while building the v1.0 playbook"*).

### Days 11–14: Manual Delivery & Edge-Case Capture
- Deliver manually to 1–3 early buyers/testers.
- Append real objections, stumbling blocks, and verbatim questions directly into `products/<slug>/evidence.json` (`sprint_results` and `language_bank`).

---

## GATE 3 — Real Buyer Signal

Evaluate empirical sprint output (do NOT grade on politeness or compliments):

- **PASS (any one threshold met):**
  - ≥ 3 founding pre-orders paid, **OR**
  - ≥ 2 paid concierge deliveries completed, **OR**
  - ≥ 25 qualified target-buyer opt-ins for the micro-asset **AND** ≥ 5 explicit replies detailing their current bottleneck.
- **FAIL:** Polite silence, zero pre-orders, or only non-buyer curiosity.
  - **Mandatory Action on FAIL:** Log results via `kpf memory log-fail --niche "<niche>" --gate GATE_3 --reason "<sprint outcome>"`, update `state.yaml` to `killed`, and **stop**. Never rationalize silence as *"the market isn't ready."*

---

## Anti-Self-Deception Checklist (Before Passing Gate 3)
- Did real target buyers—not friends or generic peers—respond?
- Did we avoid expanding a weak wedge just to manufacture interest?
- Are the exact edge cases discovered during manual delivery captured for Stage 3?

---

## Next Step
- Record Gate 3 verdict in `products/<slug>/state.yaml`.
- In `SPRINT` mode: stop and present sprint metrics + captured buyer edge cases.
- In `FULL` mode: read `playbooks/03-architecture-and-kb.md`.
