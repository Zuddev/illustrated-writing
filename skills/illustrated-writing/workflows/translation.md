# Translate a paired 1:1 edition

Credits: preserve existing (`Speaker` + `Editor` or `Author`).

1. Build a bilingual domain terminology table first—locking technical terms, gene/drug names, trial acronyms, units, and speaker/institution spellings from the slides and primary sources—before translating in batches.
2. Translate from the verified first edition and source ledger while locking 1:1 section order, block order, block types, figure IDs, page numbers, note URLs, units, and epistemic qualifiers. Keep on-site room photos uncaptioned when uncaptioned in the source; translate data/mechanism slide captions and alt text alongside their figures. Translate timestamp-verified `quote` blocks faithfully into natural spoken register without adding or strengthening claims.
3. Calibrate the target prose through [Sepia](../../sepia/SKILL.md): apply [professional-pass](../../sepia/references/professional-pass.md), [journalism](../../sepia/references/domains/journalism.md), and [style-pass](../../sepia/references/style-pass.md), plus [Chinese calibration](../../sepia/references/languages/zh.md) when translating into Chinese to strip connective chains (`此外/与此同时/总而言之`), dummy verbs (`进行探讨/加以说明/进一步校准`), nominalized `○○性/○○化` padding, `不是…而是…` clusters, and `坦言` overuse.
4. Compare both editions block by block, run [verification](../steps/factcheck.md) and `scripts/check.py --original` in [delivery](../steps/deliver.md) (adding `--mode recap` for `Recap` editions), and write to a separate file while preserving the first edition.
