# Playbook 05 — Single-Source Build, VoC Launch & Living Maintenance

**Stage Goal:** Compile the 4-Part Deliverable Stack from single-source Markdown, generate a Voice-of-Customer launch kit passing **Gate 5**, and operate the post-launch Living Product & Revenue Telemetry loop.

*(Note: In `LAUNCH` mode on an existing product, verify `state.yaml`, `manuscript/ch*.md`, and `assets/` exist and start directly at Step 1.)*

---

## Step 1: Quick Start & Single-Source Build (`kpf build`)

1. Write `products/<slug>/quick_start.md` (strictly 1 page — refund prevention):
   - **5-Minute Win:** Immediate clarity / first gate check.
   - **15-Minute Win:** Complete the primary worksheet or Go/No-Go gate.
   - **30-Minute Win:** Execute the first concrete workflow step using the Master Tracker.
   - Include an exact **Asset Map** listing every filename in `assets/`.
2. Optional native vector diagrams: Author modular Typst/CeTZ diagrams under `products/<slug>/diagrams/*.typ`.
3. Run the deterministic single-source compiler:
   ```bash
   kpf build products/<slug>
   ```
   This builds directly from `manuscript/ch*.md` (never hand-edit generated `.typ` prose!) into `products/<slug>/dist/` (gitignored):
   - `<slug>_Core_Guide.md` (canonical assembled Markdown)
   - `typst/main.typ` → `<slug>_Core_Guide.pdf` (when `typst` CLI is installed)
   - `<slug>_Core_Guide.epub` (when `pandoc` CLI is installed)
   - `<slug>_Asset_Pack.zip` (all `assets/*` + `quick_start.md`)
   - `<slug>_Update_Digest.md` (auto-built when `updates/patches/` has entries)

---

## Step 2: Commercial Positioning & VoC Launch Kit (`launch/`)

Anchor price cleanly inside the Value Wedge:
- **Field Manual Tier (`$19–$49`):** Compressed 5k–10k word authority guide + core toolkit (e.g., `$19` founding / `$29` standard / `$49` bundle).
- **Operational Playbook Tier (`$79–$199`):** Process/compliance/B2B system anchored at **10–20% of problem cost**, below `$500–$5,000` services/SaaS.

Using verbatim quotes from `evidence.json` (`language_bank`) and `immutable_brief.md`, generate under `products/<slug>/launch/`:
1. **`sales_page.md`:** VoC headline, problem agitation using buyer quotes, before/after transformation, exact deliverables stack (matching `dist/` filenames), price anchoring, 30-day risk-reversal guarantee.
2. **`storefront_listing.md`:** Gumroad / LemonSqueezy title, short description, tags, cover headline/subhead, and optional order bump (e.g., editable Notion/CSV pack).
3. **`lead_magnet.md`:** A genuinely standalone quick-win asset (no teaser fluff) with a clean upgrade CTA to the full playbook.
4. **`launch_sequence.md`:** 5 organic community launch posts tailored to the communities in `evidence.json`:
   - Post 1: Problem & mistake teardown (zero pitch)
   - Post 2: Solution architecture reveal
   - Post 3: Research & manual-delivery proof
   - Post 4: Top objection / edge-case breakdown
   - Post 5: Two-futures founding call
5. **`faq_and_objections.md`:** Direct, Register-A answers to the top 6–10 buyer doubts (including *"Can't I just ask ChatGPT?"* and *"Does this apply to my situation?"*).

---

## GATE 5 — Launch Consistency Check (Automated)

Run:
```bash
kpf check-launch products/<slug>
```
This deterministically audits:
- All required `launch/*.md` files exist and are non-empty.
- `dist/` contains the compiled Core Guide and `<slug>_Asset_Pack.zip`.
- Product title, exact price, and core promise in `state.yaml` match `sales_page.md` and `storefront_listing.md` (zero cross-file pricing/title drift).
- Every asset referenced in `quick_start.md` exists in `assets/`.

On `REVISE`: fix mismatches and re-run `kpf check-launch`. On `PASS`: record Gate 5 in `state.yaml` and publish to storefront.

---

## Step 3: Living Product Maintenance (`MAINTAIN` Mode)

For living products (`living: true` in `state.yaml`), separate stable frameworks (`manuscript/`) from fast-changing operational facts (`updates/`):

1. Log incoming platform/regulatory/UI changes into `updates/signals/YYYY-MM-DD_<slug>.md`.
2. Classify every signal deterministically:
   ```bash
   kpf classify-update "<signal description>"
   ```
   - **`Cosmetic`** (UI label rename, minor wording) → log only, batch into next digest.
   - **`Tactical`** (changed fee, updated link, new form field) → write patch in `updates/patches/` + rebuild `Update_Digest`.
   - **`Structural`** (new workflow stage, major platform rule change) → issue minor version (`v1.1`) + update affected asset.
   - **`Invalidating`** (core premise/regulation deprecated) → trigger major version (`v2.0`) rewrite or sunset notice.
3. **Rule:** *Facts change → patches; mental models change → versions.* The Update Sentinel NEVER mutates `manuscript/` directly for `Cosmetic`/`Tactical` signals.

---

## Step 4: Closed-Loop Revenue Telemetry (`T+30` & `T+90`)

**Never** log a product to `memory/validated_winners.json` before real buyers pay. At `T+30` and `T+90` post-launch:
```bash
kpf memory log-telemetry --slug <slug> --sales <N> --revenue <USD> --refunds <R> --conversion <pct> --channel "<top channel>"
```
If profitable and refund rate < 10%, promote to `memory/validated_winners.json` via `kpf memory log-winner`, capturing what format, price wedge, and community channel actually converted.
