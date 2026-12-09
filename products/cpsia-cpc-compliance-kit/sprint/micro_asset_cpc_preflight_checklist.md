# Amazon CPC Rejection Pre-Flight & July 2026 CPSC eFiling Checklist

> **Compliance & Legal Disclaimer:** This checklist is an operational preparation tool synthesized from published CPSC rules (`16 CFR 1107`, `1109`, `1110`) and Amazon Seller Central compliance rejection patterns. It is **not legal advice**. Always verify product-specific testing scope with a CPSC-accepted laboratory or qualified product-safety professional.

---

## Part 1: The 7 Mandatory CPC Elements (`16 CFR 1110.11`)

Every Children's Product Certificate (CPC) is a self-issued document backed by CPSC-accepted lab test reports. No specific template is required, **but omitting any one element causes rejection**:

- [ ] **1. Product Identification:** Exact product name, model/SKU, and description matching your Amazon ASIN/Etsy listing title word-for-word (`16 CFR 1110.13(a)`: **one certificate per product**, not per shipment or SKU family).
- [ ] **2. Every Applicable Safety Citation:** List each CPSC regulation separately (e.g., `16 CFR Part 1303` lead paint, `15 USC 1278a` total lead, `16 CFR Part 1307` phthalates, `ASTM F963-23` toy safety, `16 CFR 1501` small parts).
- [ ] **3. Certifier Contact Info:** Full legal name, street address, and phone number of the **US importer of record** or domestic manufacturer (never your foreign factory).
- [ ] **4. Records Custodian Contact Info:** Name, full email, street address, and phone number of the person maintaining test records (`16 CFR 1107.26`: retain for **5 years**).
- [ ] **5. Date & Place of Manufacture:** Month/year AND city/state/country where the batch was manufactured.
- [ ] **6. Date & Place of Testing:** Date(s) and location where compliance testing occurred.
- [ ] **7. Third-Party CPSC-Accepted Lab:** Exact lab name, address, phone number, and CPSC Lab ID matching CPSC's official accepted-lab registry.

*Operational Rule:* Keep the CPC available for CPSC or Customs inspection **within 24 hours** of request (`16 CFR 1110.13`).

---

## Part 2: The 5 Literal-Match Amazon Rejection Traps

Amazon compliance bots and reviewers check literal field-to-field parity across four documents simultaneously. Check all 5 before uploading:

- [ ] **Trap 1 — Supplier Internal Name vs. Listing Name:** Did your supplier or lab put their factory internal model number on the test report instead of your exact Amazon ASIN / brand / model SKU? Ensure the CPC and product label map the exact identifier to your listing.
- [ ] **Trap 2 — Age-Grading Discrepancy:** Does your lab report test for `Ages 3+` while your Amazon bullet points, packaging, or backend `age_range_description` says `Ages 2+` (or triggers under-3 small-parts rules)? Align listing copy, packaging, CPC, and lab age-grading identically.
- [ ] **Trap 3 — Non-CPSC-Accepted Lab:** Confirm the testing lab appears on `cpsc.gov/cgi-bin/labsearch/` specifically for the exact CFR/ASTM citations tested—general ISO-17025 accreditation alone triggers automatic rejection.
- [ ] **Trap 4 — Missing 6-Sided & Tracking Label Photos:** Uploading only the CPC PDF + test report PDF gets rejected. Submit clear **6-sided product & packaging photos** clearly showing the permanent tracking label (brand/importer, location, date/batch code, SKU) and barcode.
- [ ] **Trap 5 — The Exemption Mistake:** Under `16 CFR 1110.11(c)`, **"no testing required" is NOT "no certificate required."** If a rule or material exemption applies, you still issue a CPC citing the specific exclusion in place of the third-party lab field.

---

## Part 3: Testing Cost Levers (Before You Spend $800–$1,500/SKU)

- [ ] **Small Batch Manufacturer (SBM) Relief:** Check if your annual gross revenue and production units qualify for CPSC Small Batch Manufacturer registration (provides relief from certain Group B third-party tests—still requires compliance with safety standards and a CPC).
- [ ] **Component-Part Testing (`16 CFR Part 1109`):** Under `16 CFR 1107.20(c)`, use verified supplier/component test reports for identical materials across color/print variations where material chemistry does not change safety risk.
- [ ] **CPSC-Accepted Overseas Labs vs. US Labs:** Benchmark quotes across CPSC-accepted labs in China (`$180–$400/SKU` reported by sellers) vs. US labs (`$400–$1,500/SKU`) *before* wiring funds—verify the lab's CPSC Lab ID directly first.

---

## Part 4: Mandatory July 8, 2026 CPSC eFiling Readiness

For US importers bringing children's products through Customs on or after **July 8, 2026**:
- [ ] Register in the **CPSC Product Registry** and confirm whether your customs broker supports automated eFiling CSV/API import.
- [ ] Prepare all 7 CPC data elements in structured CSV format (`product_id`, `citation_list`, `manufacturer_date_place`, `lab_id`, `test_date`) prior to shipment departure to avoid port holds.
