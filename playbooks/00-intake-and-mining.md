# Playbook 00 — Signal Mining & WIP-Capped Intake

**Stage Goal:** Surface real market friction using the Three Discovery Engines and promote up to **3 active candidates** into `intake/slots/SLOT-{1..3}/` with a hard **7-day deadline**.

> *"Ideation is not a product. A good framework should reject more ideas than it advances."*

---

## Pre-Flight Checks

1. Run `kpf intake status` to inspect open slots (`SLOT-1`, `SLOT-2`, `SLOT-3`).
   - If all 3 slots are occupied, **do NOT mine new ideas**—finish or close an existing slot first (`kpf intake close SLOT-X --verdict <admit|park|kill> --reason "..."`).
2. Read `memory/failed_niches.json` and `memory/search_patterns.json`. Do not re-test a previously killed niche unless a clear structural trigger changed (new regulation, platform shift, narrower buyer).

---

## The Three Discovery Engines (No Blind Brainstorming)

Pick one engine per mining pass and target **high-stakes, process-heavy, compliance, or operational niches** suited to downloadable playbooks, SOPs, templates, calculators, or living kits (explicitly excluding SaaS and giant video courses).

### Engine 1: Community Money Trails
Search Reddit, HN, niche forums, LinkedIn, and software review sites (G2/Capterra/Shopify App Store) for money already changing hands:
- `"[niche] paid $" OR "[niche] spent $"`
- `"[niche] hired someone" OR "[niche] consultant cost"`
- `"[niche] spreadsheet" OR "[niche] workaround"`
- `"[niche] wasted money" OR "[niche] finally worth it"`

### Engine 2: Public-Data Arbitrage ("Dirty Data")
Identify broken government/regulatory portals where compliance friction creates immediate commercial urgency:
- Permits, professional licensing, inspections, code violations, procurement bids, FDA/USDA labeling, zoning/ADU rules, tax filings, municipal fee schedules.
- Look for: *who loses money or time when they misread this public data?*

### Engine 3: Workflow Compression
Find recurring operational or first-time high-stakes tasks where buyers currently stitch together 4+ browser tabs, outdated blog posts, and brittle spreadsheets, and where a mistake costs >$500 or >10 hours.

---

## Output & Promotion

1. Log raw candidate ideas into `intake/backlog.yaml`:
   ```bash
   kpf intake add "Solo therapist insurance panel credentialing" --engine money_trails --buyer "Solo therapists in years 1-2"
   ```
2. Select the sharpest candidate (situational buyer + obvious pain trigger) and promote into an open slot:
   ```bash
   kpf intake promote <idea-id> --slot SLOT-1
   ```
3. Verify `intake/slots/SLOT-1/slot.yaml` has a 7-day `deadline` set.

---

## Next Step
- In `DISCOVER` mode: stop and summarize open slots + top backlog candidates.
- In `VALIDATE` or `FULL` mode: read `playbooks/01-desk-validation.md`.
