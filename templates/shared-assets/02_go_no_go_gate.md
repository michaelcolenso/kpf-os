# Go / No-Go Decision Gate

> Structure-only template. Replace criteria with product-specific thresholds before shipping.

**Subject:** {{BUYER_INPUT: Project, submission, or decision name}}  
**Date:** {{BUYER_INPUT: YYYY-MM-DD}}

## Binary Gate Criteria (All Must Be YES to Proceed)

| # | Gate Check | Evidence Required | Pass (Y/N) |
|---|---|---|---|
| 1 | Primary prerequisite verified | {{BUYER_INPUT: Proof document or metric}} | |
| 2 | Cost / risk threshold within acceptable bound | {{BUYER_INPUT: Calculated figure}} | |
| 3 | Blocking compliance or dependency cleared | {{BUYER_INPUT: Confirmation reference}} | |

## Verdict
- **GO:** All rows marked `Y`. Proceed immediately to `03_sequence_checklist.md`.
- **NO-GO:** Any row marked `N`. Resolve the exact failing row before spending time or money downstream.
