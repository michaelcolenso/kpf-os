# Adversarial Refund-Risk & Editorial Parity Review — Build What Pays

**Reviewed Scope:** All 17 canonical chapters (`manuscript/ch01..ch18`, 7,270 words) and 7 operational toolkit files (`assets/`).
**Review Lineage:** Consolidates the simulated publishing-house editorial review (`BWP_Editorial_Report.md`), Register A vs. Register B meta-critique (`BWP_Revision_Assessment.md`), and Senior Editor Master Brief (`Senior_Editor_Master_Brief.md`).

## Refund Risk Map (Audited & Mitigated)
1. **Subjective Scoring Risk:** Readers originally lacked 1–5 anchor definitions per filter. **Mitigated:** Compact 1/3/5 rubric tables added directly under all six filters in `ch06_the_six_filters.md`.
2. **Survivor Bias Risk:** Eight passing examples without a rejected example risked making the framework feel like a cheerleader. **Mitigated:** Added explicit Kill Example (*Property Assessment Appeal Scout*) in `ch12_framework_in_action.md` showing 2+ Kill Signals overriding a mediocre score.
3. **Self-Deception & Blind-Spot Risk:** Readers could game scores or apply the framework dogmatically. **Mitigated:** Added `ch11_how_founders_cheat_the_framework.md` and `ch13_when_the_framework_gets_it_wrong.md`.
4. **MD ↔ PDF Split-Brain Risk:** Prior production suffered from canonical Markdown drifting ahead of Typst sources. **Mitigated:** Single-source compilation via `kpf build products/build-what-pays` directly from `manuscript/*.md`.

## Register A vs. Register B Voice Audit
- Verified declarative, compressed operator tone across all 17 chapters.
- Protected signature closing line in `ch17_conclusion.md`: *"If you use this book well, it will probably save you from building a few things you currently like. Good. That is cheaper than building them."*
- Confirmed zero banned Kill Signals (`delve`, `tapestry`, `"Research shows"`, `"In conclusion"`) via `kpf check-quality`.

## Fix Queue (All P1 Blockers Resolved)
- [x] [P1-1] Add 1–5 scoring rubric anchors for all six filters in `ch06_the_six_filters.md`.
- [x] [P1-2] Add explicit Kill Signal override case study to `ch12_framework_in_action.md`.
- [x] [P1-3] Include worked Appendix A scorecard and standalone 5-Asset operational pack (`assets/`).
- [x] [P1-4] Restore single-source compilation pipeline removing manual `.typ` prose duplication.
